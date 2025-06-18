import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Typography,
  Paper,
  TextField,
  Button,
  CircularProgress,
  Alert,
  IconButton,
  Container,
} from '@mui/material';
import {
  ArrowBack as ArrowBackIcon,
  Save as SaveIcon,
} from '@mui/icons-material';
import type { Job } from '../types';
import { fetchWithETag } from '../utils/etagFetch';
import { API_BASE } from '../config';

const JobEditPage: React.FC = () => {
  const { jobId } = useParams<{ jobId: string }>();
  const navigate = useNavigate();

  const [job, setJob] = useState<Job | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  const [jobTitle, setJobTitle] = useState('');
  const [jobDescription, setJobDescription] = useState('');
  const [stages, setStages] = useState<string[]>([]);

  useEffect(() => {
    if (!jobId) {
      navigate('/jobs');
      return;
    }
    fetchJobData();
  }, [jobId, navigate]);

  const fetchJobData = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetchWithETag(`${API_BASE}/jobs/${jobId}`);
      if (!response.ok) throw new Error('Failed to fetch job details.');
      const jobData = await response.json();

      setJob(jobData);
      setJobTitle(jobData.job_title);
      setJobDescription(jobData.job_description);
      setStages(jobData.application_stages || []);
    } catch (err: any) {
      setError(err.message || 'An unknown error occurred.');
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    if (!jobId || !jobTitle.trim() || !jobDescription.trim()) {
      setError('Job title and description are required.');
      return;
    }

    setSaving(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE}/jobs/${jobId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${localStorage.getItem('token') || ''}`,
        },
        body: JSON.stringify({
          job_title: jobTitle,
          job_description: jobDescription,
          application_stages: stages,
        }),
      });

      if (!response.ok) throw new Error('Failed to update job.');
      
      const updatedJob = await response.json();
      setJob(updatedJob);
      setSuccessMessage('Job updated successfully!');
      
      // Clear success message after 3 seconds
      setTimeout(() => setSuccessMessage(null), 3000);
    } catch (err: any) {
      setError(err.message || 'An unknown error occurred.');
    } finally {
      setSaving(false);
    }
  };

  const handleBack = () => {
    navigate(`/jobs/${jobId}`);
  };

  if (loading) {
    return (
      <Container maxWidth="md" sx={{ mt: 4, display: 'flex', justifyContent: 'center' }}>
        <CircularProgress />
      </Container>
    );
  }

  if (error && !job) {
    return (
      <Container maxWidth="md" sx={{ mt: 4 }}>
        <Alert severity="error">{error}</Alert>
      </Container>
    );
  }

  if (!job) {
    return (
      <Container maxWidth="md" sx={{ mt: 4 }}>
        <Typography>Job not found</Typography>
      </Container>
    );
  }

  return (
    <Container maxWidth="md" sx={{ mt: 4, mb: 4 }}>
      {/* Header */}
      <Paper elevation={1} sx={{ p: 2, mb: 3, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <Box sx={{ display: 'flex', alignItems: 'center' }}>
          <IconButton onClick={handleBack} sx={{ mr: 1 }}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h5" component="h1" fontWeight="bold">
            Edit Job
          </Typography>
        </Box>
        <Button
          variant="contained"
          startIcon={<SaveIcon />}
          onClick={handleSave}
          disabled={saving || !jobTitle.trim() || !jobDescription.trim() || stages.length === 0}
        >
          {saving ? <CircularProgress size={24} /> : 'Save Changes'}
        </Button>
      </Paper>

      {/* Success/Error Messages */}
      {successMessage && (
        <Alert severity="success" sx={{ mb: 3 }}>
          {successMessage}
        </Alert>
      )}
      
      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {/* Edit Form */}
      <Paper sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
          <TextField
            label="Job Title"
            value={jobTitle}
            onChange={(e) => setJobTitle(e.target.value)}
            fullWidth
            variant="outlined"
            disabled={saving}
          />
          
          <TextField
            label="Job Description"
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            fullWidth
            multiline
            rows={20}
            variant="outlined"
            disabled={saving}
            placeholder="Enter the full job description here..."
          />
          <TextField
            label="Application Stages"
            value={stages.join(',')}
            onChange={(e) => setStages(e.target.value.split(',').map(s => s.trim()).filter(Boolean))}
            fullWidth
            variant="outlined"
            disabled={saving}
            placeholder="e.g. applied, OA, interview, onsite, accepted"
          />
        </Box>
      </Paper>
    </Container>
  );
};

export default JobEditPage; 