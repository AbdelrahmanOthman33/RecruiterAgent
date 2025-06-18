import './App.css'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ChatProvider } from './contexts/ChatContext';
import { ThemeProvider } from './contexts/ThemeContext';
import { ApplicantsProvider } from './contexts/ApplicantsContext';
import Layout from './components/Layout';
import LoginPage from './pages/LoginPage';
import RequireAuth from './components/RequireAuth';
import HomePage from './pages/HomePage';
import JobDashboard from './pages/JobDashboard';
import ResumeUploadPage from './pages/ResumeUploadPage';
import ApplicantsPage from './pages/ApplicantsPage';
import JobDetailPage from './pages/JobDetailPage';
import JobEditPage from './pages/JobEditPage';

function App() {
  return (
    <ThemeProvider>
      <ApplicantsProvider>
        <ChatProvider>
          <Router>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/" element={<RequireAuth><Layout /></RequireAuth>}>
              <Route index element={<HomePage />} />
              <Route path="jobs" element={<JobDashboard />} />
              <Route path="jobs/:jobId" element={<JobDetailPage />} />
              <Route path="jobs/:jobId/edit" element={<JobEditPage />} />
              <Route path="resumes" element={<ResumeUploadPage />} />
              <Route path="applicants" element={<ApplicantsPage />} />
              {/* Add other routes here */}
            </Route>
          </Routes>
        </Router>
        </ChatProvider>
      </ApplicantsProvider>
    </ThemeProvider>
  );
}

export default App;
