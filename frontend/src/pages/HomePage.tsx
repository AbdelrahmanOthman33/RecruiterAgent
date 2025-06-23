import {
  Typography,
  Container,
  Button,
  Box,
  Chip,
  Stack,
  useTheme
} from '@mui/material';
import { Link } from 'react-router-dom';

import { motion, useReducedMotion } from 'framer-motion';
import { lazy, Suspense } from 'react';
import { Rocket } from '@mui/icons-material';

const MotionBox = motion(Box);
const HomeSections = lazy(() => import('./HomeSections'));

const HomePage = () => {
  const reduceMotion = useReducedMotion();
  const theme = useTheme();

  return (
    <Box sx={{ 
      background: (theme) => theme.palette.mode === 'light' 
        ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' 
        : 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)',
      minHeight: 'auto',
      position: 'relative',
      width: '100%'
    }}>
      {/* Animated Background Elements */}
      <Box sx={{
        position: 'absolute',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        background:
          'radial-gradient(circle at center, rgba(120, 119, 198, 0.3) 0%, transparent 70%)',
        zIndex: 0
      }} />

      <Container 
        maxWidth="xl" 
        sx={{ 
          position: 'relative', 
          zIndex: 1, 
          py: 0,
          mx: 'auto',
          px: { xs: 2, md: 3 }
        }}
      >
        {/* Hero Section */}
        <MotionBox
          {...(!reduceMotion && {
            initial: { opacity: 0, y: 50 },
            animate: { opacity: 1, y: 0 },
            transition: { duration: 0.8 }
          })}
          sx={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            textAlign: 'center',
              pt: { xs: 6, md: 8 },
              pb: { xs: 4, md: 6 },
              color: 'white',
              minHeight: { xs: 'auto', md: '70vh' },
            width: '100%',
            px: { xs: 2, md: 0 }
          }}
        >
          <MotionBox
            {...(!reduceMotion && {
              initial: { scale: 0.8, opacity: 0 },
              animate: { scale: 1, opacity: 1 },
              transition: { duration: 0.8, delay: 0.2 }
            })}
            sx={{ 
              width: '100%', 
              maxWidth: '900px', 
              mx: 'auto',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center'
            }}
          >
            <Chip 
              label="🚀 AI-Powered Recruitment Platform" 
              sx={{ 
                mb: 3,
                bgcolor: 'rgba(255, 255, 255, 0.2)',
                color: 'white',
                fontWeight: 600,
                border: '1px solid rgba(255, 255, 255, 0.3)'
              }}
            />

          <Typography
            variant="h1"
            component="h1"
            sx={{
              mb: 3,
              background: 'linear-gradient(135deg, #ffffff 0%, #e2e8f0 100%)',
              backgroundClip: 'text',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              fontWeight: 800,
              fontSize: { xs: '2.5rem', md: '4rem', lg: '5rem' },
              lineHeight: 1.1,
              textAlign: 'center'
            }}
          >
            Hire top talent in
            <span
              style={{
                color: theme.palette.secondary.main,
                margin: '0 4px'
              }}
            >
              half
            </span>
            the time
          </Typography>

          <Typography
            variant="h5"
            sx={{
              mb: 6,
              opacity: 0.9,
              fontWeight: 400,
              maxWidth: 800,
              mx: 'auto',
              lineHeight: 1.6,
              textAlign: 'center'
            }}
          >
            Our AI ranks resumes and suggests pay ranges automatically.
          </Typography>

          <Stack
            direction={{ xs: 'column', sm: 'row' }}
            spacing={3}
            justifyContent="center"
            alignItems="center"
            sx={{
              width: '100%',
              maxWidth: 600,
              mx: 'auto'
            }}>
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
                  minWidth: { xs: '100%', sm: 'auto' },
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
              <Button
                component="a"
                href="https://youtu.be/wVQ7qsEqMkQ"
                target="_blank"
                rel="noopener noreferrer"
                variant="outlined"
                size="large"
                sx={{
                  py: 2,
                  px: 4,
                  minWidth: { xs: '100%', sm: 'auto' }
                }}
              >
                Watch 2-min demo
              </Button>
            </Stack>
          </MotionBox>
        </MotionBox>

        <Suspense fallback={<Box sx={{ color: 'white', textAlign: 'center', py: 6 }}>Loading...</Box>}>
          <HomeSections reduceMotion={reduceMotion ?? false} />
        </Suspense>

      </Container>
    </Box>
  );
};

export default HomePage; 