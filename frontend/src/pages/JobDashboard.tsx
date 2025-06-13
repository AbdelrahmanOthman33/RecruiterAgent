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
} from '@mui/material';
import {
  Add as AddIcon,
  Work as WorkIcon,
  Chat as ChatIcon,
  Business as BusinessIcon,
} from '@mui/icons-material';
import { useChat } from '../contexts/ChatContext';
import type { Job, JobCreate } from '../types';
import { useNavigate } from 'react-router-dom';

const JobDashboard: React.FC = () => {
  const { handleJobSelect } = useChat();
  const navigate = useNavigate();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [page, setPage] = useState(0);
  const [hasMore, setHasMore] = useState(true);
  const [loading, setLoading] = useState(true);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [newJob, setNewJob] = useState<JobCreate>({ job_title: '', job_description: '' });
  const [jobChats, setJobChats] = useState<{ [key: string]: number }>({});
  const [error, setError] = useState<string | null>(null);

  const pageSize = 10;

  useEffect(() => {
    fetchJobs(0);
  }, []);

  const fetchJobs = async (nextPage: number) => {
    setLoading(true);
    try {
      const response = await fetch(`http://localhost:8000/jobs?skip=${nextPage * pageSize}&limit=${pageSize}`);
      if (!response.ok) {
        throw new Error('Failed to fetch jobs');
      }
      const data = await response.json();
      if (nextPage === 0) {
        setJobs(data);
      } else {
        setJobs(prev => [...prev, ...data]);
      }
      setPage(nextPage);
      setHasMore(data.length === pageSize);
      data.forEach((job: Job) => fetchJobChatCount(job.job_id));
    } catch (error) {
      console.error('Error fetching jobs:', error);
      setError('Failed to load jobs. Please try again later.');
    } finally {
      setLoading(false);
    }
  };

  const fetchJobChatCount = async (jobId: string) => {
    try {
      const response = await fetch(`http://localhost:8000/jobs/${jobId}/chats`);
      if(response.ok) {
        const data = await response.json();
        setJobChats(prev => ({ ...prev, [jobId]: data.chats?.length || 0 }));
      }
    } catch (error) {
      console.error('Error fetching job chat count:', error);
    }
  };

  const createJob = async () => {
    if (!newJob.job_title.trim() || !newJob.job_description.trim()) {
      return;
    }

    try {
      const response = await fetch('http://localhost:8000/jobs', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newJob),
      });
      
      if (response.ok) {
        const createdJob = await response.json();
        setJobs(prev => [createdJob, ...prev]);
        setNewJob({ job_title: '', job_description: '' });
        setDialogOpen(false);
        setJobChats(prev => ({ ...prev, [createdJob.job_id]: 0 }));
      } else {
        throw new Error('Failed to create job');
      }
    } catch (error) {
      console.error('Error creating job:', error);
      setError('Failed to create job. Please try again.');
    }
  };

  const handleJobClick = (job: Job) => {
    handleJobSelect(job);
    navigate(`/jobs/${job.job_id}`);
  };

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 4 }}>
        <Typography variant="h4" component="h1" sx={{ fontWeight: 'bold' }}>
          Job Dashboard
        </Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setDialogOpen(true)}
        >
          Post a New Job
        </Button>
      </Box>

      {loading && (
        <Box sx={{ display: 'flex', justifyContent: 'center', my: 10 }}>
          <CircularProgress />
        </Box>
      )}

      {!loading && error && (
          <Alert severity="error" sx={{ my: 4 }}>{error}</Alert>
      )}

      {!loading && !error && jobs.length === 0 ? (
        <Box sx={{ textAlign: 'center', py: 8, my: 4, border: '2px dashed', borderColor: 'grey.300', borderRadius: 2 }}>
          <BusinessIcon sx={{ fontSize: 64, color: 'grey.400', mb: 2 }} />
          <Typography variant="h5" color="text.secondary" gutterBottom>
            No active jobs
          </Typography>
          <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
            Get started by posting a new job opportunity.
          </Typography>
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={() => setDialogOpen(true)}
          >
            Post a New Job
          </Button>
        </Box>
      ) : (
        <Grid container spacing={4}>
          {jobs.map((job) => (
            <Grid item xs={12} sm={6} md={4} key={job.job_id}>
              <Card 
                sx={{ 
                  height: '100%',
                  display: 'flex',
                  flexDirection: 'column',
                  transition: 'box-shadow 0.3s, transform 0.3s',
                  '&:hover': {
                    transform: 'translateY(-5px)',
                    boxShadow: 6,
                  },
                  cursor: 'pointer'
                }}
                onClick={() => handleJobClick(job)}
              >
                <CardContent sx={{ flexGrow: 1 }}>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                    <Typography variant="h6" component="div" sx={{ fontWeight: 'bold', mb: 1 }}>
                      {job.job_title}
                    </Typography>
                    <Chip 
                      icon={<ChatIcon fontSize="small" />}
                      label={`${jobChats[job.job_id] || 0} chats`}
                      size="small"
                      color="primary"
                      variant="outlined"
                    />
                  </Box>
                  <Typography 
                    variant="body2" 
                    color="text.secondary"
                    sx={{ 
                      mb: 2,
                      display: '-webkit-box',
                      WebkitLineClamp: 3,
                      WebkitBoxOrient: 'vertical',
                      overflow: 'hidden',
                      minHeight: '60px'
                    }}
                  >
                    {job.job_description}
                  </Typography>
                </CardContent>
                <Box sx={{ p: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid', borderColor: 'grey.200' }}>
                   <Typography variant="caption" color="text.secondary">
                    {job.created_at ? `Posted on ${new Date(job.created_at).toLocaleDateString()}` : ''}
                  </Typography>
                  <Button 
                    size="small" 
                    variant="text"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleJobClick(job);
                    }}
                  >
                    View Details
                  </Button>
                </Box>
              </Card>
            </Grid>
          ))}
        </Grid>
        {hasMore && (
          <Box sx={{ display: 'flex', justifyContent: 'center', mt: 3 }}>
            <Button variant="outlined" onClick={() => fetchJobs(page + 1)}>
              Load More
            </Button>
          </Box>
        )}
      )}

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Create a New Job Posting</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            id="job_title"
            label="Job Title"
            type="text"
            fullWidth
            variant="outlined"
            value={newJob.job_title}
            onChange={(e) => setNewJob({ ...newJob, job_title: e.target.value })}
            sx={{ mb: 2 }}
          />
          <TextField
            margin="dense"
            id="job_description"
            label="Job Description"
            type="text"
            fullWidth
            multiline
            rows={6}
            variant="outlined"
            value={newJob.job_description}
            onChange={(e) => setNewJob({ ...newJob, job_description: e.target.value })}
          />
        </DialogContent>
        <DialogActions sx={{ p: '0 24px 16px' }}>
          <Button onClick={() => setDialogOpen(false)}>Cancel</Button>
          <Button onClick={createJob} variant="contained">Create Job</Button>
        </DialogActions>
      </Dialog>
      <Snackbar open={!!error} autoHideDuration={6000} onClose={() => setError(null)}>
        <Alert onClose={() => setError(null)} severity="error" sx={{ width: '100%' }}>
            {error}
        </Alert>
      </Snackbar>
    </Container>
  );
};

export default JobDashboard; 