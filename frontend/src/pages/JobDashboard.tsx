import React, { useEffect, useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Chip,
  Container,
  Grid,
  CircularProgress,
  Alert,
  Snackbar,
  Stack,
  Paper,
  IconButton,
  Avatar,
  Fade,
  Skeleton,
  Divider,
  LinearProgress
} from '@mui/material';
import {
  Add as AddIcon,
  Work as WorkIcon,
  Chat as ChatIcon,
  Business as BusinessIcon,
  TrendingUp,
  People,
  Schedule,
  MoreVert,
  Edit,
  Visibility
} from '@mui/icons-material';
import { motion, useReducedMotion } from 'framer-motion';
import { useChat } from '../contexts/ChatContext';
import type { Job, JobCreate } from '../types';
import { fetchWithETag, fetchWithAuth } from '../utils/etagFetch';
import { streamWithAuth } from '../utils/sse';
import { API_BASE, CONTACT_EMAIL } from '../config';
import { useNavigate } from 'react-router-dom';
import ApplicationStagesFunnel from '../components/ApplicationStagesFunnel';

const MotionCard = motion(Card);
const MotionBox = motion(Box);

const JobDashboard: React.FC = () => {
  const reduceMotion = useReducedMotion();
  const { handleJobSelect } = useChat();
  const navigate = useNavigate();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [newJob, setNewJob] = useState<JobCreate>({ job_title: '', job_description: '', application_stages: [] });
  const [error, setError] = useState<string | null>(null);
  const [page, setPage] = useState(0);
  const [hasMore, setHasMore] = useState(true);
  const pageSize = 20;
  const [scanProgress, setScanProgress] = useState<{ [key: string]: { processed: number; total: number; scanning: boolean } }>({});

  useEffect(() => {
    fetchJobs(0);
  }, []);

  const fetchJobs = async (pageNum: number) => {
    setLoading(true);
    try {
      const response = await fetchWithETag(
        `${API_BASE}/jobs?skip=${pageNum * pageSize}&limit=${pageSize}&include_chat_count=1`
      );
      if (!response.ok) {
        throw new Error('Failed to fetch jobs');
      }
      const data = await response.json();
      if (pageNum === 0) {
        setJobs(data);
      } else {
        setJobs(prev => [...prev, ...data]);
      }
      setHasMore(data.length === pageSize);
    } catch (error) {
      console.error('Error fetching jobs:', error);
      setError('Failed to load jobs. Please try again later.');
    } finally {
      setLoading(false);
    }
  };

  const loadMore = () => {
    const next = page + 1;
    setPage(next);
    fetchJobs(next);
  };


  const createJob = async () => {
    if (!newJob.job_title.trim() || !newJob.job_description.trim()) {
      return;
    }

    // Always send full stages to backend
    const fullStages = ['applied', ...newJob.application_stages, 'rejected', 'accepted'];

    try {
      const response = await fetchWithAuth(`${API_BASE}/jobs`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ ...newJob, application_stages: fullStages }),
      });

      if (response.ok) {
        const createdJob = await response.json();
        setJobs(prev => [createdJob, ...prev]);
        setNewJob({ job_title: '', job_description: '', application_stages: [] });
        setDialogOpen(false);
      } else {
        let message = `Failed to create job. Please contact ${CONTACT_EMAIL}.`;
        try {
          const data = await response.json();
          if (data.detail) {
            message = data.detail;
          }
        } catch {
          // ignore json parse errors
        }
        throw new Error(message);
      }
    } catch (error: any) {
      console.error('Error creating job:', error);
      setError(error.message);
    }
  };

  const handleJobClick = (job: Job) => {
    handleJobSelect(job);
    navigate(`/jobs/${job.job_id}`);
  };

  const startScan = (jobId: string) => {
    const close = streamWithAuth(
      `${API_BASE}/jobs/${jobId}/scan-db`,
      (data) => {
        setScanProgress(prev => ({
          ...prev,
          [jobId]: { processed: data.processed, total: data.total, scanning: !data.complete }
        }));
        if (data.complete) {
          close();
        }
      },
      () => {
        close();
        setScanProgress(prev => ({ ...prev, [jobId]: { processed: 0, total: 0, scanning: false } }));
      }
    );
    setScanProgress(prev => ({ ...prev, [jobId]: { processed: 0, total: 0, scanning: true } }));
  };

  const StatsCard = ({ icon, title, value, color }: { icon: React.ReactNode, title: string, value: string, color: string }) => (
    <MotionCard
      {...(!reduceMotion && {
        initial: { opacity: 0, y: 20 },
        animate: { opacity: 1, y: 0 },
        transition: { duration: 0.5 }
      })}
      sx={{
        p: 3,
        background: `linear-gradient(135deg, ${color}15 0%, ${color}08 100%)`,
        border: `1px solid ${color}30`,
        position: 'relative',
        overflow: 'hidden'
      }}
    >
      <Box sx={{ position: 'relative', zIndex: 1 }}>
        <Stack direction="row" alignItems="center" spacing={2}>
          <Avatar sx={{ bgcolor: color, color: 'white' }}>
            {icon}
          </Avatar>
          <Box>
            <Typography variant="h4" sx={{ fontWeight: 700 }}>
              {value}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              {title}
            </Typography>
          </Box>
        </Stack>
      </Box>
      <Box
        sx={{
          position: 'absolute',
          top: -20,
          right: -20,
          width: 80,
          height: 80,
          borderRadius: '50%',
          background: `${color}10`,
          opacity: 0.3
        }}
      />
    </MotionCard>
  );

  return (
    <Box sx={{ 
      minHeight: '100vh',
      background: (theme) => theme.palette.mode === 'light' 
        ? 'linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%)'
        : 'linear-gradient(135deg, #0f0f23 0%, #1a1a2e 100%)'
    }}>
      <Container maxWidth="xl" sx={{ pt: 4, pb: 6 }}>
        {/* Header Section */}
        <MotionBox
          {...(!reduceMotion && {
            initial: { opacity: 0, y: -20 },
            animate: { opacity: 1, y: 0 },
            transition: { duration: 0.6 }
          })}
          sx={{ mb: 6 }}
        >
          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={3} alignItems={{ xs: 'stretch', sm: 'center' }} justifyContent="space-between">
            <Box>
              <Typography
                variant="h3"
                sx={{
                  fontWeight: 800,
                  background: 'linear-gradient(135deg, #2563eb 0%, #10b981 100%)',
                  backgroundClip: 'text',
                  WebkitBackgroundClip: 'text',
                  WebkitTextFillColor: 'transparent',
                  mb: 1
                }}
              >
                Job Dashboard
              </Typography>
            </Box>
            <Button variant="contained" startIcon={<AddIcon />} onClick={() => setDialogOpen(true)}>
              Create Job
            </Button>
          </Stack>
        </MotionBox>

        {/* Stats Section */}
        <Grid container spacing={3} sx={{ mb: 6 }}>
          <Grid item xs={12} sm={6} md={3}>
            <StatsCard 
              icon={<WorkIcon />}
              title="Active Jobs"
              value={jobs.length.toString()}
              color="#2563eb"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <StatsCard
              icon={<ChatIcon />}
              title="Total Chats"
              value={jobs.reduce((sum, j) => sum + (j.chat_count || 0), 0).toString()}
              color="#10b981"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <StatsCard 
              icon={<People />}
              title="Applications"
              value="247"
              color="#f59e0b"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <StatsCard 
              icon={<TrendingUp />}
              title="Success Rate"
              value="94%"
              color="#ef4444"
            />
          </Grid>
        </Grid>

        {/* Loading State */}
        {loading && (
          <Grid container spacing={3}>
            {[...Array(6)].map((_, index) => (
              <Grid item xs={12} sm={6} md={4} key={index}>
                <Card sx={{ p: 3 }}>
                  <Skeleton variant="text" width="60%" height={40} />
                  <Skeleton variant="text" width="40%" height={20} sx={{ mb: 2 }} />
                  <Skeleton variant="rectangular" height={80} sx={{ mb: 2 }} />
                  <Stack direction="row" justifyContent="space-between">
                    <Skeleton variant="text" width="30%" />
                    <Skeleton variant="rectangular" width={80} height={32} />
                  </Stack>
                </Card>
              </Grid>
            ))}
          </Grid>
        )}

        {/* Error State */}
        {!loading && error && (
          <Fade in>
            <Alert 
              severity="error" 
              sx={{ 
                mb: 4,
                borderRadius: 3,
                '& .MuiAlert-icon': {
                  fontSize: '1.5rem'
                }
              }}
            >
              {error}
            </Alert>
          </Fade>
        )}

        {/* Empty State */}
        {!loading && !error && jobs.length === 0 ? (
          <MotionBox
            {...(!reduceMotion && {
              initial: { opacity: 0, scale: 0.9 },
              animate: { opacity: 1, scale: 1 },
              transition: { duration: 0.5 }
            })}
          >
            <Paper 
              sx={{ 
                textAlign: 'center', 
                py: 8, 
                background: (theme) => theme.palette.mode === 'light'
                  ? 'rgba(255, 255, 255, 0.7)'
                  : 'rgba(26, 26, 46, 0.7)',
                backdropFilter: 'blur(10px)',
                border: '2px dashed',
                borderColor: 'primary.main',
                borderRadius: 4
              }}
            >
              <Avatar 
                sx={{ 
                  width: 80, 
                  height: 80, 
                  mx: 'auto', 
                  mb: 3,
                  background: 'linear-gradient(135deg, #2563eb 0%, #10b981 100%)'
                }}
              >
                <BusinessIcon sx={{ fontSize: 40 }} />
              </Avatar>
              <Typography variant="h4" sx={{ fontWeight: 600, mb: 2 }}>
                No Active Jobs
              </Typography>
              <Typography variant="body1" color="text.secondary" sx={{ mb: 4, maxWidth: 500, mx: 'auto' }}>
                Ready to find your next great hire? Create your first job posting and start attracting top talent today.
              </Typography>
              <Button
                  variant="contained"
                  size="large"
                  startIcon={<AddIcon />}
                  onClick={() => setDialogOpen(true)}
                  sx={{
                    py: 2,
                    px: 4,
                    borderRadius: 3,
                    transition: 'transform 0.2s',
                    '&:hover': { transform: 'scale(1.05)' },
                    '&:active': { transform: 'scale(0.95)' }
                  }}
                >
                  Create Your First Job
                </Button>

              </Paper>
          </MotionBox>
        ) : (
          /* Jobs Grid */
          <Grid container spacing={3}>
            {jobs.map((job, index) => (
              <Grid item xs={12} sm={6} md={4} key={job.job_id}>
                <MotionCard
                  {...(!reduceMotion && {
                    initial: { opacity: 0, y: 30 },
                    animate: { opacity: 1, y: 0 },
                    transition: { duration: 0.5, delay: index * 0.1 }
                  })}
                  sx={{
                    height: '100%',
                    display: 'flex',
                    flexDirection: 'column',
                    cursor: 'pointer',
                    position: 'relative',
                    overflow: 'hidden',
                    transition: 'transform 0.2s',
                    '&:hover': { transform: 'translateY(-8px)' }
                  }}
                  onClick={() => handleJobClick(job)}
                >
                  <CardContent sx={{ flexGrow: 1, p: 3 }}>
                    <Stack direction="row" justifyContent="space-between" alignItems="flex-start" sx={{ mb: 2 }}>
                      <Typography 
                        variant="h6" 
                        sx={{ 
                          fontWeight: 700,
                          color: 'text.primary',
                          lineHeight: 1.3
                        }}
                      >
                        {job.job_title}
                      </Typography>
                      <IconButton size="small" sx={{ opacity: 0.7 }}>
                        <MoreVert />
                      </IconButton>
                    </Stack>

                    <Stack direction="row" spacing={1} sx={{ mb: 2 }}>
                      <Chip
                        icon={<ChatIcon />}
                        label={`${job.chat_count || 0} chats`}
                        size="small"
                        sx={{
                          bgcolor: 'primary.main',
                          color: 'white',
                          fontWeight: 500
                        }}
                      />
                      <Chip 
                        icon={<Schedule />}
                        label={job.created_at ? new Date(job.created_at).toLocaleDateString() : 'Recently'}
                        size="small"
                        variant="outlined"
                      />
                    </Stack>

                    <Typography 
                      variant="body2" 
                      color="text.secondary"
                      sx={{ 
                        display: '-webkit-box',
                        WebkitLineClamp: 3,
                        WebkitBoxOrient: 'vertical',
                        overflow: 'hidden',
                        lineHeight: 1.6,
                        minHeight: '72px'
                      }}
                    >
                      {job.job_description}
                    </Typography>
                  </CardContent>

                  <Box sx={{ p: 3, pt: 0 }}>
                    <Stack direction="row" spacing={1}>
                      <Button
                        variant="outlined"
                        size="small"
                        startIcon={<Visibility />}
                        onClick={(e) => {
                          e.stopPropagation();
                          handleJobClick(job);
                        }}
                        sx={{ flex: 1 }}
                      >
                        View
                      </Button>
                      <Button
                        variant="text"
                        size="small"
                        startIcon={<Edit />}
                        onClick={(e) => {
                          e.stopPropagation();
                          navigate(`/jobs/${job.job_id}/edit`);
                        }}
                        sx={{ flex: 1 }}
                      >
                        Edit
                      </Button>
                      <Button
                        variant="contained"
                        size="small"
                        onClick={(e) => { e.stopPropagation(); startScan(job.job_id); }}
                        disabled={scanProgress[job.job_id]?.scanning}
                        sx={{ flex: 1 }}
                      >
                        Scan DB
                      </Button>
                    </Stack>
                    {scanProgress[job.job_id] && (
                      <Box sx={{ mt: 1 }}>
                        <LinearProgress
                          variant="determinate"
                          value={scanProgress[job.job_id].total === 0 ? 0 : (scanProgress[job.job_id].processed / scanProgress[job.job_id].total) * 100}
                        />
                        <Typography variant="caption" color="text.secondary">
                          {scanProgress[job.job_id].processed} / {scanProgress[job.job_id].total} scanned
                        </Typography>
                      </Box>
                    )}
                  </Box>

                  {/* Decorative gradient */}
                  <Box
                    sx={{
                      position: 'absolute',
                      top: 0,
                      left: 0,
                      right: 0,
                      height: 4,
                      background: 'linear-gradient(135deg, #2563eb 0%, #10b981 100%)'
                    }}
                  />
                </MotionCard>
              </Grid>
            ))}
            </Grid>
          )}

        {hasMore && (
          <Box sx={{ textAlign: 'center', mt: 2 }}>
            <Button variant="outlined" onClick={loadMore}>Load More</Button>
          </Box>
        )}

        {/* Create Job Dialog */}
        <Dialog 
          open={dialogOpen} 
          onClose={() => setDialogOpen(false)} 
          maxWidth="md" 
          fullWidth
          PaperProps={{
            sx: {
              borderRadius: 4,
              backdropFilter: 'blur(20px)'
            }
          }}
        >
          <DialogTitle sx={{ pb: 1 }}>
            <Typography variant="h5" sx={{ fontWeight: 700 }}>
              Create New Job Posting
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Fill in the details below to create a compelling job opportunity
            </Typography>
          </DialogTitle>
          <DialogContent sx={{ pt: 3 }}>
            <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>
              Job Title
            </Typography>
            <TextField
              autoFocus
              label="Job Title"
              fullWidth
              variant="outlined"
              value={newJob.job_title}
              onChange={(e) => setNewJob({ ...newJob, job_title: e.target.value })}
              sx={{ mb: 3 }}
              placeholder="e.g. Senior Frontend Developer"
            />
            <Divider sx={{ my: 2 }} />
            <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>
              Job Description
            </Typography>
            <TextField
              label="Job Description"
              fullWidth
              multiline
              rows={8}
              variant="outlined"
              value={newJob.job_description}
              onChange={(e) => setNewJob({ ...newJob, job_description: e.target.value })}
              placeholder="Describe the role, responsibilities, requirements, and what makes this opportunity special..."
              sx={{ mb: 3 }}
            />
            <Divider sx={{ my: 2 }} />
            <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>
              Application Stages Funnel
            </Typography>
            <ApplicationStagesFunnel
              stages={newJob.application_stages}
              onChange={(stages) => setNewJob({ ...newJob, application_stages: stages })}
            />
          </DialogContent>
          <DialogActions sx={{ p: 3 }}>
            <Button
              onClick={() => setDialogOpen(false)}
              variant="outlined"
              sx={{ borderRadius: 2 }}
            >
              Cancel
            </Button>
            <Button 
              onClick={createJob} 
              variant="contained"
              disabled={!newJob.job_title.trim() || !newJob.job_description.trim() || !newJob.application_stages || newJob.application_stages.length === 0}
              sx={{ 
                borderRadius: 2,
                px: 3
              }}
            >
              Create Job
            </Button>
          </DialogActions>
        </Dialog>

        <Snackbar open={!!error} autoHideDuration={6000} onClose={() => setError(null)}>
          <Alert onClose={() => setError(null)} severity="error" sx={{ width: '100%', borderRadius: 2 }}>
            {error}
          </Alert>
        </Snackbar>
      </Container>
    </Box>
  );
};

export default JobDashboard; 