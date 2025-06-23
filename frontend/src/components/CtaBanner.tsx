import { Box, Button } from '@mui/material';
import { Link } from 'react-router-dom';
import { Rocket } from '@mui/icons-material';

const CtaBanner = () => (
  <Box sx={{ textAlign: 'center', py: 4 }}>
    <Button
      component={Link}
      to="/login"
      variant="contained"
      size="large"
      startIcon={<Rocket />}
      aria-label="Get Started with TalentSorb"
      sx={{
        py: 2,
        px: 4,
        fontSize: '1.1rem',
        background: 'linear-gradient(135deg, #2563eb 0%, #1e40af 100%)',
        transition: 'transform 0.2s',
        '&:hover': {
          background: 'linear-gradient(135deg, #1d4ed8 0%, #1e3a8a 100%)',
          transform: 'scale(1.05)'
        },
        '&:active': { transform: 'scale(0.95)' }
      }}
    >
      Get Started
    </Button>
  </Box>
);

export default CtaBanner;
