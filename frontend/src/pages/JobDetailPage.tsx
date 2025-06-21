import React, { useEffect, useState, useMemo } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeRaw from 'rehype-raw';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Typography,
  Paper,
  Chip,
  Avatar,
  IconButton,
  Button,
  CircularProgress,
  Alert,
  List,
  ListItemButton,
  ListItemText,
  ListItem,
  Card,
  CardContent,
  Tooltip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Checkbox,
  ListItemIcon,
  MenuItem,
  Select,
  FormControl,
  InputLabel,
  ToggleButton,
  ToggleButtonGroup,
  TableContainer,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody,
  Menu,
} from '@mui/material';
import { Grid } from '@mui/material';
import {
  ArrowBack as ArrowBackIcon,
  Chat as ChatIcon,
  Add as AddIcon,
  People as PeopleIcon,
  Business as BusinessIcon,
  Close as CloseIcon,
  Edit as EditIcon,
  History as HistoryIcon
} from '@mui/icons-material';
import {
  Email,
  Phone,
  LinkedIn,
  GitHub,
  Language,
  Twitter,
  Instagram,
  Visibility
} from '@mui/icons-material';
import { useChat } from '../contexts/ChatContext';
import Chat from '../features/chat/components/Chat';
import type { Job, JobApplication, Chat as ChatType, ScanApplicant } from '../types';
import { fetchWithETag, fetchWithAuth } from '../utils/etagFetch';
import { streamWithAuth } from '../utils/sse';
import { debounce } from '../utils/debounce';
import ProgressWidget from '../components/ProgressWidget';
import { API_BASE } from '../config';
import { useApplicants } from '../contexts/ApplicantsContext';
import { useQuery, useInfiniteQuery, useQueryClient } from '@tanstack/react-query';
import { REFETCH_INTERVAL_MS } from '../config';

