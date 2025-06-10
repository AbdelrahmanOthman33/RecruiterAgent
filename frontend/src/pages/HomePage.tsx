import { Typography, Container, Button } from '@mui/material';
import { Link } from 'react-router-dom';

const HomePage = () => {
  return (
    <Container maxWidth="md" sx={{ textAlign: 'center', mt: 8 }}>
      <Typography variant="h2" component="h1" gutterBottom>
        Welcome to RecruiterAgent
      </Typography>
      <Typography variant="h5" component="h2" color="text.secondary" paragraph>
        The AI-powered platform to streamline your recruitment process.
      </Typography>
      <Button variant="contained" color="primary" size="large" component={Link} to="/jobs">
        Get Started
      </Button>
    </Container>
  );
};

export default HomePage; 