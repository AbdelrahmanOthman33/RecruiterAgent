import React, { useEffect, useRef } from 'react';
import { Box, Typography, Paper, useTheme as useMuiTheme, Chip } from '@mui/material';
import { motion } from 'framer-motion';
import CodeIcon from '@mui/icons-material/Code';
import BuildIcon from '@mui/icons-material/Build';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import CheckCircleOutlineIcon from '@mui/icons-material/CheckCircleOutline';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

interface TimelineItem {
  type: 'agent_update' | 'tool_call' | 'tool_output';
  content: string;
  timestamp: Date;
}

interface TimelineProps {
  items: TimelineItem[];
}

const Timeline: React.FC<TimelineProps> = ({ items }) => {
  const theme = useMuiTheme();
  const containerRef = useRef<HTMLDivElement>(null);
  const rafId = useRef<number | null>(null);
  const userScrolledUpRef = useRef(false);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const handleScroll = (): void => {
      userScrolledUpRef.current =
        container.scrollTop + container.clientHeight < container.scrollHeight - 20;
    };

    container.addEventListener('scroll', handleScroll);
    return () => container.removeEventListener('scroll', handleScroll);
  }, []);

  useEffect(() => {
    const container = containerRef.current;
    if (!container || userScrolledUpRef.current) return;

    if (rafId.current !== null) {
      cancelAnimationFrame(rafId.current);
    }

    rafId.current = requestAnimationFrame(() => {
      if (!userScrolledUpRef.current && container) {
        container.scrollTop = container.scrollHeight;
      }
    });

    return () => {
      if (rafId.current !== null) {
        cancelAnimationFrame(rafId.current);
      }
    };
  }, [items]);

  const getTimelineItemStyle = (type: string) => {
    switch (type) {
      case 'agent_update':
        return {
          icon: <InfoOutlinedIcon fontSize="small" />,
          color: theme.palette.info.main,
          label: 'Update'
        };
      case 'tool_call':
        return {
          icon: <CodeIcon fontSize="small" />,
          color: theme.palette.secondary.main,
          label: 'Tool Call'
        };
      case 'tool_output':
        return {
          icon: <BuildIcon fontSize="small" />,
          color: theme.palette.warning.main,
          label: 'Tool Output'
        };
      default:
        return {
          icon: <CheckCircleOutlineIcon fontSize="small" />,
          color: theme.palette.text.secondary,
          label: 'Log'
        };
    }
  };

  return (
    <Box sx={{ p: 1.5, display: 'flex', flexDirection: 'column', height: '100%' }}>
        <Typography variant="subtitle1" sx={{ mb: 1.5, fontWeight: 'medium', fontSize: '0.95rem' }}>
            Analysis Progress
        </Typography>
        <Box ref={containerRef} sx={{ flex: 1, position: 'relative', pl: 2, overflowY: 'auto', '&::before': {
            content: '""',
            position: 'absolute',
            left: '8px',
            top: 0,
            bottom: 0,
            width: '1px',
            bgcolor: 'grey.300',
        } }}>
            {items.map((item, index) => {
            const { icon, color, label } = getTimelineItemStyle(item.type);
            return (
                <motion.div
                key={index}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
                >
                <Box sx={{ display: 'flex', gap: 1.5, mb: 1.5, position: 'relative', alignItems: 'flex-start' }}>
                    <Box
                    sx={{
                        position: 'absolute',
                        left: 0,
                        top: 0,
                        transform: 'translateX(-50%)',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        width: '16px',
                        height: '16px',
                        borderRadius: '50%',
                        bgcolor: 'background.default',
                        zIndex: 1
                    }}
                    >
                    <Box sx={{
                        width: 8,
                        height: 8,
                        borderRadius: '50%',
                        bgcolor: color,
                        border: `1px solid ${theme.palette.background.default}`
                    }}/>
                    </Box>
                    <Box sx={{ flex: 1, ml: 0.5 }}>
                        <Paper
                            variant="outlined"
                            sx={{
                                p: 1,
                                borderColor: 'grey.200',
                                bgcolor: 'background.paper'
                            }}
                        >
                            <Chip
                                icon={icon}
                                label={label}
                                size="small"
                                sx={{ 
                                    bgcolor: color, 
                                    color: theme.palette.getContrastText(color),
                                    mb: 0.5,
                                    height: '20px',
                                    fontSize: '0.7rem'
                                }}
                            />
                            <Typography component="div" variant="caption" color="text.secondary" sx={{ lineHeight: 1.3 }}>
                                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                                    {item.content}
                                </ReactMarkdown>
                            </Typography>
                        </Paper>
                    </Box>
                </Box>
                </motion.div>
            );
            })}
        </Box>
    </Box>
  );
};

export default Timeline; 