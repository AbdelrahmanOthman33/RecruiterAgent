import { AppBar, Toolbar, Typography, Button, IconButton, Tooltip } from '@mui/material';
import { Link } from 'react-router-dom';
import { Brightness4, Brightness7 } from '@mui/icons-material';
import { useTheme } from '../contexts/ThemeContext';

const Navbar = () => {
  const { mode, toggleTheme } = useTheme();

  return (
    <AppBar position="static" color="transparent" elevation={0} sx={{ borderBottom: '1px solid #e0e0e0' }}>
      <Toolbar>
        <Typography variant="h6" sx={{ flexGrow: 1 }}>
          <Link to="/" style={{ textDecoration: 'none', color: 'inherit' }}>
            RecruiterAgent
          </Link>
        </Typography>
        <Button color="inherit" component={Link} to="/jobs">
          Jobs
        </Button>
        <Button color="inherit" component={Link} to="/resumes">
          Resumes
        </Button>
        <Button color="inherit" component={Link} to="/applicants">
          Applicants
        </Button>
        <Button color="inherit" component={Link} to="/about">
          About
        </Button>
        <Tooltip title={`Switch to ${mode === 'light' ? 'dark' : 'light'} mode`}>
          <IconButton onClick={toggleTheme} color="inherit">
            {mode === 'dark' ? <Brightness7 /> : <Brightness4 />}
          </IconButton>
        </Tooltip>
      </Toolbar>
    </AppBar>
  );
};

export default Navbar; 