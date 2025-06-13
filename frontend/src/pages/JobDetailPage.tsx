import React, { useEffect, useState, useMemo } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Typography,
  Paper,
  Grid,
  Chip,
  Avatar,
  IconButton,
  Button,
  CircularProgress,
  Alert,
  List,
  ListItemButton,
  ListItemText,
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
  Menu
} from '@mui/material';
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
import { useChat } from '../contexts/ChatContext';
import Chat from '../features/chat/components/Chat';
import type { Job, JobApplication, ApplicantFull, Chat as ChatType } from '../types';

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

  const [job, setJob] = useState<Job | null>(null);
  const [applications, setApplications] = useState<JobApplication[]>([]);
  const [appPage, setAppPage] = useState(0);
  const [appsHasMore, setAppsHasMore] = useState(true);
  const [chats, setChats] = useState<ChatType[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  const [importing, setImporting] = useState(false);
  const [viewMode, setViewMode] = useState<'grid' | 'list' | 'compact'>('grid');
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [statusUpdating, setStatusUpdating] = useState<{[id: string]: boolean}>({});
  const statusOptions = ['applied', 'interview', 'offer', 'rejected', 'hired'];

  // Chat dropdown state
  const [isChatDialogOpen, setIsChatDialogOpen] = useState(true);
  const [isChatHistoryOpen, setIsChatHistoryOpen] = useState(false);
  const [chatMenuAnchor, setChatMenuAnchor] = useState<null | HTMLElement>(null);
  
  const [isImportDialogOpen, setImportDialogOpen] = useState(false);
  const [allApplicants, setAllApplicants] = useState<ApplicantFull[]>([]);
  const [selectedApplicants, setSelectedApplicants] = useState<Set<string>>(new Set());

  useEffect(() => {
    if (!jobId) {
      navigate('/jobs');
      return;
    }
    fetchJobData(0);
  }, [jobId, navigate]);

  // Refresh job data when returning from edit page
  useEffect(() => {
    const handleFocus = () => {
      // Only refresh job data if there's no active chat session
      // to prevent resetting ongoing conversations
      if (!currentChatId) {
        fetchJobData(0);
      }
    };
    
    window.addEventListener('focus', handleFocus);
    return () => window.removeEventListener('focus', handleFocus);
  }, [jobId, currentChatId]);

  useEffect(() => {
    fetchJobData(0);
    // eslint-disable-next-line
  }, [jobId, statusFilter]);

  const appPageSize = 10;

  const fetchJobData = async (pageNum: number = 0) => {
    setLoading(true);
    setError(null);
    try {
      const jobRes = await fetch(`http://localhost:8000/jobs/${jobId}`);
      if (!jobRes.ok) throw new Error('Failed to fetch job details.');
      const jobData = await jobRes.json();
      setJob(jobData);
      
      if (!currentJob || currentJob.job_id !== jobId) {
        setCurrentJob(jobData);
      }

      let appsUrl = `http://localhost:8000/jobs/${jobId}/applications?skip=${pageNum * appPageSize}&limit=${appPageSize}`;
      if (statusFilter) appsUrl += `&status=${encodeURIComponent(statusFilter)}`;
      const appsRes = await fetch(appsUrl);
      if (!appsRes.ok) throw new Error('Failed to fetch job applications.');
      const appsData = await appsRes.json();
      if (pageNum === 0) {
        setApplications(appsData);
      } else {
        setApplications(prev => [...prev, ...appsData]);
      }
      setAppPage(pageNum);
      setAppsHasMore(appsData.length === appPageSize);

      fetchJobChats();

    } catch (err: any) {
      setError(err.message || 'An unknown error occurred.');
    } finally {
      setLoading(false);
    }
  };

  const fetchJobChats = async () => {
    if (!jobId) return;
    try {
      const response = await fetch(`http://localhost:8000/jobs/${jobId}/chats`);
      const data = await response.json();
      const sortedChats = (data.chats || []).sort((a: ChatType, b: ChatType) => {
        const aTime = new Date(a.updated_at || a.created_at || 0).getTime();
        const bTime = new Date(b.updated_at || b.created_at || 0).getTime();
        return bTime - aTime;
      });
      setChats(sortedChats);
    } catch (error) {
      console.error('Error fetching job chats:', error);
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

  const fetchAllApplicants = async () => {
    try {
      const res = await fetch('http://localhost:8000/applicants');
      if (res.ok) {
        const data = await res.json();
        setAllApplicants(data);
      }
    } catch (error) {
      console.error('Failed to fetch all applicants', error);
    }
  };

  const openImportDialog = () => {
    fetchAllApplicants();
    setImportDialogOpen(true);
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

  const handleImportApplicants = async () => {
    if (!jobId) return;
    setImporting(true);

    const applicantsToImport = allApplicants.filter(a => selectedApplicants.has(a.applicant_id));
    
    try {
      await Promise.all(
        applicantsToImport.map(applicant =>
          fetch('http://localhost:8000/applications/assign', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ job_id: jobId, email: applicant.email }),
          })
        )
      );

      // Refresh job applications
      await fetchJobData(0);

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

  const handleStatusFilterChange = (event: any) => {
    setStatusFilter(event.target.value as string);
  };

  const handleApplicantStatusChange = async (applicationId: string, newStatus: string) => {
    setStatusUpdating(prev => ({ ...prev, [applicationId]: true }));
    try {
      const res = await fetch(`http://localhost:8000/applications/${applicationId}/status`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: newStatus }),
      });
      if (!res.ok) throw new Error('Failed to update status');
      await fetchJobData(0);
    } catch (e) {
      setError('Failed to update status');
    } finally {
      setStatusUpdating(prev => ({ ...prev, [applicationId]: false }));
    }
  };

  if (loading) return <CircularProgress />;
  if (error) return <Alert severity="error">{error}</Alert>;
  if (!job) return <Typography>Job not found</Typography>;

  return (
    <Box sx={{ display: 'flex', height: '100%', overflow: 'hidden' }}>
      <Box sx={{ 
        flex: 1, 
        display: 'flex', 
        flexDirection: 'column',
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
        </Paper>

        {/* Scrollable Area */}
        <Box sx={{ p: 3, overflowY: 'auto' }}>
            <Grid container spacing={4}>
                {/* Applicants Section */}
                <Grid item xs={12}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                        <Typography variant="h6">Applicants ({applications.length})</Typography>
                        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
                            <FormControl size="small" sx={{ minWidth: 140 }}>
                                <InputLabel id="status-filter-label">Status</InputLabel>
                                <Select
                                    labelId="status-filter-label"
                                    value={statusFilter}
                                    label="Status"
                                    onChange={handleStatusFilterChange}
                                    displayEmpty
                                >
                                    {statusOptions.map(status => (
                                        <MenuItem key={status} value={status}>{status.charAt(0).toUpperCase() + status.slice(1)}</MenuItem>
                                    ))}
                                </Select>
                            </FormControl>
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
                                {applications.map(({ application_id, status, applicant }) => (
                                    <Grid item xs={12} sm={6} md={4} key={applicant.applicant_id}>
                                        <Card variant="outlined">
                                            <CardContent>
                                                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                                                    <Avatar sx={{ mr: 2 }}>{applicant.first_name[0]}{applicant.last_name[0]}</Avatar>
                                                    <Box>
                                                        <Typography variant="body1" fontWeight="medium">{applicant.first_name} {applicant.last_name}</Typography>
                                                        <Typography variant="body2" color="text.secondary">{applicant.email}</Typography>
                                                    </Box>
                                                </Box>
                                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mt: 1 }}>
                                                    <FormControl size="small" sx={{ minWidth: 120 }}>
                                                        <InputLabel id={`status-grid-label-${application_id}`}>Status</InputLabel>
                                                        <Select
                                                            labelId={`status-grid-label-${application_id}`}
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
                                                </Box>
                                            </CardContent>
                                        </Card>
                                    </Grid>
                                ))}
                            </Grid>
                        ) : viewMode === 'list' ? (
                            <List>
                                {applications.map(({ application_id, status, applicant }) => (
                                    <ListItemButton key={applicant.applicant_id}>
                                        <Avatar sx={{ mr: 2 }}>{applicant.first_name[0]}{applicant.last_name[0]}</Avatar>
                                        <ListItemText
                                            primary={`${applicant.first_name} ${applicant.last_name}`}
                                            secondary={applicant.email}
                                        />
                                        <FormControl size="small" sx={{ minWidth: 120 }}>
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
                                ))}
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
                                        {applications.map(({ application_id, status, applicant }) => (
                                            <TableRow key={applicant.applicant_id} sx={{ '&:last-child td, &:last-child th': { border: 0 } }}>
                                                <TableCell component="th" scope="row">
                                                    {applicant.first_name} {applicant.last_name}
                                                </TableCell>
                                                <TableCell>{applicant.email}</TableCell>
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
                                        ))}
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
            {appsHasMore && (
              <Box sx={{ textAlign: 'center', mt: 2 }}>
                <Button variant="outlined" onClick={() => fetchJobData(appPage + 1)}>
                  Load More Applicants
                </Button>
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
                  // Debug: Log the current state
                  console.log('Current Chat ID:', currentChatId);
                  console.log('Chats:', chats);
                  console.log('Found Chat:', chats.find(c => c.chat_id === currentChatId));
                  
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
                onChatUpdate={fetchJobChats}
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
            {allApplicants.map(applicant => (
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
    </Box>
  );
};

export default JobDetailPage; 