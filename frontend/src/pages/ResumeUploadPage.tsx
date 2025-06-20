import React, { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { API_BASE, CONTACT_EMAIL } from '../config';
import { fetchWithAuth } from '../utils/etagFetch';
import {
  Box,
  Typography,
  Paper,
  Button,
  Grid,
  Card,
  CardContent,
  CircularProgress,
  Alert,
  LinearProgress,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Chip,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
} from '@mui/material';
import {
  CloudUpload,
  Description,
  CheckCircle,
  Error,
  Delete,
  Visibility,
} from '@mui/icons-material';
import { useDropzone } from 'react-dropzone';
import type { ResumeUploadResult } from '../types';

const ResumeUploadPage: React.FC = () => {
  const [files, setFiles] = useState<File[]>([]);
  const [uploading, setUploading] = useState(false);
  const [results, setResults] = useState<ResumeUploadResult[]>([]);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [selectedResult, setSelectedResult] = useState<ResumeUploadResult | null>(null);
  const navigate = useNavigate();

  const onDrop = useCallback((acceptedFiles: File[]) => {
    // Filter for PDF files only
    const pdfFiles = acceptedFiles.filter(file => {
      const fileType = file.type;
      const fileName = file.name.toLowerCase();
      return (
        fileType === 'application/pdf' ||
        fileName.endsWith('.pdf')
      );
    });

    setFiles(prev => [...prev, ...pdfFiles]);
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
    },
    multiple: true,
  });

  const removeFile = (index: number) => {
    setFiles(prev => prev.filter((_, i) => i !== index));
  };

  const uploadResumes = async () => {
    if (files.length === 0) return;

    setUploading(true);
    setUploadProgress(0);
    setResults([]);

    const formData = new FormData();
    files.forEach(file => {
      formData.append('files', file);
    });

    try {
      const response = await fetchWithAuth(`${API_BASE}/resumes/upload`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        let message = `Upload failed. Please contact ${CONTACT_EMAIL}.`;
        try {
          const data = await response.json();
          if (Array.isArray(data)) {
            setResults(data as ResumeUploadResult[]);
            setUploadProgress(100);
            setFiles([]);
            return;
          }
          if (data.detail) {
            message = data.detail;
          }
        } catch {
          // ignore
        }
        throw new Error(message);
      }

      const uploadResults: ResumeUploadResult[] = await response.json();
      setResults(uploadResults);
      setUploadProgress(100);

      // Clear files after successful upload
      setFiles([]);
    } catch (error: any) {
      console.error('Upload error:', error);
      // Create error results for display
      const errorResults: ResumeUploadResult[] = files.map(file => ({
        filename: file.name,
        status: 'error',
        detail: error.message || 'Upload failed',
      }));
      setResults(errorResults);
    } finally {
      setUploading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'processed':
        return 'success';
      case 'error':
        return 'error';
      default:
        return 'default';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'processed':
        return <CheckCircle color="success" />;
      case 'error':
        return <Error color="error" />;
      default:
        return <Description />;
    }
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Resume Upload Center
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
        Upload multiple resumes to automatically parse and create applicant profiles
      </Typography>

      <Grid container spacing={3}>
        {/* Upload Section */}
        <Grid item xs={12} md={6}>
          <Paper
            {...getRootProps()}
            sx={{
              p: 4,
              border: '2px dashed',
              borderColor: isDragActive ? 'primary.main' : 'grey.300',
              backgroundColor: isDragActive ? 'action.hover' : 'background.default',
              cursor: 'pointer',
              textAlign: 'center',
              transition: 'all 0.2s ease-in-out',
              '&:hover': {
                borderColor: 'primary.main',
                backgroundColor: 'action.hover',
              },
            }}
          >
            <input {...getInputProps()} />
            <CloudUpload sx={{ fontSize: 64, color: 'primary.main', mb: 2 }} />
            <Typography variant="h6" gutterBottom>
              {isDragActive ? 'Drop the files here' : 'Drag & drop resume files here'}
            </Typography>
            <Typography variant="body2" color="text.secondary" gutterBottom>
              or click to select files
            </Typography>
            <Typography variant="caption" color="text.secondary">
              Supports PDF files
            </Typography>
          </Paper>

          {/* File List */}
          {files.length > 0 && (
            <Card sx={{ mt: 2 }}>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Selected Files ({files.length})
                </Typography>
                <List dense>
                  {files.map((file, index) => (
                    <ListItem
                      key={index}
                      secondaryAction={
                        <IconButton
                          edge="end"
                          onClick={() => removeFile(index)}
                          disabled={uploading}
                        >
                          <Delete />
                        </IconButton>
                      }
                    >
                      <ListItemIcon>
                        <Description />
                      </ListItemIcon>
                      <ListItemText
                        primary={file.name}
                        secondary={`${(file.size / 1024 / 1024).toFixed(2)} MB`}
                      />
                    </ListItem>
                  ))}
                </List>
                <Box sx={{ mt: 2, display: 'flex', gap: 2 }}>
                  <Button
                    variant="contained"
                    onClick={uploadResumes}
                    disabled={uploading || files.length === 0}
                    startIcon={uploading ? <CircularProgress size={20} /> : <CloudUpload />}
                  >
                    {uploading ? 'Processing...' : `Upload ${files.length} File${files.length > 1 ? 's' : ''}`}
                  </Button>
                  <Button
                    variant="outlined"
                    onClick={() => setFiles([])}
                    disabled={uploading}
                  >
                    Clear All
                  </Button>
                </Box>
                {uploading && (
                  <Box sx={{ mt: 2 }}>
                    <LinearProgress variant="indeterminate" />
                    <Typography variant="caption" color="text.secondary" sx={{ mt: 1 }}>
                      Processing resumes and extracting information...
                    </Typography>
                  </Box>
                )}
              </CardContent>
            </Card>
          )}
        </Grid>

        {/* Results Section */}
        <Grid item xs={12} md={6}>
          {results.length > 0 && (
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Processing Results
                </Typography>
                {results.some(r => r.status === 'processed') && (
                  <Alert 
                    severity="success" 
                    sx={{ mb: 2 }}
                    action={
                      <Button 
                        color="inherit" 
                        size="small" 
                        onClick={() => navigate('/applicants')}
                      >
                        View Applicants
                      </Button>
                    }
                  >
                    {results.filter(r => r.status === 'processed').length} resume(s) processed successfully!
                    Applicants have been created and can be viewed in the Applicants page.
                  </Alert>
                )}
                {results.some(r => r.status === 'error') && (
                  <Alert severity="error" sx={{ mb: 2 }}>
                    {results.filter(r => r.status === 'error').length} resume(s) failed to process.
                  </Alert>
                )}
                <List>
                  {results.map((result, index) => (
                    <ListItem
                      key={index}
                      secondaryAction={
                        result.status === 'processed' && result.resume_markdown && (
                          <IconButton
                            onClick={() => setSelectedResult(result)}
                            size="small"
                          >
                            <Visibility />
                          </IconButton>
                        )
                      }
                    >
                      <ListItemIcon>
                        {getStatusIcon(result.status)}
                      </ListItemIcon>
                      <ListItemText
                        primary={result.filename}
                        secondary={
                          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mt: 0.5 }}>
                            <Chip
                              label={result.status}
                              color={getStatusColor(result.status) as any}
                              size="small"
                            />
                            {result.detail && (
                              <Typography variant="caption" color="text.secondary">
                                {result.detail}
                              </Typography>
                            )}
                          </Box>
                        }
                      />
                    </ListItem>
                  ))}
                </List>
              </CardContent>
            </Card>
          )}
        </Grid>
      </Grid>

      {/* Resume Preview Dialog */}
      <Dialog
        open={!!selectedResult}
        onClose={() => setSelectedResult(null)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          Resume Preview: {selectedResult?.filename}
        </DialogTitle>
        <DialogContent>
          <Paper sx={{ p: 2, backgroundColor: 'grey.50' }}>
            <Typography
              variant="body2"
              component="pre"
              sx={{
                whiteSpace: 'pre-wrap',
                fontFamily: 'monospace',
                maxHeight: 400,
                overflow: 'auto',
              }}
            >
              {selectedResult?.resume_markdown || 'No content available'}
            </Typography>
          </Paper>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSelectedResult(null)}>Close</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default ResumeUploadPage; 