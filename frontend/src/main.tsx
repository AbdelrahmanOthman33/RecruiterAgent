import { StrictMode, Suspense, lazy } from 'react'
import { createRoot } from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import './index.css'
import App from './App.tsx'
import { REFETCH_INTERVAL_MS, GOOGLE_CLIENT_ID } from './config'
import { GoogleOAuthProvider } from '@react-oauth/google'
import { AuthProvider } from './contexts/AuthContext'
import Layout from './components/Layout'
import RequireAuth from './components/RequireAuth'
import HomePage from './pages/HomePage'
import LoginPage from './pages/LoginPage'
import ResumeUploadPage from './pages/ResumeUploadPage'
import ApplicantsPage from './pages/ApplicantsPage'
import JobEditPage from './pages/JobEditPage'

const JobDashboard = lazy(() => import('./pages/JobDashboard'))
const JobDetailPage = lazy(() => import('./pages/JobDetailPage'))

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      refetchInterval: REFETCH_INTERVAL_MS,
    },
  },
})

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <GoogleOAuthProvider clientId={GOOGLE_CLIENT_ID}>
      <QueryClientProvider client={queryClient}>
        <AuthProvider>
          <App>
            <BrowserRouter>
              <Suspense fallback={<div>Loading...</div>}>
                <Routes>
                  <Route path="/" element={<Layout />}>
                    <Route path="login" element={<LoginPage />} />
                    <Route index element={<HomePage />} />
                    <Route
                      path="jobs"
                      element={
                        <RequireAuth>
                          <JobDashboard />
                        </RequireAuth>
                      }
                    />
                    <Route
                      path="jobs/:jobId"
                      element={
                        <RequireAuth>
                          <JobDetailPage />
                        </RequireAuth>
                      }
                    />
                    <Route
                      path="jobs/:jobId/edit"
                      element={
                        <RequireAuth>
                          <JobEditPage />
                        </RequireAuth>
                      }
                    />
                    <Route
                      path="resumes"
                      element={
                        <RequireAuth>
                          <ResumeUploadPage />
                        </RequireAuth>
                      }
                    />
                    <Route
                      path="applicants"
                      element={
                        <RequireAuth>
                          <ApplicantsPage />
                        </RequireAuth>
                      }
                    />
                  </Route>
                </Routes>
              </Suspense>
            </BrowserRouter>
          </App>
        </AuthProvider>
      </QueryClientProvider>
    </GoogleOAuthProvider>
  </StrictMode>,
)
