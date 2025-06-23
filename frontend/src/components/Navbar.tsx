import { 
  AppBar, 
  Toolbar, 
  Typography, 
  Button, 
  IconButton, 
  Tooltip,
  Box,
  Avatar,
  Stack
} from '@mui/material';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { 
  Brightness4,
  Brightness7,
  Dashboard,
  CloudUpload,
  People,
  AutoAwesome
} from '@mui/icons-material';
import { useTheme } from '../contexts/ThemeContext';
import { useAuth } from '../contexts/AuthContext';

const Navbar = () => {
  const { mode, toggleTheme } = useTheme();
  const { token, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const navItems = [
    { label: 'Dashboard', path: '/jobs', icon: <Dashboard sx={{ mr: 1 }} /> },
    { label: 'Resumes', path: '/resumes', icon: <CloudUpload sx={{ mr: 1 }} /> },
    { label: 'Applicants', path: '/applicants', icon: <People sx={{ mr: 1 }} /> },
  ];

  return (
    <AppBar 
      position="static" 
      color="transparent" 
      elevation={0} 
      sx={{ 
        bgcolor: mode === 'light' 
          ? 'rgba(255, 255, 255, 0.9)' 
          : 'rgba(15, 15, 35, 0.9)',
        borderBottom: mode === 'light' 
          ? '1px solid rgba(226, 232, 240, 0.8)' 
          : '1px solid rgba(51, 65, 85, 0.8)',
        zIndex: 1000
      }}
    >
      <Toolbar sx={{ px: { xs: 2, md: 4 }, py: 1 }}>
        {/* Logo Section */}
        <Box sx={{ display: 'flex', alignItems: 'center', flexGrow: 1 }}>
          <Box
            component={Link}
            to="/"
            sx={{
              display: 'flex',
              alignItems: 'center',
              textDecoration: 'none',
              color: 'inherit',
              transition: 'transform 0.2s',
              '&:hover': { transform: 'scale(1.05)' },
              '&:active': { transform: 'scale(0.95)' }
            }}
          >
              <Avatar
                sx={{
                  width: 40,
                  height: 40,
                  mr: 2,
                  background: 'linear-gradient(135deg, #2563eb 0%, #10b981 100%)',
                  fontWeight: 700
                }}
              >
                <AutoAwesome />
              </Avatar>
              <Typography 
                variant="h6" 
                sx={{ 
                  fontWeight: 700,
                  background: mode === 'light' 
                    ? 'linear-gradient(135deg, #2563eb 0%, #10b981 100%)'
                    : 'linear-gradient(135deg, #60a5fa 0%, #34d399 100%)',
                  backgroundClip: 'text',
                  WebkitBackgroundClip: 'text',
                  WebkitTextFillColor: 'transparent',
                  fontSize: '1.5rem'
                }}
              >
                TalentSorb
              </Typography>
            </Box>
        </Box>

        {/* Navigation Items */}
        {token && (
          <Stack direction="row" spacing={1} sx={{ display: { xs: 'none', md: 'flex' } }}>
            {navItems.map((item) => (
              <Button
                key={item.path}
                component={Link}
                to={item.path}
                sx={{
                  color: location.pathname === item.path
                    ? (mode === 'light' ? '#2563eb' : '#60a5fa')
                    : 'text.primary',
                  bgcolor: location.pathname === item.path
                    ? (mode === 'light' ? 'rgba(37, 99, 235, 0.1)' : 'rgba(96, 165, 250, 0.1)')
                    : 'transparent',
                  borderRadius: 3,
                  px: 3,
                  py: 1,
                  fontWeight: 600,
                  textTransform: 'none',
                  fontSize: '0.95rem',
                  transition: 'transform 0.2s',
                  '&:hover': {
                    bgcolor: mode === 'light'
                      ? 'rgba(37, 99, 235, 0.08)'
                      : 'rgba(96, 165, 250, 0.08)',
                    transform: 'scale(1.05)'
                  },
                  '&:active': { transform: 'scale(0.95)' }
                }}
                startIcon={item.icon}
              >
                {item.label}
              </Button>
            ))}
          </Stack>
        )}

        {/* Theme Toggle */}
        <Box sx={{ ml: 2 }}>
          <Tooltip title={`Switch to ${mode === 'light' ? 'dark' : 'light'} mode`}>
            <IconButton
              onClick={toggleTheme}
              sx={{
                color: 'text.primary',
                bgcolor: mode === 'light'
                  ? 'rgba(37, 99, 235, 0.1)'
                  : 'rgba(96, 165, 250, 0.1)',
                border: mode === 'light'
                  ? '1px solid rgba(37, 99, 235, 0.2)'
                  : '1px solid rgba(96, 165, 250, 0.2)',
                transition: 'transform 0.2s',
                '&:hover': {
                  bgcolor: mode === 'light'
                    ? 'rgba(37, 99, 235, 0.15)'
                    : 'rgba(96, 165, 250, 0.15)',
                  transform: 'scale(1.1)'
                },
                '&:active': { transform: 'scale(0.9)' }
              }}
            >
              {mode === 'dark' ? <Brightness7 /> : <Brightness4 />}
            </IconButton>
          </Tooltip>
        </Box>
        <Box sx={{ ml: 2 }}>
          {token ? (
            <Button
              onClick={() => {
                logout();
                navigate('/login');
              }}
              sx={{ color: 'text.primary' }}
            >
              Logout
            </Button>
          ) : (
            <Button component={Link} to="/login" sx={{ color: 'text.primary' }}>
              Sign up / Log in
            </Button>
          )}
        </Box>
      </Toolbar>
    </AppBar>
  );
};

export default Navbar; 