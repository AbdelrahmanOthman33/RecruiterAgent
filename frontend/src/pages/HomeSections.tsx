import {
  Typography,
  Box,
  Card,
  CardContent,
  Avatar,
  Paper,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Link,
  Chip,
  Stack,
  Button
} from '@mui/material';
import { Grid } from '@mui/material';
import { motion } from 'framer-motion';
import {
  AutoAwesome,
  Speed,
  People,
  TrendingUp,
  Description,
  Search,
  Chat as ChatIcon,
  AttachMoney,
  Group,
  Autorenew,
  Email,
  Event,
  Business,
  VideoCall,
  GitHub,
  CheckCircle
} from '@mui/icons-material';
import { type FC, useMemo } from 'react';
import { CONTACT_EMAIL } from '../config';
import CtaBanner from '../components/CtaBanner';

const MotionCard = motion(Card);
const MotionPaper = motion(Paper);

interface HomeSectionsProps {
  reduceMotion: boolean;
}

const HomeSections: FC<HomeSectionsProps> = ({ reduceMotion }) => {
  const features = useMemo(() => [
    {
      icon: <Description sx={{ fontSize: 40 }} />,
      title: 'Instant resume-to-profile conversion',
      description: 'Drag-and-drop PDFs and watch complete candidate profiles appear in seconds.',
      color: '#2563eb'
    },
    {
      icon: <Search sx={{ fontSize: 40 }} />,
      title: 'One-click talent matching',
      description: 'Hit "Scan Database" and our AI ranks every applicant against your job—draft applications included.',
      color: '#10b981'
    },
    {
      icon: <ChatIcon sx={{ fontSize: 40 }} />,
      title: 'AI recruiter in your chat',
      description: 'Compare finalists, ask follow-ups, and get GitHub deep dives without leaving the conversation.',
      color: '#f59e0b'
    },
    {
      icon: <AttachMoney sx={{ fontSize: 40 }} />,
      title: 'Built-in salary benchmarks',
      description: 'Pull market ranges from Levels.fyi, Glassdoor, Payscale, Indeed, Salary.com & BLS—instantly.',
      color: '#ef4444'
    },
    {
      icon: <Group sx={{ fontSize: 40 }} />,
      title: 'Collaborative workspace',
      description: 'Tag teammates, mention candidates with @, and drop profiles straight into the chat.',
      color: '#8b5cf6'
    },
    {
      icon: <Autorenew sx={{ fontSize: 40 }} />,
      title: 'Always-on processing',
      description: 'Even if Wi-Fi cuts out, long analyses keep running and pick up right where you left off.',
      color: '#3b82f6'
    }
  ], []);

  const stats = useMemo(() => [
    { number: '10,000+', label: 'Companies Trust Us', icon: <People /> },
    { number: '500K+', label: 'Candidates Screened', icon: <TrendingUp /> },
    { number: '95%', label: 'Accuracy Rate', icon: <AutoAwesome /> },
    { number: '60%', label: 'Time Saved', icon: <Speed /> }
  ], []);

  return (
    <>
      {/* Stats Section */}
      <motion.div
        {...(!reduceMotion && {
          initial: { opacity: 0, y: 30 },
          animate: { opacity: 1, y: 0 },
          transition: { duration: 0.8, delay: 0.4 }
        })}
      >
        <Grid container spacing={4} justifyContent="center" sx={{ mb: 8, px: { xs: 2, md: 0 } }}>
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
        </motion.div>
        <CtaBanner />

        {/* Features Section */}
        <Box sx={{ pb: 8, px: { xs: 2, md: 0 } }}>
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.6 }}
          style={{ textAlign: 'center', marginBottom: '2rem' }}
        >
          <Typography variant="h2" sx={{ mb: 3, color: 'white', fontWeight: 700, textAlign: 'center' }}>
            Why Choose TalentSorb?
          </Typography>
          <Typography
            variant="h6"
            sx={{ color: 'rgba(255, 255, 255, 0.8)', maxWidth: 600, mx: 'auto', textAlign: 'center' }}
          >
            Cutting-edge features designed to transform your recruitment workflow
          </Typography>
        </motion.div>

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
      <CtaBanner />

      {/* How it Works Section */}
      <Box sx={{ pb: 8, px: { xs: 2, md: 0 } }}>
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          style={{ textAlign: 'center', marginBottom: '2rem' }}
        >
          <Typography variant="h2" sx={{ mb: 3, color: 'white', fontWeight: 700 }}>
            How it works
          </Typography>
        </motion.div>
        <Grid container spacing={4} justifyContent="center">
          {[
            {
              title: 'Upload',
              desc: 'Drop in resumes—TalentSorb parses skills, experience, and education automatically.'
            },
            {
              title: 'Match',
              desc: 'Click Scan Database; our AI scores every applicant and surfaces the strongest fits.'
            },
            {
              title: 'Chat',
              desc: "Ask 'Who's the best back-end engineer?' or 'Show me Sarah's top repo' and get cited answers in real time."
            },
            {
              title: 'Decide & Offer',
              desc: 'Use built-in salary data for competitive offers and move candidates forward from one unified dashboard.'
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
      <CtaBanner />

      {/* Integrations Section */}
      <Box sx={{ pb: 8, textAlign: 'center', px: { xs: 2, md: 0 } }}>
        <Typography variant="h2" sx={{ mb: 3, color: 'white', fontWeight: 700 }}>
          Seamless integrations
        </Typography>
        <Stack direction="row" justifyContent="center" spacing={1} flexWrap="wrap">
          {[
            { icon: <Email />, label: 'Gmail' },
            { icon: <Email />, label: 'Outlook' },
            { icon: <Event />, label: 'Google Calendar' },
            { icon: <Business />, label: 'Greenhouse' },
            { icon: <ChatIcon />, label: 'Slack' },
            { icon: <VideoCall />, label: 'Zoom' },
            { icon: <GitHub />, label: 'GitHub' }
          ].map((app, idx) => (
            <Chip
              key={idx}
              icon={app.icon}
              label={app.label}
              sx={{
                color: 'rgba(255, 255, 255, 0.9)',
                backgroundColor: 'rgba(255, 255, 255, 0.1)',
                border: '1px solid rgba(255, 255, 255, 0.2)',
                '& .MuiChip-icon': {
                  color: 'rgba(255, 255, 255, 0.7)',
                },
                '&:hover': {
                  backgroundColor: 'rgba(255, 255, 255, 0.2)',
                },
                my: 0.5,
              }}
            />
          ))}
        </Stack>
        <Typography variant="body1" sx={{ mt: 2, color: 'rgba(255, 255, 255, 0.8)' }}>
          Stay in your existing workflow—TalentSorb simply makes it smarter.
        </Typography>
      </Box>
        <CtaBanner />

        {/* Built for busy teams */}
      <Box sx={{ pb: 8, textAlign: 'center', px: { xs: 2, md: 0 } }}>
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
              <ListItemIcon sx={{ color: '#60a5fa', minWidth: 32 }}>
                <CheckCircle />
              </ListItemIcon>
              <ListItemText primary={item} />
            </ListItem>
          ))}
        </List>
      </Box>
      <CtaBanner />

      {/* Contact Us Section */}
      <Box sx={{ pb: 8, textAlign: 'center', px: { xs: 2, md: 0 } }}>
        <Typography variant="h2" sx={{ mb: 3, color: 'white', fontWeight: 700 }}>
          Contact Us
        </Typography>
        <Typography variant="h6" sx={{ color: 'rgba(255, 255, 255, 0.9)', mb: 3 }}>
          Have questions?
        </Typography>
        <Box sx={{ display: 'flex', justifyContent: 'center' }}>
          <Button
            variant="contained"
            startIcon={<Email />}
            href={`mailto:${CONTACT_EMAIL}`}
            sx={{
              color: 'white',
              bgcolor: 'rgba(255, 255, 255, 0.15)',
              borderColor: 'rgba(255, 255, 255, 0.3)',
              textTransform: 'none',
              fontSize: '1.1rem',
              px: 4,
              py: 1.5,
              '&:hover': {
                bgcolor: 'rgba(255, 255, 255, 0.25)',
              }
            }}
          >
            {CONTACT_EMAIL}
          </Button>
        </Box>
      </Box>
    <CtaBanner />
  </>
);
};

export default HomeSections;
