import {
  Typography,
  Container,
  Button,
  Box,
  Card,
  CardContent,
  Avatar,
  Chip,
  Stack,
  Paper,
  List,
  ListItem,
  ListItemText
} from '@mui/material';
import { Grid } from '@mui/material';
import { Link } from 'react-router-dom';
import { motion, useReducedMotion } from 'framer-motion';
import {
  AutoAwesome,
  Speed,
  Security,
  Analytics,
  TrendingUp,
  People,
  SmartToy,
  Rocket,
  Description,
  Search,
  Chat as ChatIcon,
  AttachMoney,
  Group,
  Autorenew
} from '@mui/icons-material';

const MotionBox = motion(Box);
const MotionCard = motion(Card);
const MotionPaper = motion(Paper);

const HomePage = () => {
  const reduceMotion = useReducedMotion();
  const features = [
    {
      icon: <Description sx={{ fontSize: 40 }} />,
      title: 'Instant resume-to-profile conversion',
      description:
        'Drag-and-drop PDFs and watch complete candidate profiles appear in seconds.',
      color: '#2563eb'
    },
    {
      icon: <Search sx={{ fontSize: 40 }} />,
      title: 'One-click talent matching',
      description:
        'Hit “Scan Database” and our AI ranks every applicant against your job—draft applications included.',
      color: '#10b981'
    },
    {
      icon: <ChatIcon sx={{ fontSize: 40 }} />,
      title: 'AI recruiter in your chat',
      description:
        'Compare finalists, ask follow-ups, and get GitHub deep dives without leaving the conversation.',
      color: '#f59e0b'
    },
    {
      icon: <AttachMoney sx={{ fontSize: 40 }} />,
      title: 'Built-in salary benchmarks',
      description:
        'Pull market ranges from Levels.fyi, Glassdoor, Payscale, Indeed, Salary.com & BLS—instantly.',
      color: '#ef4444'
    },
    {
      icon: <Group sx={{ fontSize: 40 }} />,
      title: 'Collaborative workspace',
      description:
        'Tag teammates, mention candidates with @, and drop profiles straight into the chat.',
      color: '#8b5cf6'
    },
    {
      icon: <Autorenew sx={{ fontSize: 40 }} />,
      title: 'Always-on processing',
      description:
        'Even if Wi-Fi cuts out, long analyses keep running and pick up right where you left off.',
      color: '#3b82f6'
    }
  ];

  const stats = [
    { number: "10,000+", label: "Companies Trust Us", icon: <People /> },
    { number: "500K+", label: "Candidates Screened", icon: <TrendingUp /> },
    { number: "95%", label: "Accuracy Rate", icon: <AutoAwesome /> },
    { number: "60%", label: "Time Saved", icon: <Speed /> }
  ];

  return (
    <Box sx={{ 
      background: (theme) => theme.palette.mode === 'light' 
        ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' 
        : 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)',
      minHeight: '100vh',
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
            pt: { xs: 8, md: 12 },
            pb: { xs: 6, md: 8 },
            color: 'white',
            minHeight: { xs: 'auto', md: '80vh' },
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
            Hire your next star
            <br />
            <span
              style={{
                background: 'linear-gradient(135deg, #60a5fa 0%, #34d399 100%)',
                backgroundClip: 'text',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent'
              }}
            >
              in half the time
            </span>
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
            TalentSorb turns piles of resumes into ready-to-hire shortlists,
            complete with salary guidance and AI-powered insights—no extra
            headcount required.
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
              variant="contained"
              size="large"
              href="#demo"
              startIcon={<Rocket />}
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
              Book a 15-min demo
            </Button>
          </Stack>
          </MotionBox>
        </MotionBox>

        {/* Stats Section */}
        <MotionBox
          {...(!reduceMotion && {
            initial: { opacity: 0, y: 30 },
            animate: { opacity: 1, y: 0 },
            transition: { duration: 0.8, delay: 0.4 }
          })}
          sx={{ mb: 8, px: { xs: 2, md: 0 } }}
        >
          <Grid container spacing={4} justifyContent="center">
            {stats.map((stat, index) => (
              <Grid item xs={6} md={3} key={index}>
                <MotionPaper
                  {...(!reduceMotion && {
                    initial: { opacity: 0, scale: 0.8 },
                    animate: { opacity: 1, scale: 1 },
                    transition: { duration: 0.6, delay: 0.6 + index * 0.1 }
                  })}
                  sx={{
                    p: 3,
                    textAlign: 'center',
                    bgcolor: 'rgba(255, 255, 255, 0.1)',
                    border: '1px solid rgba(255, 255, 255, 0.2)',
                    color: 'white'
                  }}
                >
                  <Box sx={{ mb: 1, color: '#60a5fa', display: 'flex', justifyContent: 'center' }}>
                    {stat.icon}
                  </Box>
                  <Typography variant="h4" sx={{ fontWeight: 700, mb: 1 }}>
                    {stat.number}
                  </Typography>
                  <Typography variant="body2" sx={{ opacity: 0.8 }}>
                    {stat.label}
                  </Typography>
                </MotionPaper>
              </Grid>
            ))}
          </Grid>
        </MotionBox>

        {/* Features Section */}
        <Box sx={{ pb: 12, px: { xs: 2, md: 0 } }}>
          <MotionBox
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.6 }}
            sx={{ textAlign: 'center', mb: 8 }}
          >
            <Typography 
              variant="h2" 
              sx={{ 
                mb: 3,
                color: 'white',
                fontWeight: 700,
                textAlign: 'center'
              }}
            >
              Why Choose TalentSorb?
            </Typography>
            <Typography 
              variant="h6" 
              sx={{ 
                color: 'rgba(255, 255, 255, 0.8)',
                maxWidth: 600,
                mx: 'auto',
                textAlign: 'center'
              }}
            >
              Cutting-edge features designed to transform your recruitment workflow
            </Typography>
          </MotionBox>

          <Grid container spacing={4} justifyContent="center">
            {features.map((feature, index) => (
              <Grid item xs={12} sm={6} lg={4} key={index}>
                <MotionCard
                  {...(!reduceMotion && {
                    initial: { opacity: 0, y: 50 },
                    animate: { opacity: 1, y: 0 },
                    transition: { duration: 0.6, delay: 0.8 + index * 0.1 }
                  })}
                  sx={{
                    height: '100%',
                    bgcolor: 'rgba(255, 255, 255, 0.1)',
                    border: '1px solid rgba(255, 255, 255, 0.2)',
                    color: 'white',
                    overflow: 'visible',
                    transition: 'transform 0.3s',
                    '&:hover': { transform: 'translateY(-10px) scale(1.02)' }
                  }}
                >
                  <CardContent
                    sx={{
                      p: 4,
                      textAlign: 'center',
                      height: '100%',
                      display: 'flex',
                      flexDirection: 'column',
                      justifyContent: 'center'
                    }}
                  >
                    <Avatar
                      sx={{
                        width: 80,
                        height: 80,
                        mx: 'auto',
                        mb: 3,
                        bgcolor: feature.color,
                        boxShadow: `0 8px 32px rgba(${
                          feature.color === '#2563eb'
                            ? '37, 99, 235'
                            : feature.color === '#10b981'
                              ? '16, 185, 129'
                              : feature.color === '#f59e0b'
                                ? '245, 158, 11'
                                : '59, 130, 246'}, 0.3)`
                      }}
                    >
                      {feature.icon}
                    </Avatar>
                    <Typography variant="h5" sx={{ fontWeight: 600, mb: 2 }}>
                      {feature.title}
                    </Typography>
                    <Typography variant="body1" sx={{ opacity: 0.9, lineHeight: 1.6 }}>
                      {feature.description}
                    </Typography>
                  </CardContent>
                </MotionCard>
              </Grid>
            ))}
          </Grid>
        </Box>

        {/* How it Works Section */}
        <Box sx={{ pb: 12, px: { xs: 2, md: 0 } }}>
          <MotionBox
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
            sx={{ textAlign: 'center', mb: 8 }}
          >
            <Typography variant="h2" sx={{ mb: 3, color: 'white', fontWeight: 700 }}>
              How it works
            </Typography>
          </MotionBox>
          <Grid container spacing={4} justifyContent="center">
            {[
              {
                title: 'Upload',
                desc:
                  'Drop in resumes—TalentSorb parses skills, experience, and education automatically.'
              },
              {
                title: 'Match',
                desc:
                  'Click Scan Database; our AI scores every applicant and surfaces the strongest fits.'
              },
              {
                title: 'Chat',
                desc:
                  "Ask 'Who’s the best back-end engineer?' or 'Show me Sarah’s top repo' and get cited answers in real time."
              },
              {
                title: 'Decide & Offer',
                desc:
                  'Use built-in salary data for competitive offers and move candidates forward from one unified dashboard.'
              }
            ].map((step, idx) => (
              <Grid item xs={12} sm={6} md={3} key={idx}>
                <MotionPaper
                  {...(!reduceMotion && {
                    initial: { opacity: 0, y: 30 },
                    animate: { opacity: 1, y: 0 },
                    transition: { duration: 0.6, delay: 0.3 + idx * 0.1 }
                  })}
                  sx={{
                    p: 4,
                    textAlign: 'center',
                    bgcolor: 'rgba(255, 255, 255, 0.1)',
                    border: '1px solid rgba(255, 255, 255, 0.2)',
                    color: 'white'
                  }}
                >
                  <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
                    {idx + 1}
                  </Typography>
                  <Typography variant="h5" sx={{ fontWeight: 600, mb: 1 }}>
                    {step.title}
                  </Typography>
                  <Typography variant="body1" sx={{ opacity: 0.9 }}>
                    {step.desc}
                  </Typography>
                </MotionPaper>
              </Grid>
            ))}
          </Grid>
        </Box>

        {/* Integrations Section */}
        <Box sx={{ pb: 12, textAlign: 'center', px: { xs: 2, md: 0 } }}>
          <Typography variant="h2" sx={{ mb: 3, color: 'white', fontWeight: 700 }}>
            Seamless integrations
          </Typography>
          <Typography variant="h6" sx={{ color: 'rgba(255, 255, 255, 0.8)' }}>
            Gmail • Outlook • Google Calendar • Greenhouse • Slack • Zoom • GitHub
          </Typography>
          <Typography variant="body1" sx={{ mt: 2, color: 'rgba(255, 255, 255, 0.8)' }}>
            Stay in your existing workflow—TalentSorb simply makes it smarter.
          </Typography>
        </Box>

        {/* Built for busy teams */}
        <Box sx={{ pb: 12, textAlign: 'center', px: { xs: 2, md: 0 } }}>
          <Typography variant="h2" sx={{ mb: 3, color: 'white', fontWeight: 700 }}>
            Built for busy recruiting teams
          </Typography>
          <List sx={{ display: 'inline-block', textAlign: 'left', color: 'rgba(255, 255, 255, 0.9)' }}>
            {[
              'Zero spreadsheets—live updates, no page refreshes.',
              'Enterprise-grade security—data encrypted at rest and in transit.',
              'Fast time-to-value—onboard in a day, start hiring tomorrow.'
            ].map((item, idx) => (
              <ListItem key={idx} sx={{ py: 0 }}>
                <ListItemText primary={item} />
              </ListItem>
            ))}
          </List>
        </Box>

        {/* Demo Section */}
        <Box id="demo" sx={{ pb: 12, textAlign: 'center', px: { xs: 2, md: 0 } }}>
          <Typography variant="h2" sx={{ mb: 3, color: 'white', fontWeight: 700 }}>
            Ready to see it live?
          </Typography>
          <Typography variant="h6" sx={{ color: 'rgba(255, 255, 255, 0.9)' }}>
            Book your 15-minute demo and watch TalentSorb build a shortlist from your own resumes—before the call ends.
          </Typography>
          <Button
            href="mailto:sales@talentsorb.com?subject=Demo%20Request"
            variant="contained"
            sx={{ mt: 4, background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)' }}
          >
            Schedule my demo
          </Button>
        </Box>

      </Container>
    </Box>
  );
};

export default HomePage; 