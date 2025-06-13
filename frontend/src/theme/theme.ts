import { createTheme } from '@mui/material/styles';

const getTheme = (mode: 'light' | 'dark') => {
  return createTheme({
    palette: {
      mode,
      primary: {
        main: mode === 'light' ? '#2563eb' : '#3b82f6', // Modern blue
        light: mode === 'light' ? '#60a5fa' : '#93c5fd',
        dark: mode === 'light' ? '#1e40af' : '#1d4ed8',
      },
      secondary: {
        main: mode === 'light' ? '#10b981' : '#34d399', // Emerald green
        light: mode === 'light' ? '#6ee7b7' : '#86efac',
        dark: mode === 'light' ? '#059669' : '#10b981',
      },
      success: {
        main: '#22c55e',
        light: '#4ade80',
        dark: '#16a34a',
      },
      warning: {
        main: '#f59e0b',
        light: '#fbbf24',
        dark: '#d97706',
      },
      error: {
        main: '#ef4444',
        light: '#f87171',
        dark: '#dc2626',
      },
      ...(mode === 'light'
        ? {
            // Light mode colors
            background: {
              default: '#f8fafc',
              paper: '#ffffff',
            },
            text: {
              primary: '#0f172a',
              secondary: '#64748b',
            },
          }
        : {
            // Dark mode colors
            background: {
              default: '#0f0f23',
              paper: '#1a1a2e',
            },
            text: {
              primary: '#f1f5f9',
              secondary: '#94a3b8',
            },
          }),
    },
    typography: {
      fontFamily: '"Inter", "Poppins", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
      h1: { 
        fontWeight: 800,
        fontSize: '3.5rem',
        lineHeight: 1.2,
        letterSpacing: '-0.02em',
      },
      h2: { 
        fontWeight: 700,
        fontSize: '2.5rem',
        lineHeight: 1.3,
        letterSpacing: '-0.01em',
      },
      h3: { 
        fontWeight: 700,
        fontSize: '2rem',
        lineHeight: 1.4,
      },
      h4: { 
        fontWeight: 600,
        fontSize: '1.5rem',
        lineHeight: 1.4,
      },
      h5: { 
        fontWeight: 600,
        fontSize: '1.25rem',
        lineHeight: 1.5,
      },
      h6: { 
        fontWeight: 600,
        fontSize: '1.125rem',
        lineHeight: 1.5,
      },
      subtitle1: { 
        fontWeight: 500,
        fontSize: '1rem',
        lineHeight: 1.6,
      },
      subtitle2: { 
        fontWeight: 500,
        fontSize: '0.875rem',
        lineHeight: 1.6,
      },
      body1: {
        fontSize: '1rem',
        lineHeight: 1.6,
      },
      body2: {
        fontSize: '0.875rem',
        lineHeight: 1.6,
      },
      button: {
        fontWeight: 600,
        textTransform: 'none',
        fontSize: '0.9375rem',
        lineHeight: 1.6,
      },
    },
    shape: {
      borderRadius: 16,
    },
    components: {
      MuiButton: {
        defaultProps: {
          disableElevation: true,
        },
        styleOverrides: {
          root: {
            padding: '12px 32px',
            borderRadius: 12,
            fontWeight: 600,
            transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
            textTransform: 'none',
            '&:hover': {
              transform: 'translateY(-2px)',
            }
          },
          containedPrimary: {
            background: mode === 'light' 
              ? 'linear-gradient(135deg, #2563eb 0%, #1e40af 100%)' 
              : 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
            boxShadow: '0 4px 14px 0 rgba(37, 99, 235, 0.3)',
            '&:hover': {
              background: mode === 'light' 
                ? 'linear-gradient(135deg, #1e40af 0%, #1e3a8a 100%)' 
                : 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)',
              boxShadow: '0 6px 20px 0 rgba(37, 99, 235, 0.4)',
            }
          },
          containedSecondary: {
            background: mode === 'light' 
              ? 'linear-gradient(135deg, #10b981 0%, #059669 100%)' 
              : 'linear-gradient(135deg, #34d399 0%, #10b981 100%)',
            boxShadow: '0 4px 14px 0 rgba(16, 185, 129, 0.3)',
            '&:hover': {
              background: mode === 'light' 
                ? 'linear-gradient(135deg, #059669 0%, #047857 100%)' 
                : 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
              boxShadow: '0 6px 20px 0 rgba(16, 185, 129, 0.4)',
            }
          },
          outlined: {
            borderWidth: 2,
            borderColor: mode === 'light' ? '#e2e8f0' : '#334155',
            backgroundColor: mode === 'light' ? 'rgba(255, 255, 255, 0.8)' : 'rgba(26, 26, 46, 0.8)',
            backdropFilter: 'blur(10px)',
            '&:hover': {
              borderColor: mode === 'light' ? '#2563eb' : '#3b82f6',
              backgroundColor: mode === 'light' ? 'rgba(37, 99, 235, 0.05)' : 'rgba(59, 130, 246, 0.1)',
            }
          }
        },
      },
      MuiCard: {
        styleOverrides: {
          root: {
            borderRadius: 20,
            border: mode === 'light' ? '1px solid rgba(226, 232, 240, 0.8)' : '1px solid rgba(51, 65, 85, 0.8)',
            backgroundColor: mode === 'light' ? 'rgba(255, 255, 255, 0.9)' : 'rgba(26, 26, 46, 0.9)',
            backdropFilter: 'blur(20px)',
            boxShadow: mode === 'light' 
              ? '0 8px 32px 0 rgba(0, 0, 0, 0.04), 0 2px 16px 0 rgba(0, 0, 0, 0.02)' 
              : '0 8px 32px 0 rgba(0, 0, 0, 0.3), 0 2px 16px 0 rgba(0, 0, 0, 0.2)',
            transition: 'all 0.4s cubic-bezier(0.4, 0, 0.2, 1)',
            '&:hover': {
              transform: 'translateY(-8px)',
              boxShadow: mode === 'light' 
                ? '0 20px 64px 0 rgba(0, 0, 0, 0.08), 0 8px 32px 0 rgba(0, 0, 0, 0.04)' 
                : '0 20px 64px 0 rgba(0, 0, 0, 0.4), 0 8px 32px 0 rgba(0, 0, 0, 0.3)',
            }
          }
        }
      },
      MuiPaper: {
        defaultProps: {
          elevation: 0,
        },
        styleOverrides: {
          root: {
            borderRadius: 20,
            border: mode === 'light' ? '1px solid rgba(226, 232, 240, 0.8)' : '1px solid rgba(51, 65, 85, 0.8)',
            backgroundColor: mode === 'light' ? 'rgba(255, 255, 255, 0.9)' : 'rgba(26, 26, 46, 0.9)',
            backdropFilter: 'blur(20px)',
          }
        }
      },
      MuiAppBar: {
        defaultProps: {
          elevation: 0,
          color: 'transparent'
        },
        styleOverrides: {
          root: {
            backgroundColor: mode === 'light' ? 'rgba(255, 255, 255, 0.9)' : 'rgba(15, 15, 35, 0.9)',
            backdropFilter: 'blur(20px)',
            borderBottom: mode === 'light' 
              ? '1px solid rgba(226, 232, 240, 0.8)' 
              : '1px solid rgba(51, 65, 85, 0.8)'
          }
        }
      },
      MuiTextField: {
        defaultProps: {
          variant: 'outlined',
        },
        styleOverrides: {
          root: {
            '& .MuiOutlinedInput-root': {
              borderRadius: 12,
              backgroundColor: mode === 'light' ? 'rgba(255, 255, 255, 0.8)' : 'rgba(26, 26, 46, 0.8)',
              backdropFilter: 'blur(10px)',
              transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
              '&:hover': {
                backgroundColor: mode === 'light' ? 'rgba(255, 255, 255, 0.9)' : 'rgba(26, 26, 46, 0.9)',
              },
              '&.Mui-focused': {
                backgroundColor: mode === 'light' ? 'rgba(255, 255, 255, 1)' : 'rgba(26, 26, 46, 1)',
                boxShadow: '0 0 0 3px rgba(37, 99, 235, 0.1)',
              }
            }
          }
        }
      },
      MuiChip: {
        styleOverrides: {
          root: {
            borderRadius: 10,
            fontWeight: 500,
            backdropFilter: 'blur(10px)',
          },
          filled: {
            backgroundColor: mode === 'light' ? 'rgba(37, 99, 235, 0.1)' : 'rgba(59, 130, 246, 0.2)',
            color: mode === 'light' ? '#1e40af' : '#93c5fd',
          }
        }
      },
      MuiListItemButton: {
        styleOverrides: {
          root: {
            borderRadius: 12,
            margin: '4px 8px',
            '&.Mui-selected': {
              backgroundColor: 'rgba(37, 99, 235, 0.1)',
              '&:hover': {
                backgroundColor: 'rgba(37, 99, 235, 0.15)',
              }
            }
          }
        }
      },
      MuiContainer: {
        styleOverrides: {
          root: {
            paddingLeft: 24,
            paddingRight: 24,
          }
        }
      }
    },
  });
};

// Default to light theme, but allow dynamic creation
export const createAppTheme = getTheme;
export const theme = getTheme('light'); 