const JobDetailPage: React.FC = () => {
  const { jobId } = useParams<{ jobId: string }>();
  const navigate = useNavigate();
  const { 
    currentJob,
    setCurrentJob, 
    currentChatId, 
    handleChatSelect,
    initialMessages,
    currentJobDescription
  } = useChat();

  const appPageSize = 20;
  const queryClient = useQueryClient();

  const {
    data: job,
    isLoading: jobLoading,
    error: jobError,
  } = useQuery<Job | null>({
    queryKey: ['job', jobId],
    queryFn: async () => {
      const res = await fetchWithETag(`${API_BASE}/jobs/${jobId}`);
      if (!res.ok) throw new Error('Failed to fetch job details.');
      return res.json();
    },
    enabled: !!jobId,
    refetchInterval: REFETCH_INTERVAL_MS,
    refetchOnWindowFocus: false,
  });

  const {
    data: applicationsPages,
    isLoading: appsLoading,
    fetchNextPage,
    hasNextPage,
    error: appsError,
  } = useInfiniteQuery<JobApplication[]>({
    queryKey: ['applications', jobId],
    queryFn: async ({ pageParam }: { pageParam: unknown }) => {
      const page = pageParam as number || 0;
      const res = await fetchWithETag(
        `${API_BASE}/jobs/${jobId}/applications?skip=${page * appPageSize}&limit=${appPageSize}`
      );
      if (!res.ok) throw new Error('Failed to fetch job applications.');
      return res.json();
    },
    initialPageParam: 0,
    getNextPageParam: (lastPage, pages) =>
      lastPage.length === appPageSize ? pages.length : undefined,
    enabled: !!jobId,
    refetchInterval: REFETCH_INTERVAL_MS,
    refetchOnWindowFocus: false,
  });

  const {
    data: chats = [],
    error: chatsError,
  } = useQuery<ChatType[]>({
    queryKey: ['chats', jobId],
    queryFn: async () => {
      const response = await fetchWithETag(`${API_BASE}/jobs/${jobId}/chats`);
      if (!response.ok) throw new Error('Failed to fetch job chats.');
      const data = await response.json();
      return (data.chats || []).sort((a: ChatType, b: ChatType) => {
        const aTime = new Date(a.updated_at || a.created_at || 0).getTime();
        const bTime = new Date(b.updated_at || b.created_at || 0).getTime();
        return bTime - aTime;
      });
    },
    enabled: !!jobId,
    refetchInterval: REFETCH_INTERVAL_MS,
    refetchOnWindowFocus: false,
  });

  const applications: JobApplication[] = applicationsPages
    ? applicationsPages.pages.reduce<JobApplication[]>((acc, page) => acc.concat(page as JobApplication[]), [])
    : [];
  const appHasMore = !!hasNextPage;
  const loading = jobLoading || appsLoading;

  const queryError = (jobError as Error)?.message || (appsError as Error)?.message || (chatsError as Error)?.message || null;
  const [error, setError] = useState<string | null>(null);
  
  const [importing, setImporting] = useState(false);
  const [viewMode, setViewMode] = useState<'grid' | 'list' | 'compact'>('grid');
  const [statusUpdating, setStatusUpdating] = useState<{[id: string]: boolean}>({});
  const statusOptions = job?.application_stages ?? ['applied', 'rejected', 'accepted'];
  const [selectedApplication, setSelectedApplication] = useState<JobApplication | null>(null);

  // Chat dropdown state
  const [isChatDialogOpen, setIsChatDialogOpen] = useState(true);
  const [chatMenuAnchor, setChatMenuAnchor] = useState<null | HTMLElement>(null);
  
  const { applicants } = useApplicants();
  const [isImportDialogOpen, setImportDialogOpen] = useState(false);
  const [selectedApplicants, setSelectedApplicants] = useState<Set<string>>(new Set());

  const scanPageSize = 10;
  const [scanProgress, setScanProgress] = useState<{ processed: number; total: number; scanning: boolean; accepted: ScanApplicant[] }>({ processed: 0, total: 0, scanning: false, accepted: [] });
  const [isScanDialogOpen, setIsScanDialogOpen] = useState(false);
  const [scanPage, setScanPage] = useState(0);

  useEffect(() => {
    if (!jobId) {
      navigate('/jobs');
    }
  }, [jobId, navigate]);

  useEffect(() => {
    if (job && (!currentJob || currentJob.job_id !== job.job_id)) {
      setCurrentJob(job);
    }
  }, [job, currentJob, setCurrentJob]);

  // Comprehensive chat update handler that refreshes both chats and applications
  const handleChatUpdate = async () => {
    if (!jobId) return;
    await queryClient.invalidateQueries({ queryKey: ['chats', jobId] });
    await queryClient.invalidateQueries({ queryKey: ['applications', jobId] });
  };

  const loadMoreApplications = () => {
    if (hasNextPage) {
      fetchNextPage();
    }
  };

  const handleCreateNewChat = () => {
    if (!jobId) return;
    const newChatId = `chat-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
    handleChatSelect(newChatId, jobId, job?.job_description || '');
    setIsChatDialogOpen(true);
  };

  const handleChatClick = (chat: ChatType) => {
    handleChatSelect(chat.chat_id, chat.job_id, chat.job_description, chat.messages);
    setIsChatDialogOpen(true);
    setChatMenuAnchor(null);
  };

  const handleChatMenuOpen = (event: React.MouseEvent<HTMLElement>) => {
    setChatMenuAnchor(event.currentTarget);
  };

  const handleChatMenuClose = () => {
    setChatMenuAnchor(null);
  };

  const handleBackToDashboard = () => {
    navigate('/jobs');
  };

  const handleEditJob = () => {
    navigate(`/jobs/${jobId}/edit`);
  };

  const openImportDialog = () => {
    setImportDialogOpen(true);
  };

  const startScan = () => {
    if (!jobId) return;
    let completed = false;
    const update = debounce((data: { processed: number; total: number; scanning: boolean; accepted?: ScanApplicant[] }) => {
      setScanProgress(prev => ({
        processed: data.processed,
        total: data.total,
        scanning: data.scanning,
        accepted: data.accepted ? data.accepted : prev.accepted
      }));
    }, 100);

    const close = streamWithAuth(
      `${API_BASE}/jobs/${jobId}/scan-db`,
      (data) => {
        update({ processed: data.processed, total: data.total, scanning: !data.complete, accepted: data.accepted });
        if (data.complete) {
          completed = true;
          close();
          setIsScanDialogOpen(true);
          queryClient.invalidateQueries({ queryKey: ['applications', jobId] });
        }
      },
      () => {
        if (!completed) {
          setScanProgress({ processed: 0, total: 0, scanning: false, accepted: [] });
        }
      }
    );
    setScanProgress({ processed: 0, total: 0, scanning: true, accepted: [] });
    setScanPage(0);
  };

  const handleToggleApplicantSelection = (applicantId: string) => {
    setSelectedApplicants(prev => {
      const newSelection = new Set(prev);
      if (newSelection.has(applicantId)) {
        newSelection.delete(applicantId);
      } else {
        newSelection.add(applicantId);
      }
      return newSelection;
    });
  };

  const handleApplicantClick = (application: JobApplication) => {
    setSelectedApplication(application);
  };

  const getInitials = (firstName: string, lastName: string) => {
    return `${firstName.charAt(0)}${lastName.charAt(0)}`.toUpperCase();
  };

  const getSocialIcon = (platform: string) => {
    switch (platform.toLowerCase()) {
      case 'linkedin':
        return <LinkedIn />;
      case 'github':
        return <GitHub />;
      case 'twitter':
        return <Twitter />;
      case 'instagram':
        return <Instagram />;
      case 'website':
        return <Language />;
      default:
        return <Language />;
    }
  };

  const formatResumeMarkdown = (resumeMarkdown: string) => {
    const content = resumeMarkdown || 'No resume data available';
    return (
      <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeRaw]}>
        {content}
      </ReactMarkdown>
    );
  };

  const handleImportApplicants = async () => {
    if (!jobId) return;
    setImporting(true);

    const applicantsToImport = applicants.filter(a => selectedApplicants.has(a.applicant_id));
    
    try {
      await Promise.all(
        applicantsToImport.map(applicant =>
          fetchWithAuth(`${API_BASE}/applications/assign`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({ job_id: jobId, email: applicant.email }),
          })
        )
      );

      // Refresh job applications
      await queryClient.invalidateQueries({ queryKey: ['applications', jobId] });

    } catch (error) {
        console.error('Failed to import applicants', error);
        setError('An error occurred while importing applicants.');
    } finally {
        setImporting(false);
        setImportDialogOpen(false);
        setSelectedApplicants(new Set());
    }
  };

  const appliedApplicantIds = useMemo(() => new Set(applications.map(app => app.applicant.applicant_id)), [applications]);

  const handleViewModeChange = (_: any, nextView: 'grid' | 'list' | 'compact') => {
    if (nextView) setViewMode(nextView);
  };

  const handleApplicantStatusChange = async (applicationId: string, newStatus: string) => {
    setStatusUpdating(prev => ({ ...prev, [applicationId]: true }));
    try {
      const res = await fetchWithAuth(`${API_BASE}/applications/${applicationId}/status`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ status: newStatus }),
      });
      if (!res.ok) throw new Error('Failed to update status');
      await queryClient.invalidateQueries({ queryKey: ['applications', jobId] });
    } catch (e) {
      setError('Failed to update status');
    } finally {
      setStatusUpdating(prev => ({ ...prev, [applicationId]: false }));
    }
  };

  const handleRejectApplicant = async () => {
    if (!selectedApplication) return;
    await handleApplicantStatusChange(selectedApplication.application_id, 'rejected');
    setSelectedApplication(null);
  };

  if (loading) return <CircularProgress />;
  if (error || queryError) return <Alert severity="error">{error || queryError}</Alert>;
  if (!job) return <Typography>Job not found</Typography>;

  return (
    <Box sx={{ display: 'flex', height: 'calc(100vh - 64px)', overflow: 'hidden' }}>
      <Box sx={{
        flex: 1,
        display: 'flex',
        flexDirection: 'column',
        minHeight: 0,
        width: isChatDialogOpen ? '45%' : '100%',
        transition: 'width 0.5s ease-in-out',
      }}>
         {/* Header */}
        <Paper elevation={1} sx={{ p: 2, display: 'flex', alignItems: 'center', justifyContent: 'space-between', position: 'relative', zIndex: 1 }}>
          <Box sx={{ display: 'flex', alignItems: 'center' }}>
            <IconButton onClick={handleBackToDashboard}><ArrowBackIcon /></IconButton>
            <BusinessIcon sx={{ mx: 1.5, color: 'primary.main' }}/>
            <Typography variant="h5" component="h1" fontWeight="bold" sx={{ mr: 1 }}>{job.job_title}</Typography>
            <Tooltip title="Edit Job Description">
              <IconButton size="small" color="primary" onClick={handleEditJob} sx={{ ml: 1 }}>
                <EditIcon fontSize="small" />
              </IconButton>
            </Tooltip>
          </Box>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Button size="small" variant="contained" onClick={startScan} disabled={scanProgress.scanning}>Scan DB</Button>
          </Box>
        </Paper>

        {scanProgress.scanning && (
          <Box sx={{ px: 2, pt: 1 }}>
            <ProgressWidget processed={scanProgress.processed} total={scanProgress.total} />
          </Box>
        )}

        {/* Scrollable Area */}
        <Box sx={{ p: 3, overflowY: 'auto', flex: 1 }}>
            <Grid container spacing={4}>
                {/* Applicants Section */}
                <Grid item xs={12}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                        <Typography variant="h6">Applicants ({applications.length})</Typography>
                        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
                            <ToggleButtonGroup
                                value={viewMode}
                                exclusive
                                onChange={handleViewModeChange}
                                size="small"
                                aria-label="view mode"
                            >
                                <ToggleButton value="grid" aria-label="Grid View">Grid</ToggleButton>
                                <ToggleButton value="list" aria-label="List View">List</ToggleButton>
                                <ToggleButton value="compact" aria-label="Compact View">Compact</ToggleButton>
                            </ToggleButtonGroup>
                            <Button variant="contained" startIcon={<AddIcon />} onClick={openImportDialog}>Import Applicants</Button>
                        </Box>
                    </Box>

                    {applications.length > 0 ? (
                        viewMode === 'grid' ? (
                            <Grid container spacing={2}>
                                {applications.map((app) => {
                                    const { application_id, status, applicant, fit_score } = app;
                                    return (
                                    <Grid item xs={12} sm={6} md={4} key={applicant.applicant_id}>
                                        <Card variant="outlined" sx={{ cursor: 'pointer' }} onClick={() => handleApplicantClick(app)}>
                                            <CardContent>
                                                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                                                    <Avatar sx={{ mr: 2 }}>{applicant.first_name[0]}{applicant.last_name[0]}</Avatar>
                                                    <Box sx={{ flexGrow: 1 }}>
                                                        <Typography variant="body1" fontWeight="medium">{applicant.first_name} {applicant.last_name}</Typography>
                                                        <Typography variant="body2" color="text.secondary">{applicant.email}</Typography>
                                                    </Box>
                                                    <IconButton size="small" onClick={(e) => { e.stopPropagation(); handleApplicantClick(app); }}>
                                                        <Visibility fontSize="small" />
                                                    </IconButton>
                                                </Box>
                                                <Typography variant="caption" color="text.secondary">Fit Score: {fit_score ?? 'N/A'}/10</Typography>
                                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mt: 1 }}>
                                                    <FormControl size="small" sx={{ minWidth: 120 }}>
                                                        <InputLabel id={`status-grid-label-${application_id}`}>Status</InputLabel>
                                                        <Select
                                                            labelId={`status-grid-label-${application_id}`}
                                                            value={status}
                                                            label="Status"
                                                            onChange={e => handleApplicantStatusChange(application_id, e.target.value as string)}
                                                            disabled={statusUpdating[application_id]}
                                                            onClick={e => e.stopPropagation()}
                                                        >
                                                            {statusOptions.map(opt => (
                                                                <MenuItem key={opt} value={opt}>{opt.charAt(0).toUpperCase() + opt.slice(1)}</MenuItem>
                                                            ))}
                                                        </Select>
                                                    </FormControl>
                                                    {statusUpdating[application_id] && <CircularProgress size={18} />}
                                                </Box>
                                            </CardContent>
                                        </Card>
                                    </Grid>
                                    );
                                })}
                            </Grid>
                        ) : viewMode === 'list' ? (
                            <List>
                                {applications.map((app) => {
                                    const { application_id, status, applicant, fit_score } = app;
                                    return (
                                    <ListItemButton
                                        key={applicant.applicant_id}
                                        onClick={() => handleApplicantClick(app)}
                                    >
                                        <Avatar sx={{ mr: 2 }}>{applicant.first_name[0]}{applicant.last_name[0]}</Avatar>
                                        <ListItemText
                                            primary={`${applicant.first_name} ${applicant.last_name}`}
                                            secondary={`${applicant.email} – ${fit_score ?? 'N/A'}%`}
                                        />
                                        <FormControl size="small" sx={{ minWidth: 120 }} onClick={e => e.stopPropagation()}>
                                            <InputLabel id={`status-list-label-${application_id}`}>Status</InputLabel>
                                            <Select
                                                labelId={`status-list-label-${application_id}`}
                                                value={status}
                                                label="Status"
                                                onChange={e => handleApplicantStatusChange(application_id, e.target.value as string)}
                                                disabled={statusUpdating[application_id]}
                                            >
                                                {statusOptions.map(opt => (
                                                    <MenuItem key={opt} value={opt}>{opt.charAt(0).toUpperCase() + opt.slice(1)}</MenuItem>
                                                ))}
                                            </Select>
                                        </FormControl>
                                        {statusUpdating[application_id] && <CircularProgress size={18} />}
                                    </ListItemButton>
                                    );
                                })}
                            </List>
                        ) : (
                            <TableContainer component={Paper} variant="outlined">
                                <Table size="small" aria-label="compact applicant table">
                                    <TableHead>
                                        <TableRow>
                                            <TableCell>Name</TableCell>
                                            <TableCell>Email</TableCell>
                                            <TableCell align="right" sx={{ pr: 2 }}>Status</TableCell>
                                        </TableRow>
                                    </TableHead>
                                    <TableBody>
                                        {applications.map((app) => {
                                            const { application_id, status, applicant, fit_score } = app;
                                            return (
                                            <TableRow key={applicant.applicant_id} sx={{ '&:last-child td, &:last-child th': { border: 0 }, cursor: 'pointer' }} hover onClick={() => handleApplicantClick(app)}>
                                                <TableCell component="th" scope="row">
                                                    {applicant.first_name} {applicant.last_name}
                                                </TableCell>
                                                <TableCell>{applicant.email} – {fit_score ?? 'N/A'}%</TableCell>
                                                <TableCell align="right">
                                                    <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: 1 }}>
                                                        <Select
                                                            size="small"
                                                            value={status}
                                                            onChange={e => handleApplicantStatusChange(application_id, e.target.value as string)}
                                                            disabled={statusUpdating[application_id]}
                                                            sx={{ minWidth: 110, fontSize: '0.875rem' }}
                                                            variant="standard"
                                                            disableUnderline
                                                            onClick={e => e.stopPropagation()}
                                                        >
                                                            {statusOptions.map(opt => (
                                                                <MenuItem key={opt} value={opt} sx={{ fontSize: '0.875rem' }}>
                                                                    {opt.charAt(0).toUpperCase() + opt.slice(1)}
                                                                </MenuItem>
                                                            ))}
                                                        </Select>
                                                        {statusUpdating[application_id] && <CircularProgress size={16} />}
                                                    </Box>
                                                </TableCell>
                                            </TableRow>
                                            );
                                        })}
                                    </TableBody>
                                </Table>
                            </TableContainer>
                        )
                    ) : (
                        <Paper sx={{ p: 4, textAlign: 'center', border: '2px dashed', borderColor: 'grey.300' }}>
                            <PeopleIcon sx={{ fontSize: 48, color: 'grey.400', mb: 1 }}/>
                            <Typography variant="h6" color="text.secondary">No applicants yet</Typography>
                            <Typography variant="body2" color="text.secondary">Applicants who apply for this job will appear here.</Typography>
                        </Paper>
                    )}
                </Grid>
            </Grid>

            {appHasMore && (
                <Box sx={{ textAlign: 'center', mt: 2 }}>
                    <Button variant="outlined" onClick={loadMoreApplications}>Load More</Button>
                </Box>
            )}

        </Box>
      </Box>

      {/* Chat History Dropdown Menu */}
      <Menu
        anchorEl={chatMenuAnchor}
        open={Boolean(chatMenuAnchor)}
        onClose={handleChatMenuClose}
        PaperProps={{
          sx: {
            maxHeight: 300,
            width: 320,
            mt: 1
          }
        }}
        transformOrigin={{
          vertical: 'top',
          horizontal: 'right',
        }}
        anchorOrigin={{
          vertical: 'bottom',
          horizontal: 'right',
        }}
      >
        {chats.length > 0 ? (
          chats.map((chat) => (
            <MenuItem
              key={chat.chat_id}
              data-job-id={chat.job_id}
              onClick={() => handleChatClick(chat)}
              selected={chat.chat_id === currentChatId}
              sx={{ py: 1.5, px: 2 }}
            >
              <ListItemIcon>
                <ChatIcon fontSize="small" />
              </ListItemIcon>
              <ListItemText
                primary={chat.chat_name || 'Untitled Chat'}
                secondary={
                  chat.messages && chat.messages.length > 0 && chat.messages[chat.messages.length - 1]?.content
                    ? chat.messages[chat.messages.length - 1].content.substring(0, 40) + '...'
                    : 'No messages yet'
                }
                primaryTypographyProps={{ 
                  noWrap: true, 
                  variant: 'body2',
                  fontWeight: chat.chat_id === currentChatId ? 'medium' : 'normal'
                }}
                secondaryTypographyProps={{
                  noWrap: true,
                  variant: 'caption',
                  color: 'text.secondary'
                }}
              />
            </MenuItem>
          ))
        ) : (
          <MenuItem disabled>
            <ListItemText 
              primary="No chat history" 
              primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
            />
          </MenuItem>
        )}
      </Menu>

      {/* Main Chat Panel - Full Width */}
      {isChatDialogOpen && (
        <Box sx={{ 
          width: '55%',
          height: '100%',
          borderLeft: 1, 
          borderColor: 'divider',
          display: 'flex',
          flexDirection: 'column',
          bgcolor: 'background.paper',
          transition: 'width 0.5s ease-in-out',
        }}>
          {/* Chat Title and Close Button */}
          <Box sx={{ p: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Box sx={{ flex: 1 }}>
              <Typography variant="h6" sx={{ fontWeight: 300, mb: 1 }}>
                {(() => {
                  // Debug logs are gated to development mode
                  if (import.meta.env.DEV) {
                    console.log('Current Chat ID:', currentChatId);
                    console.log('Chats:', chats);
                    console.log('Found Chat:', chats.find(c => c.chat_id === currentChatId));
                  }
                  
                  if (currentChatId) {
                    const foundChat = chats.find(c => c.chat_id === currentChatId);
                    if (foundChat && foundChat.chat_name) {
                      return foundChat.chat_name;
                    }
                    return `Chat - ${job?.job_title || 'Job'}`;
                  }
                  return 'New Chat';
                })()}
              </Typography>
            </Box>
            {/* Chat Controls */}
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Tooltip title="New Chat">
                <IconButton size="small" color="primary" onClick={handleCreateNewChat}>
                    <AddIcon fontSize="small" />
                </IconButton>
                </Tooltip>
                
                <Tooltip title="Chat History">
                <IconButton
                    size="small"
                    color="primary"
                    onClick={handleChatMenuOpen}
                >
                    <HistoryIcon fontSize="small" />
                </IconButton>
                </Tooltip>
                <IconButton onClick={() => setIsChatDialogOpen(false)} size="small" sx={{ ml: 2 }}>
                    <CloseIcon />
                </IconButton>
            </Box>
          </Box>
          <Box sx={{
              height: '1px',
              backgroundColor: 'divider',
              width: '100%',
              mb: 1
          }} />
          
          {/* Full Width Chat */}
          <Box sx={{ flex: 1, overflow: 'hidden' }}>
            {currentChatId ? (
              <Chat
                key={currentChatId}
                chatId={currentChatId}
                jobId={jobId}
                initialJobDescription={currentJobDescription || job?.job_description || ''}
                initialMessages={initialMessages}
                onChatUpdate={handleChatUpdate}
              />
            ) : (
              <Box sx={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', p: 3 }}>
                <Typography color="text.secondary" variant="body2">Start a new conversation</Typography>
              </Box>
            )}
          </Box>
        </Box>
      )}

      {/* Import Applicants Dialog */}
      <Dialog open={isImportDialogOpen} onClose={() => setImportDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Import Applicants to "{job.job_title}"</DialogTitle>
        <DialogContent>
          <List>
            {applicants.map(applicant => (
              <ListItemButton 
                key={applicant.applicant_id} 
                onClick={() => handleToggleApplicantSelection(applicant.applicant_id)}
                disabled={appliedApplicantIds.has(applicant.applicant_id)}
              >
                <Checkbox
                  edge="start"
                  checked={selectedApplicants.has(applicant.applicant_id)}
                  tabIndex={-1}
                  disableRipple
                  disabled={appliedApplicantIds.has(applicant.applicant_id)}
                />
                <ListItemText 
                  primary={`${applicant.first_name} ${applicant.last_name}`}
                  secondary={applicant.email} 
                />
                 {appliedApplicantIds.has(applicant.applicant_id) && <Chip label="Already Applied" size="small" />}
              </ListItemButton>
            ))}
          </List>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setImportDialogOpen(false)}>Cancel</Button>
          <Button onClick={handleImportApplicants} variant="contained" disabled={importing || selectedApplicants.size === 0}>
            {importing ? <CircularProgress size={24} /> : `Import ${selectedApplicants.size} Applicants`}
          </Button>
        </DialogActions>
      </Dialog>

      {/* Scan Results Dialog */}
      <Dialog open={isScanDialogOpen} onClose={() => setIsScanDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Scan Results</DialogTitle>
        <DialogContent>
          <Typography sx={{ mb: 2 }}>{scanProgress.accepted.length} applicants matched</Typography>
          {scanProgress.accepted.length > 0 && (
            <>
              <List>
                {scanProgress.accepted.slice(scanPage * scanPageSize, (scanPage + 1) * scanPageSize).map(app => (
                  <ListItem key={app.applicant_id}>
                    <ListItemText
                      primary={`${app.first_name} ${app.last_name}`}
                      secondary={`${app.email} – ${app.fit_score ?? 'N/A'}%${app.short_reason ? ` – ${app.short_reason}` : ''}`}
                    />
                  </ListItem>
                ))}
              </List>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 1 }}>
                <Button onClick={() => setScanPage(p => Math.max(p - 1, 0))} disabled={scanPage === 0}>Prev</Button>
                <Button onClick={() => setScanPage(p => ((p + 1) * scanPageSize < scanProgress.accepted.length ? p + 1 : p))} disabled={(scanPage + 1) * scanPageSize >= scanProgress.accepted.length}>Next</Button>
              </Box>
            </>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setIsScanDialogOpen(false)}>Close</Button>
        </DialogActions>
      </Dialog>

      {/* Applicant Details Dialog */}
      <Dialog open={!!selectedApplication} onClose={() => setSelectedApplication(null)} maxWidth="md" fullWidth>
        <DialogTitle>
          <Box sx={{ display: 'flex', alignItems: 'center' }}>
            {selectedApplication && (
              <Avatar sx={{ mr: 2, bgcolor: 'primary.main' }}>
                {getInitials(selectedApplication.applicant.first_name, selectedApplication.applicant.last_name)}
              </Avatar>
            )}
            <Box>
              <Typography variant="h6">
                {selectedApplication?.applicant.first_name} {selectedApplication?.applicant.last_name}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {selectedApplication?.applicant.email}
              </Typography>
              {selectedApplication?.fit_score !== undefined && (
                <Typography variant="body2" color="text.secondary">
                  Fit Score: {selectedApplication.fit_score}/10
                </Typography>
              )}
              {selectedApplication?.short_reason && (
                <Typography variant="body2" color="text.secondary">
                  Reason: {selectedApplication.short_reason}
                </Typography>
              )}
            </Box>
          </Box>
        </DialogTitle>
        <DialogContent>
          {selectedApplication && (
            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <Typography variant="subtitle1" gutterBottom>
                  Contact Information
                </Typography>
                <List dense>
                  <ListItem>
                    <ListItemIcon>
                      <Email />
                    </ListItemIcon>
                    <ListItemText primary={selectedApplication.applicant.email} />
                  </ListItem>
                  {selectedApplication.applicant.phone_number && (
                    <ListItem>
                      <ListItemIcon>
                        <Phone />
                      </ListItemIcon>
                      <ListItemText primary={selectedApplication.applicant.phone_number} />
                    </ListItem>
                  )}
                </List>

                {selectedApplication.applicant.socials && selectedApplication.applicant.socials.length > 0 && (
                  <>
                    <Typography variant="subtitle1" gutterBottom sx={{ mt: 2 }}>
                      Social Links
                    </Typography>
                    <List dense>
                      {selectedApplication.applicant.socials.map((social) => (
                        <ListItem key={social.social_id}>
                          <ListItemIcon>{getSocialIcon(social.platform)}</ListItemIcon>
                          <ListItemText
                            primary={social.platform}
                            secondary={
                              <a href={social.url} target="_blank" rel="noopener noreferrer" style={{ color: 'inherit' }}>
                                {social.url}
                              </a>
                            }
                          />
                        </ListItem>
                      ))}
                    </List>
                  </>
                )}
              </Grid>
              <Grid item xs={12} md={6}>
                <Typography variant="subtitle1" gutterBottom>
                  Resume Data
                </Typography>
                <Paper sx={{ p: 2, backgroundColor: 'grey.50', maxHeight: 400, overflow: 'auto', typography: 'body2' }}>
                  {formatResumeMarkdown(selectedApplication.applicant.resume_markdown)}
                </Paper>
              </Grid>
            </Grid>
          )}
        </DialogContent>
        <DialogActions>
          <Button color="error" onClick={handleRejectApplicant}>Reject</Button>
          <Button onClick={() => setSelectedApplication(null)}>Close</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default JobDetailPage; 