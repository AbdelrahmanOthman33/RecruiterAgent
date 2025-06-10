import { createTheme } from '@mui/material/styles';

const getTheme = (mode: 'light' | 'dark') => {
  return createTheme({
    palette: {
      mode,
      primary: {
        main: '#0052cc', // A professional blue
        light: '#4c7cff',
        dark: '#002a8c',
      },
      secondary: {
        main: '#6c757d', // A neutral secondary color
      },
      ...(mode === 'light'
        ? {
            // Light mode colors
            background: {
              default: '#f4f6f8',
              paper: '#ffffff',
            },
            text: {
              primary: '#212b36',
              secondary: '#637381',
            },
          }
        : {
            // Dark mode colors
            background: {
              default: '#121212',
              paper: '#1e1e1e',
            },
            text: {
              primary: '#ffffff',
              secondary: '#b3b3b3',
            },
          }),
    },
    typography: {
      fontFamily: 'Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
      h1: { fontWeight: 700 },
      h2: { fontWeight: 700 },
      h3: { fontWeight: 700 },
      h4: { fontWeight: 700 },
      h5: { fontWeight: 600 },
      h6: { fontWeight: 600 },
      subtitle1: { fontWeight: 600 },
      button: {
        fontWeight: 600,
        textTransform: 'none',
      },
    },
    shape: {
      borderRadius: 8,
    },
    components: {
      MuiButton: {
        defaultProps: {
          disableElevation: true,
        },
        styleOverrides: {
          root: {
            padding: '10px 24px',
          },
          containedPrimary: {
            '&:hover': {
              backgroundColor: mode === 'light' ? '#003e99' : '#1976d2',
            }
          }
        },
      },
      MuiCard: {
        styleOverrides: {
          root: {
            borderRadius: 12,
            boxShadow: mode === 'light' 
              ? '0 4px 12px 0 rgba(0,0,0,0.05)' 
              : '0 4px 12px 0 rgba(0,0,0,0.3)',
            transition: 'transform 0.3s, box-shadow 0.3s',
            '&:hover': {
              boxShadow: mode === 'light' 
                ? '0 8px 24px 0 rgba(0,0,0,0.1)' 
                : '0 8px 24px 0 rgba(0,0,0,0.4)',
              transform: 'translateY(-4px)'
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
            borderRadius: 12,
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
            borderBottom: mode === 'light' 
              ? '1px solid #e0e0e0' 
              : '1px solid #333333'
          }
        }
      },
      MuiTextField: {
        defaultProps: {
          variant: 'outlined',
        },
      },
      MuiOutlinedInput: {
        styleOverrides: {
          root: {
            borderRadius: 8,
          }
        }
      },
      MuiListItemButton: {
        styleOverrides: {
          root: {
            '&.Mui-selected': {
              backgroundColor: 'rgba(0, 82, 204, 0.08)',
              '&:hover': {
                backgroundColor: 'rgba(0, 82, 204, 0.12)',
              }
            }
          }
        }
      }
    },
  });
};

// Default to light theme, but allow dynamic creation
export const createAppTheme = getTheme;
export const theme = getTheme('light'); 