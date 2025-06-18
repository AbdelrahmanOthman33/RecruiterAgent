import { Box, Typography } from '@mui/material';
import { GoogleLogin } from '@react-oauth/google';
import { useAuth } from '../contexts/AuthContext';

const LoginPage = () => {
  const { login } = useAuth();
  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', minHeight: '100vh' }}>
      <Typography variant="h4" sx={{ mb: 2 }}>Sign In</Typography>
      <GoogleLogin
        onSuccess={(cred) => {
          if (cred.credential) login(cred.credential);
        }}
        onError={() => console.error('Login Failed')}
      />
    </Box>
  );
};

export default LoginPage;
