import React from 'react';
import { Box, LinearProgress, Typography } from '@mui/material';

interface ProgressWidgetProps {
  processed: number;
  total: number;
}

const ProgressWidget: React.FC<ProgressWidgetProps> = ({ processed, total }) => (
  <Box sx={{ mt: 1 }}>
    <LinearProgress
      variant="determinate"
      value={total === 0 ? 0 : (processed / total) * 100}
    />
    <Typography variant="caption" color="text.secondary">
      {processed} / {total} scanned
    </Typography>
  </Box>
);

export default React.memo(ProgressWidget);
