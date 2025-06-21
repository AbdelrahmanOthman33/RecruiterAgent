import React, { useState } from 'react';
import {
  Box,
  Typography,
  Paper,
  Chip,
  IconButton,
  Button,
  TextField,
  Stack,
  Divider,
  Alert,
  Collapse
} from '@mui/material';
import {
  Add as AddIcon,
  Delete as DeleteIcon,
  DragIndicator as DragIcon,
  CheckCircle as CheckIcon,
  Cancel as CancelIcon,
  PlayArrow as StartIcon
} from '@mui/icons-material';
import { motion, Reorder, useReducedMotion } from 'framer-motion';

interface ApplicationStagesFunnelProps {
  stages: string[]; // Only intermediate stages
  onChange: (stages: string[]) => void;
}

const ApplicationStagesFunnel: React.FC<ApplicationStagesFunnelProps> = ({
  stages,
  onChange
}) => {
  const reduceMotion = useReducedMotion();
  const [newStage, setNewStage] = useState('');
  const [showAddField, setShowAddField] = useState(false);
  const [error, setError] = useState('');

  // Always show 'applied' at the start, 'rejected' and 'accepted' at the end
  const fullStages = ['applied', ...stages, 'rejected', 'accepted'];

  const handleAddStage = () => {
    if (!newStage.trim()) {
      setError('Stage name cannot be empty');
      return;
    }
    const lower = newStage.trim().toLowerCase();
    if (['applied', 'accepted', 'rejected'].includes(lower)) {
      setError('Cannot use reserved stage name');
      return;
    }
    if (stages.includes(lower)) {
      setError('Stage already exists');
      return;
    }
    const updatedStages = [...stages, newStage.trim()];
    onChange(updatedStages);
    setNewStage('');
    setShowAddField(false);
    setError('');
  };

  const handleRemoveStage = (index: number) => {
    const updatedStages = stages.filter((_, i) => i !== index);
    onChange(updatedStages);
  };

  const handleReorder = (newOrder: string[]) => {
    onChange(newOrder);
  };

  const getStageColor = (stage: string, index: number) => {
    if (stage === 'applied') return '#3b82f6'; // Blue
    if (stage === 'accepted') return '#10b981'; // Green
    if (stage === 'rejected') return '#ef4444'; // Red
    // Generate colors for intermediate stages
    const colors = ['#8b5cf6', '#f59e0b', '#ec4899', '#06b6d4', '#84cc16'];
    return colors[index % colors.length];
  };

  const getStageIcon = (stage: string) => {
    if (stage === 'applied') return <StartIcon />;
    if (stage === 'accepted') return <CheckIcon />;
    if (stage === 'rejected') return <CancelIcon />;
    return <DragIcon />;
  };

  return (
    <Box sx={{ width: '100%' }}>
      <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
        Application Stages Funnel
      </Typography>
      <Paper 
        elevation={0} 
        sx={{ 
          p: 3, 
          border: '2px dashed #e5e7eb',
          borderRadius: 3,
          background: 'linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%)'
        }}
      >
        <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
          Define the stages candidates will go through in your hiring process. 
          The process always starts with "applied" and ends with either "accepted" or "rejected".
        </Typography>
        {/* Funnel Visualization */}
        <Box sx={{ mb: 3 }}>
          <Box sx={{ 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'center',
            flexWrap: 'wrap',
            gap: 1,
            mb: 2
          }}>
            {/* Start */}
            <motion.div {...(!reduceMotion && { initial: { opacity: 0, scale: 0.8 }, animate: { opacity: 1, scale: 1 }, transition: { duration: 0.3 } })}>
              <Chip
                label="Applied"
                icon={getStageIcon('applied')}
                sx={{
                  bgcolor: getStageColor('applied', 0),
                  color: 'white',
                  fontWeight: 600,
                  fontSize: '0.875rem',
                  px: 1,
                  '& .MuiChip-icon': { color: 'white' }
                }}
              />
            </motion.div>
            <Box sx={{ display: 'inline-block', width: 20, height: 2, bgcolor: '#d1d5db', mx: 0.5, borderRadius: 1 }} />
            {/* Intermediate stages */}
            {stages.map((stage, index) => (
              <React.Fragment key={stage}>
                <motion.div
                  {...(!reduceMotion && {
                    initial: { opacity: 0, scale: 0.8 },
                    animate: { opacity: 1, scale: 1 },
                    transition: { duration: 0.3, delay: (index + 1) * 0.1 }
                  })}
                >
                  <Chip
                    label={stage}
                    icon={getStageIcon(stage)}
                    sx={{
                      bgcolor: getStageColor(stage, index),
                      color: 'white',
                      fontWeight: 600,
                      fontSize: '0.875rem',
                      px: 1,
                      '& .MuiChip-icon': { color: 'white' }
                    }}
                  />
                </motion.div>
                <Box sx={{ display: 'inline-block', width: 20, height: 2, bgcolor: '#d1d5db', mx: 0.5, borderRadius: 1 }} />
              </React.Fragment>
            ))}
            {/* Endpoints */}
            <motion.div {...(!reduceMotion && { initial: { opacity: 0, scale: 0.8 }, animate: { opacity: 1, scale: 1 }, transition: { duration: 0.3, delay: (stages.length + 1) * 0.1 } })}>
              <Chip
                label="Accepted"
                icon={getStageIcon('accepted')}
                sx={{
                  bgcolor: getStageColor('accepted', stages.length + 1),
                  color: 'white',
                  fontWeight: 600,
                  fontSize: '0.875rem',
                  px: 1,
                  mr: 1,
                  '& .MuiChip-icon': { color: 'white' }
                }}
              />
            </motion.div>
            <motion.div {...(!reduceMotion && { initial: { opacity: 0, scale: 0.8 }, animate: { opacity: 1, scale: 1 }, transition: { duration: 0.3, delay: (stages.length + 2) * 0.1 } })}>
              <Chip
                label="Rejected"
                icon={getStageIcon('rejected')}
                sx={{
                  bgcolor: getStageColor('rejected', stages.length + 2),
                  color: 'white',
                  fontWeight: 600,
                  fontSize: '0.875rem',
                  px: 1,
                  '& .MuiChip-icon': { color: 'white' }
                }}
              />
            </motion.div>
          </Box>
        </Box>
        {/* Reorderable List for intermediate stages only */}
        <Box sx={{ mb: 3 }}>
          <Typography variant="subtitle2" sx={{ mb: 2, fontWeight: 600 }}>
            Intermediate Stages (drag to reorder):
          </Typography>
          <Reorder.Group 
            axis="y" 
            values={stages} 
            onReorder={handleReorder}
            sx={{ listStyle: 'none', p: 0, m: 0 }}
          >
            {stages.map((stage, index) => (
              <Reorder.Item key={stage} value={stage}>
                <Paper
                  elevation={1}
                  sx={{
                    p: 2,
                    mb: 1,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    border: `2px solid ${getStageColor(stage, index)}20`,
                    borderRadius: 2,
                    background: `linear-gradient(135deg, ${getStageColor(stage, index)}08 0%, ${getStageColor(stage, index)}04 100%)`,
                    cursor: 'grab',
                    '&:hover': {
                      boxShadow: 2,
                      transform: 'translateY(-1px)',
                      transition: 'all 0.2s ease'
                    }
                  }}
                >
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                    <DragIcon sx={{ color: 'text.secondary', cursor: 'grab' }} />
                    <Box>
                      <Typography variant="body1" sx={{ fontWeight: 600 }}>
                        {stage}
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        Stage {index + 1}
                      </Typography>
                    </Box>
                  </Box>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <Chip
                      size="small"
                      label="Intermediate"
                      variant="outlined"
                      sx={{ 
                        borderColor: getStageColor(stage, index),
                        color: getStageColor(stage, index),
                        fontSize: '0.75rem'
                      }}
                    />
                    <IconButton
                      size="small"
                      onClick={() => handleRemoveStage(index)}
                      sx={{ color: 'error.main' }}
                    >
                      <DeleteIcon fontSize="small" />
                    </IconButton>
                  </Box>
                </Paper>
              </Reorder.Item>
            ))}
          </Reorder.Group>
        </Box>
        {/* Add New Stage */}
        <Box>
          {!showAddField ? (
            <Button
              startIcon={<AddIcon />}
              variant="outlined"
              onClick={() => setShowAddField(true)}
              sx={{ borderRadius: 2 }}
            >
              Add Stage
            </Button>
          ) : (
            <Collapse in={showAddField}>
              <Box sx={{ mt: 2 }}>
                <Stack direction="row" spacing={2} alignItems="flex-start">
                  <TextField
                    fullWidth
                    size="small"
                    label="New Stage Name"
                    value={newStage}
                    onChange={(e) => setNewStage(e.target.value)}
                    placeholder="e.g. phone interview, onsite, offer"
                    error={!!error}
                    helperText={error}
                    onKeyPress={(e) => e.key === 'Enter' && handleAddStage()}
                  />
                  <Button
                    variant="contained"
                    onClick={handleAddStage}
                    sx={{ borderRadius: 2, minWidth: 100 }}
                  >
                    Add
                  </Button>
                  <Button
                    variant="outlined"
                    onClick={() => {
                      setShowAddField(false);
                      setNewStage('');
                      setError('');
                    }}
                    sx={{ borderRadius: 2 }}
                  >
                    Cancel
                  </Button>
                </Stack>
              </Box>
            </Collapse>
          )}
        </Box>
        {/* Validation Messages */}
        <Box sx={{ mt: 3 }}>
          {stages.length === 0 && (
            <Alert severity="info" sx={{ mb: 1 }}>
              No intermediate stages added. Candidates will go directly from applied to accepted/rejected.
            </Alert>
          )}
        </Box>
      </Paper>
    </Box>
  );
};

export default ApplicationStagesFunnel; 