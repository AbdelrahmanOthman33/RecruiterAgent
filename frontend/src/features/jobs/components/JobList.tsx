import React, { useEffect, useState } from 'react';
import { 
  Box, 
  List, 
  ListItemText, 
  ListItemButton,
  Typography, 
  Button, 
  Dialog, 
  DialogTitle, 
  DialogContent, 
  DialogActions, 
  TextField,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Chip,
  LinearProgress
} from '@mui/material';
import { 
  Add as AddIcon, 
  ExpandMore as ExpandMoreIcon,
  Chat as ChatIcon,
  Work as WorkIcon
} from '@mui/icons-material';
import { v4 as uuidv4 } from 'uuid';
import { useChat } from '../../../contexts/ChatContext';
import type { Job, JobCreate, Chat } from '../../../types';
import { fetchWithETag } from '../../../utils/etagFetch';
import { API_BASE } from '../../../config';

const JobList: React.FC = () => {
  const { handleJobSelect, handleChatSelect, currentJobId, currentChatId } = useChat();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [newJob, setNewJob] = useState<JobCreate>({ job_title: '', job_description: '' });
  const [expandedJob, setExpandedJob] = useState<string | null>(null);
  const [jobChats, setJobChats] = useState<{ [key: string]: Chat[] }>({});
  const [scanProgress, setScanProgress] = useState<{ [key: string]: { processed: number; total: number; scanning: boolean } }>({});

  useEffect(() => {
    fetchJobs();
  }, []);

  const fetchJobs = async () => {
    try {
      const response = await fetchWithETag(`${API_BASE}/jobs`);
      const data = await response.json();
      setJobs(data);
    } catch (error) {
      console.error('Error fetching jobs:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchJobChats = async (jobId: string) => {
    try {
      const response = await fetchWithETag(
        `${API_BASE}/jobs/${jobId}/chats`
      );
      const data = await response.json();
      // Sort chats chronologically with newest on top
      const sortedChats = (data.chats || []).sort((a: Chat, b: Chat) => {
        const aTime = new Date(a.updated_at || a.created_at || 0).getTime();
        const bTime = new Date(b.updated_at || b.created_at || 0).getTime();
        return bTime - aTime; // Newest first
      });
      setJobChats(prev => ({ ...prev, [jobId]: sortedChats }));
    } catch (error) {
      console.error('Error fetching job chats:', error);
    }
  };

  const createJob = async () => {
    if (!newJob.job_title.trim() || !newJob.job_description.trim()) {
      return;
    }

    try {
      const response = await fetch(`${API_BASE}/jobs`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${localStorage.getItem('token') || ''}`,
        },
        body: JSON.stringify(newJob),
      });
      
      if (response.ok) {
        const createdJob = await response.json();
        setJobs(prev => [createdJob, ...prev]);
        setNewJob({ job_title: '', job_description: '' });
        setDialogOpen(false);
      }
    } catch (error) {
      console.error('Error creating job:', error);
    }
  };

  const handleJobClick = (job: Job) => {
    handleJobSelect(job);
    if (expandedJob !== job.job_id) {
      setExpandedJob(job.job_id);
      fetchJobChats(job.job_id);
    } else {
      setExpandedJob(null);
    }
  };

  const createNewChatForJob = (jobId: string) => {
    const newChatId = uuidv4();
    const job = jobs.find(j => j.job_id === jobId);
    if (job) {
      handleChatSelect(newChatId, jobId, job.job_description, []);
    }
  };

  const startScan = (jobId: string) => {
    const token = localStorage.getItem('token') || '';
    const source = new EventSource(`${API_BASE}/jobs/${jobId}/scan-db?token=${token}`);
    setScanProgress(prev => ({ ...prev, [jobId]: { processed: 0, total: 0, scanning: true } }));
    source.onmessage = (e) => {
      const data = JSON.parse(e.data);
      setScanProgress(prev => ({ ...prev, [jobId]: { processed: data.processed, total: data.total, scanning: !data.complete } }));
      if (data.complete) {
        source.close();
      }
    };
    source.onerror = () => {
      source.close();
      setScanProgress(prev => ({ ...prev, [jobId]: { processed: 0, total: 0, scanning: false } }));
    };
  };

  const handleChatClick = (chat: Chat) => {
    handleChatSelect(chat.chat_id, chat.job_id, chat.job_description, chat.messages);
  };

  if (loading) {
    return (
      <Box sx={{ p: 2 }}>
        <Typography>Loading jobs...</Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ width: 350, borderRight: 1, borderColor: 'divider', height: '100vh', overflow: 'auto' }}>
      <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
        <Typography variant="h6" sx={{ mb: 2, display: 'flex', alignItems: 'center' }}>
          <WorkIcon sx={{ mr: 1 }} />
          Jobs & Chats
        </Typography>
        <Button
          variant="contained"
          fullWidth
          startIcon={<AddIcon />}
          onClick={() => setDialogOpen(true)}
        >
          New Job
        </Button>
      </Box>

      <List sx={{ p: 0 }}>
        {jobs.map((job) => (
          <Accordion 
            key={job.job_id}
            expanded={expandedJob === job.job_id}
            onChange={() => handleJobClick(job)}
            sx={{ 
              '&:before': { display: 'none' },
              boxShadow: 'none',
              borderBottom: 1,
              borderColor: 'divider'
            }}
          >
            <AccordionSummary 
              expandIcon={<ExpandMoreIcon />}
              sx={{ 
                backgroundColor: currentJobId === job.job_id ? 'action.selected' : 'transparent',
                '&:hover': { backgroundColor: 'action.hover' }
              }}
            >
              <Box sx={{ flex: 1 }}>
                <Typography variant="subtitle1" sx={{ fontWeight: 'medium' }}>
                  {job.job_title}
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ 
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                  whiteSpace: 'nowrap',
                  maxWidth: 250
                }}>
                  {job.job_description}
                </Typography>
                <Box sx={{ mt: 1 }}>
                  <Chip 
                    size="small" 
                    label={`${jobChats[job.job_id]?.length || 0} chats`}
                    variant="outlined"
                  />
                </Box>
              </Box>
            </AccordionSummary>
            
            <AccordionDetails sx={{ p: 0 }}>
              <Box sx={{ pl: 2, pr: 1, pb: 1 }}>
                <Button
                  size="small"
                  startIcon={<ChatIcon />}
                  onClick={(e) => {
                    e.stopPropagation();
                    createNewChatForJob(job.job_id);
                  }}
                  sx={{ mb: 1 }}
                >
                  New Chat
                </Button>
                <Button
                  size="small"
                  onClick={(e) => { e.stopPropagation(); startScan(job.job_id); }}
                  sx={{ ml: 1, mb: 1 }}
                  disabled={scanProgress[job.job_id]?.scanning}
                >
                  Scan DB
                </Button>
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
              
              {jobChats[job.job_id]?.map((chat) => (
                <ListItemButton
                  key={chat.chat_id}
                  selected={chat.chat_id === currentChatId}
                  onClick={() => handleChatClick(chat)}
                  sx={{ pl: 4 }}
                >
                  <ListItemText
                    primary={chat.chat_name || 'Untitled Chat'}
                    secondary={
                      chat.messages.length > 0 
                        ? chat.messages[chat.messages.length - 1].content.substring(0, 50) + '...'
                        : 'No messages yet'
                    }
                    secondaryTypographyProps={{
                      sx: {
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        whiteSpace: 'nowrap'
                      }
                    }}
                  />
                </ListItemButton>
              ))}
            </AccordionDetails>
          </Accordion>
        ))}
      </List>

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Create New Job</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Job Title"
            fullWidth
            variant="outlined"
            value={newJob.job_title}
            onChange={(e) => setNewJob(prev => ({ ...prev, job_title: e.target.value }))}
            sx={{ mb: 2 }}
          />
          <TextField
            margin="dense"
            label="Job Description"
            fullWidth
            multiline
            rows={4}
            variant="outlined"
            value={newJob.job_description}
            onChange={(e) => setNewJob(prev => ({ ...prev, job_description: e.target.value }))}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>Cancel</Button>
          <Button 
            onClick={createJob} 
            variant="contained"
            disabled={!newJob.job_title.trim() || !newJob.job_description.trim()}
          >
            Create Job
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default JobList; 