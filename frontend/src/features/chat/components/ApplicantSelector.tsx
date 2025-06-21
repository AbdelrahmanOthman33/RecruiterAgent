import React, { useState, useRef, useEffect } from 'react';
import {
  Box,
  Typography,
  Paper,
  Avatar,
  List,
  ListItem,
  ListItemAvatar,
  ListItemText,
  TextField,
  InputAdornment,
  Collapse,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  Search,
  ExpandLess,
  ExpandMore,
} from '@mui/icons-material';
import type { ApplicantFull } from '../../../types';

interface ApplicantSelectorProps {
  applicants: ApplicantFull[];
  onApplicantSelect: (applicant: ApplicantFull) => void;
  isOpen: boolean;
  onToggle: () => void;
}

const ApplicantSelector: React.FC<ApplicantSelectorProps> = ({
  applicants,
  onApplicantSelect,
  isOpen,
  onToggle,
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [draggedApplicant, setDraggedApplicant] = useState<ApplicantFull | null>(null);
  const dragPreviewRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const preview = document.createElement('div');
    preview.style.position = 'absolute';
    preview.style.top = '-1000px';
    preview.style.left = '-1000px';
    preview.style.pointerEvents = 'none';
    document.body.appendChild(preview);
    dragPreviewRef.current = preview;
    return () => {
      document.body.removeChild(preview);
    };
  }, []);

  const filteredApplicants = applicants.filter(applicant =>
    `${applicant.first_name} ${applicant.last_name}`.toLowerCase().includes(searchQuery.toLowerCase()) ||
    applicant.email.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const getInitials = (firstName: string, lastName: string) => {
    return `${firstName.charAt(0)}${lastName.charAt(0)}`.toUpperCase();
  };

  const handleDragStart = (e: React.DragEvent, applicant: ApplicantFull) => {
    console.log('Drag start for applicant:', applicant);
    setDraggedApplicant(applicant);

    // Set the data in multiple formats for better compatibility
    e.dataTransfer.setData('application/json', JSON.stringify(applicant));
    e.dataTransfer.setData('text/plain', `${applicant.first_name} ${applicant.last_name}`);

    e.dataTransfer.effectAllowed = 'copy';

    const preview = dragPreviewRef.current;
    if (preview) {
      preview.innerHTML = '';
      const dragElement = e.currentTarget.cloneNode(true) as HTMLElement;
      dragElement.style.transform = 'rotate(5deg)';
      dragElement.style.opacity = '0.8';
      preview.appendChild(dragElement);
      e.dataTransfer.setDragImage(dragElement, 0, 0);
    } else {
      e.dataTransfer.setDragImage(e.currentTarget, 0, 0);
    }

    console.log('Drag data set:', JSON.stringify(applicant));
  };

  const handleDragEnd = () => {
    console.log('Drag ended');
    setDraggedApplicant(null);
    if (dragPreviewRef.current) {
      dragPreviewRef.current.innerHTML = '';
    }
  };

  const handleClick = (applicant: ApplicantFull) => {
    console.log('Applicant clicked:', applicant);
    onApplicantSelect(applicant);
  };

  return (
    <Box sx={{ 
      display: 'flex', 
      alignItems: 'center', 
      borderLeft: '1px solid', 
      borderColor: 'divider',
    }}>
      <Tooltip title={isOpen ? "Hide Applicants" : "Show Applicants"}>
        <IconButton onClick={onToggle} size="small">
          {isOpen ? <ExpandLess /> : <ExpandMore />}
        </IconButton>
      </Tooltip>
      
      <Collapse orientation="horizontal" in={isOpen}>
        <Box
          component={Paper}
          square
          elevation={2}
          sx={{ 
            width: 350,
            height: '100%',
            display: 'flex',
            flexDirection: 'column',
            overflow: 'hidden',
            flexShrink: 0,
            border: 'none'
          }}
        >
          {/* Header */}
          <Box sx={{ p: 2, borderBottom: '1px solid', borderColor: 'divider' }}>
            <Typography variant="h6" gutterBottom>
              Applicants
            </Typography>
            <TextField
              fullWidth
              size="small"
              placeholder="Search applicants..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              InputProps={{
                startAdornment: (
                  <InputAdornment position="start">
                    <Search />
                  </InputAdornment>
                ),
              }}
            />
          </Box>

          {/* Applicant List */}
          <Box sx={{ flex: 1, overflowY: 'auto' }}>
            <List sx={{ p: 0 }}>
              {filteredApplicants.map((applicant) => (
                <ListItem
                  key={applicant.applicant_id}
                  draggable
                  onDragStart={(e) => handleDragStart(e, applicant)}
                  onDragEnd={handleDragEnd}
                  onClick={() => handleClick(applicant)}
                  sx={{
                    cursor: 'grab',
                    '&:active': { cursor: 'grabbing' },
                    '&:hover': { 
                      bgcolor: 'action.hover',
                      transform: 'scale(1.02)',
                      transition: 'all 0.2s ease-in-out',
                    },
                    borderBottom: '1px solid',
                    borderColor: 'divider',
                    opacity: draggedApplicant?.applicant_id === applicant.applicant_id ? 0.5 : 1,
                    transition: 'opacity 0.2s, transform 0.2s',
                    userSelect: 'none',
                    // Add visual indication that item is draggable
                    position: 'relative',
                    '&::before': {
                      content: '"⋮⋮"',
                      position: 'absolute',
                      right: 8,
                      top: '50%',
                      transform: 'translateY(-50%)',
                      color: 'text.secondary',
                      fontSize: '12px',
                      letterSpacing: '-2px',
                    }
                  }}
                >
                  <ListItemAvatar>
                    <Avatar sx={{ bgcolor: 'primary.main' }}>
                      {getInitials(applicant.first_name, applicant.last_name)}
                    </Avatar>
                  </ListItemAvatar>
                  <ListItemText
                    primary={`${applicant.first_name} ${applicant.last_name}`}
                    secondary={applicant.email}
                    primaryTypographyProps={{ variant: 'subtitle2' }}
                    secondaryTypographyProps={{ variant: 'caption' }}
                  />
                </ListItem>
              ))}
              {filteredApplicants.length === 0 && (
                <ListItem>
                  <ListItemText
                    primary="No applicants found"
                    secondary="Try adjusting your search"
                    sx={{ textAlign: 'center' }}
                  />
                </ListItem>
              )}
            </List>
          </Box>

          {/* Instructions */}
          <Box sx={{ p: 2, bgcolor: 'grey.50', borderTop: '1px solid', borderColor: 'divider' }}>
            <Typography variant="caption" color="text.secondary" align="center" display="block">
              Drag applicants to chat or click to select
            </Typography>
          </Box>
        </Box>
      </Collapse>
    </Box>
  );
};

export default ApplicantSelector; 