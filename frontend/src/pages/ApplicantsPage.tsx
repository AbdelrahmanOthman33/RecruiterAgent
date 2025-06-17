import React, { useState, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeRaw from 'rehype-raw';
import {
  Box,
  Typography,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Card,
  CardContent,
  Grid,
  Chip,
  Avatar,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
} from '@mui/material';
import {
  Email,
  Phone,
  Person,
  Visibility,
  LinkedIn,
  GitHub,
  Language,
  Twitter,
  Instagram,
} from '@mui/icons-material';
import type { ApplicantFull } from '../types';
import { fetchWithETag } from '../utils/etagFetch';
import { useApplicants } from '../contexts/ApplicantsContext';

const ApplicantsPage: React.FC = () => {
  const { refreshApplicants } = useApplicants();

  const [applicants, setApplicants] = useState<ApplicantFull[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedApplicant, setSelectedApplicant] = useState<ApplicantFull | null>(null);
  const [page, setPage] = useState(0);
  const [hasMore, setHasMore] = useState(true);
  const pageSize = 20;

  useEffect(() => {
    fetchApplicants(0);
    refreshApplicants();
  }, [refreshApplicants]);

  const fetchApplicants = async (pageNum: number) => {
    try {
      const response = await fetchWithETag(
        `http://localhost:8000/applicants?skip=${pageNum * pageSize}&limit=${pageSize}`
      );
      if (response.ok) {
        const data = await response.json();
        if (pageNum === 0) {
          setApplicants(data);
        } else {
          setApplicants(prev => [...prev, ...data]);
        }
        setHasMore(data.length === pageSize);
      }
    } catch (error) {
      console.error('Error fetching applicants:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadMore = () => {
    const next = page + 1;
    setPage(next);
    fetchApplicants(next);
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

  if (loading) {
    return (
      <Box sx={{ p: 3, textAlign: 'center' }}>
        <Typography>Loading applicants...</Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Applicants
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
        All applicants that have been registered in the system
      </Typography>

      {applicants.length === 0 ? (
        <Card>
          <CardContent sx={{ textAlign: 'center', py: 6 }}>
            <Typography variant="h6" color="text.secondary" gutterBottom>
              No applicants found
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Upload some resumes to get started!
            </Typography>
          </CardContent>
        </Card>
      ) : (
        <Grid container spacing={3}>
          {applicants.map((applicant) => (
            <Grid item xs={12} md={6} lg={4} key={applicant.applicant_id}>
              <Card sx={{ height: '100%' }}>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                    <Avatar sx={{ mr: 2, bgcolor: 'primary.main' }}>
                      {getInitials(applicant.first_name, applicant.last_name)}
                    </Avatar>
                    <Box sx={{ flexGrow: 1 }}>
                      <Typography variant="h6">
                        {applicant.first_name} {applicant.last_name}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {applicant.email}
                      </Typography>
                    </Box>
                    <IconButton onClick={() => setSelectedApplicant(applicant)}>
                      <Visibility />
                    </IconButton>
                  </Box>

                  {applicant.phone_number && (
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                      <Phone sx={{ mr: 1, fontSize: 16, color: 'text.secondary' }} />
                      <Typography variant="body2">{applicant.phone_number}</Typography>
                    </Box>
                  )}

                  {applicant.socials && applicant.socials.length > 0 && (
                    <Box sx={{ mt: 2 }}>
                      <Typography variant="caption" color="text.secondary" display="block" gutterBottom>
                        Social Links:
                      </Typography>
                      <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                        {applicant.socials.map((social) => (
                          <Chip
                            key={social.social_id}
                            icon={getSocialIcon(social.platform)}
                            label={social.platform}
                            size="small"
                            variant="outlined"
                            onClick={() => window.open(social.url, '_blank')}
                            clickable
                          />
                        ))}
                      </Box>
                    </Box>
                  )}

                  {applicant.created_at && (
                    <Typography variant="caption" color="text.secondary" sx={{ mt: 2, display: 'block' }}>
                      Added: {new Date(applicant.created_at).toLocaleDateString()}
                    </Typography>
                  )}
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      {hasMore && (
        <Box sx={{ textAlign: 'center', mt: 2 }}>
          <Button variant="outlined" onClick={loadMore}>Load More</Button>
        </Box>
      )}

      {/* Applicant Details Dialog */}
      <Dialog
        open={!!selectedApplicant}
        onClose={() => setSelectedApplicant(null)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          <Box sx={{ display: 'flex', alignItems: 'center' }}>
            <Avatar sx={{ mr: 2, bgcolor: 'primary.main' }}>
              {selectedApplicant && getInitials(selectedApplicant.first_name, selectedApplicant.last_name)}
            </Avatar>
            <Box>
              <Typography variant="h6">
                {selectedApplicant?.first_name} {selectedApplicant?.last_name}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {selectedApplicant?.email}
              </Typography>
            </Box>
          </Box>
        </DialogTitle>
        <DialogContent>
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
                  <ListItemText primary={selectedApplicant?.email} />
                </ListItem>
                {selectedApplicant?.phone_number && (
                  <ListItem>
                    <ListItemIcon>
                      <Phone />
                    </ListItemIcon>
                    <ListItemText primary={selectedApplicant.phone_number} />
                  </ListItem>
                )}
              </List>

              {selectedApplicant?.socials && selectedApplicant.socials.length > 0 && (
                <>
                  <Typography variant="subtitle1" gutterBottom sx={{ mt: 2 }}>
                    Social Links
                  </Typography>
                  <List dense>
                    {selectedApplicant.socials.map((social) => (
                      <ListItem key={social.social_id}>
                        <ListItemIcon>
                          {getSocialIcon(social.platform)}
                        </ListItemIcon>
                        <ListItemText 
                          primary={social.platform}
                          secondary={
                            <a 
                              href={social.url} 
                              target="_blank" 
                              rel="noopener noreferrer"
                              style={{ color: 'inherit' }}
                            >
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
                {selectedApplicant && formatResumeMarkdown(selectedApplicant.resume_markdown)}
              </Paper>
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSelectedApplicant(null)}>Close</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default ApplicantsPage; 