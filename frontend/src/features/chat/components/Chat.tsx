import React, { useState, useEffect, useRef, useMemo } from 'react';
import { 
  Box, 
  TextField, 
  Button, 
  Typography, 
  Paper, 
  IconButton, 
  CircularProgress, 
  Avatar,
  Alert,
  Tooltip,
  Chip,
} from '@mui/material';
import ReactMarkdown from 'react-markdown';
import rehypeRaw from 'rehype-raw';
import Timeline from './Timeline';
import ApplicantSelector from './ApplicantSelector';
import SendIcon from '@mui/icons-material/Send';
import { motion, AnimatePresence } from 'framer-motion';
import type { TimelineItem, Message, ApplicantFull } from '../../../types';
import { useApplicants } from '../../../contexts/ApplicantsContext';
import { fetchWithETag } from '../../../utils/etagFetch';
import DoubleArrowIcon from '@mui/icons-material/DoubleArrow';
import type { Element } from 'hast';
import { FixedSizeList } from 'react-window';
import type { ListChildComponentProps } from 'react-window';
import { v4 as uuidv4 } from 'uuid';

interface ChatProps {
  chatId: string;
  jobId?: string;
  initialJobDescription?: string;
  initialMessages?: any[];
  onChatUpdate: () => void;
}

const Chat: React.FC<ChatProps> = ({ chatId, jobId, initialJobDescription, initialMessages = [], onChatUpdate }) => {
  const [message, setMessage] = useState('');
  const [jobDescription, setJobDescription] =useState(initialJobDescription || '');
  const [timelineItems, setTimelineItems] = useState<TimelineItem[]>([]);
  const [messages, setMessages] = useState<Message[]>([]);
  const [historyPage, setHistoryPage] = useState(0);
  const [hasMoreHistory, setHasMoreHistory] = useState(false);
  const historyPageSize = 50;
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isPristine, setIsPristine] = useState(false);
  const { applicants, searchApplicants } = useApplicants();
  const [selectedApplicants, setSelectedApplicants] = useState<ApplicantFull[]>([]);
  const [mentionResults, setMentionResults] = useState<ApplicantFull[]>([]);
  const [showMentionSuggestions, setShowMentionSuggestions] = useState(false);
  const [mentionQuery, setMentionQuery] = useState('');
  const [isApplicantSelectorOpen, setIsApplicantSelectorOpen] = useState(false);
  const [isDragOver, setIsDragOver] = useState(false);
  const [connectionStatus, setConnectionStatus] = useState<'connecting' | 'connected' | 'disconnected' | 'error'>('disconnected');

  const chatContainerRef = useRef<HTMLDivElement>(null);
  const listRef = useRef<FixedSizeList>(null);
  const [listHeight, setListHeight] = useState(400);
  const textFieldRef = useRef<HTMLInputElement>(null);
  const ws = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<number | null>(null);
  const reconnectAttempts = useRef(0);
  const maxReconnectAttempts = 5;

  // Handle WebSocket messages
  const handleWebSocketMessage = (event: MessageEvent) => {
    try {
      const data = JSON.parse(event.data);

      if (data.type === 'message') {
        setMessages(prev => [...prev, { id: uuidv4(), content: data.content, timestamp: new Date(), isUser: false }]);
      } else if (['agent_update', 'tool_call', 'tool_output'].includes(data.type)) {
        setTimelineItems(prev => [...prev, { type: data.type, content: data.content, timestamp: new Date() }]);
      } else if (data.type === 'complete') {
        setIsLoading(false);
        if (isPristine) {
          onChatUpdate();
          setIsPristine(false);
        }
      } else if (data.type === 'error') {
        setError(data.content || 'An unknown error occurred.');
        setIsLoading(false);
      }
    } catch (error) {
      console.error('Error parsing WebSocket message:', error);
    }
  };

  // Connect to WebSocket
  const connectWebSocket = () => {
    if (ws.current && (ws.current.readyState === WebSocket.CONNECTING || ws.current.readyState === WebSocket.OPEN)) {
      return;
    }

    setConnectionStatus('connecting');
    ws.current = new WebSocket('ws://localhost:8000/ws');

    ws.current.onopen = () => {
      console.log('WebSocket connected');
      setConnectionStatus('connected');
      setError(null);
      reconnectAttempts.current = 0;
    };

    ws.current.onclose = (event) => {
      console.log('WebSocket disconnected:', event.code, event.reason);
      setConnectionStatus('disconnected');
      
      // Don't reconnect if it was a manual close
      if (event.code !== 1000 && reconnectAttempts.current < maxReconnectAttempts) {
        const delay = Math.min(1000 * Math.pow(2, reconnectAttempts.current), 30000);
        console.log(`Attempting to reconnect in ${delay}ms (attempt ${reconnectAttempts.current + 1}/${maxReconnectAttempts})`);
        
        reconnectTimeoutRef.current = setTimeout(() => {
          reconnectAttempts.current++;
          connectWebSocket();
        }, delay);
      } else if (reconnectAttempts.current >= maxReconnectAttempts) {
        setError('Connection lost. Please refresh the page to reconnect.');
        setConnectionStatus('error');
      }
    };

    ws.current.onerror = (error) => {
      console.error('WebSocket error:', error);
      setConnectionStatus('error');
      setError('Connection failed. Please check your connection and try again.');
      setIsLoading(false);
    };

    ws.current.onmessage = handleWebSocketMessage;
  };

  // Initialize WebSocket connection when component mounts or chatId changes
  useEffect(() => {
    connectWebSocket();

    return () => {
      // Cleanup function
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (ws.current) {
        ws.current.close(1000, 'Component unmounting');
        ws.current = null;
      }
    };
  }, [chatId]);

  useEffect(() => {
    // This effect handles the initial setup and resets when props change
    // Only reset if we actually have new data or the chat is empty
    const newMessages = (initialMessages || []).map(msg => ({ ...msg, timestamp: new Date(msg.timestamp) }));
    const newChatMessages = newMessages
      .filter(msg => msg.type === 'message')
      .map(({ content, timestamp, is_user }) => ({ id: uuidv4(), content, timestamp, isUser: is_user }));
    
    // Only update if the messages have actually changed or if current messages are empty
    const hasMessageChanges = messages.length === 0 || 
      JSON.stringify(newChatMessages) !== JSON.stringify(messages.map(msg => ({ 
        content: msg.content, 
        timestamp: msg.timestamp, 
        isUser: msg.isUser 
      })));
    
    if (hasMessageChanges) {
      setJobDescription(initialJobDescription || '');
      setMessages(newChatMessages);
      setIsPristine(newChatMessages.length === 0);
      setHasMoreHistory(newChatMessages.length === historyPageSize);
      setHistoryPage(0);

      const lastUserMessage = [...newMessages]
        .filter(msg => msg.type === 'message' && msg.is_user)
        .pop();

      if (lastUserMessage) {
        const progressMessages = newMessages
          .filter(msg => msg.type !== 'message' && msg.timestamp > lastUserMessage.timestamp)
          .map(({ type, content, timestamp }) => ({ type, content, timestamp }));
        setTimelineItems(progressMessages);
      } else {
        setTimelineItems([]);
      }
    }

  }, [chatId, initialJobDescription, initialMessages]);
  
  useEffect(() => {
    if (chatContainerRef.current) {
      setListHeight(chatContainerRef.current.clientHeight);
    }
  }, []);

  useEffect(() => {
    if (listRef.current) {
      listRef.current.scrollToItem(messages.length - 1);
    }
  }, [messages]);


  const handleSend = async () => {
    if (!message.trim() || isLoading) return;
    
    // Ensure WebSocket is connected
    if (!ws.current || ws.current.readyState !== WebSocket.OPEN) {
      if (connectionStatus !== 'connecting') {
        connectWebSocket();
      }
      setError('Connecting... Please wait a moment and try again.');
      return;
    }

    let processedMessage = message;
    selectedApplicants.forEach(applicant => {
      const fullName = `@${applicant.first_name} ${applicant.last_name}`;
      const regex = new RegExp(fullName, "g");
      processedMessage = processedMessage.replace(regex, `<span class="mention" data-id="${applicant.applicant_id}">${fullName}</span>`);
    });

    const selectedApplicantIds = selectedApplicants.map(applicant => applicant.applicant_id);
    const userMessage: Message = {
      id: uuidv4(),
      content: processedMessage,
      timestamp: new Date(),
      isUser: true,
      selectedApplicantIds: selectedApplicantIds.length > 0 ? selectedApplicantIds : undefined
    };
    setMessages(prev => [...prev, userMessage]);
    setTimelineItems([]);
    setIsLoading(true);
    setError(null);
    
    try {
      ws.current.send(JSON.stringify({
        message: message,
        job_description: jobDescription,
        chat_id: chatId,
        job_id: jobId,
        applicant_ids: selectedApplicantIds.length > 0 ? selectedApplicantIds : undefined
      }));
      setMessage('');
      setSelectedApplicants([]); // Clear selected applicants after sending
    } catch (error) {
      console.error('Error sending message:', error);
      setError('Failed to send message. Please try again.');
      setIsLoading(false);
    }
  };

  const handleApplicantDrop = (applicant: ApplicantFull) => {
    if (!selectedApplicants.find(a => a.applicant_id === applicant.applicant_id)) {
      setSelectedApplicants(prev => [...prev, applicant]);
    }
  };

  const loadOlderMessages = async () => {
    try {
      const res = await fetchWithETag(
        `http://localhost:8000/chats/${chatId}/messages?skip=${messages.length}&limit=${historyPageSize}`
      );
      if (res.ok) {
        const data = await res.json();
        setMessages(prev => {
          const mapped = data.messages.map((m: any) => ({ id: uuidv4(), content: m.content, timestamp: new Date(m.timestamp), isUser: m.is_user }));
          const combined = [...prev, ...mapped];
          setHasMoreHistory(combined.length < data.total_count);
          return combined;
        });
        setHistoryPage(prev => prev + 1);
      }
    } catch (error) {
      console.error('Failed to load older messages', error);
    }
  };

  const removeSelectedApplicant = (applicantId: string) => {
    setSelectedApplicants(prev => prev.filter(a => a.applicant_id !== applicantId));
  };

  const handleMessageChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const value = e.target.value;
    setMessage(value);
    
    // Handle @ mentions
    const lastAtIndex = value.lastIndexOf('@');
    if (lastAtIndex !== -1) {
      const textAfterAt = value.slice(lastAtIndex + 1);
      const spaceIndex = textAfterAt.indexOf(' ');
      const query = spaceIndex === -1 ? textAfterAt : textAfterAt.slice(0, spaceIndex);
      
      if (spaceIndex === -1 && query.length >= 0) {
        setMentionQuery(query);
        setShowMentionSuggestions(true);
      } else {
        setShowMentionSuggestions(false);
      }
    } else {
      setShowMentionSuggestions(false);
    }
  };

  const insertMention = (applicant: ApplicantFull) => {
    const lastAtIndex = message.lastIndexOf('@');
    const beforeAt = message.slice(0, lastAtIndex);
    const afterAt = message.slice(lastAtIndex + 1);
    const spaceIndex = afterAt.indexOf(' ');
    const remaining = spaceIndex === -1 ? '' : afterAt.slice(spaceIndex);
    
    const newMessage = `${beforeAt}@${applicant.first_name} ${applicant.last_name}${remaining}`;
    setMessage(newMessage);
    setShowMentionSuggestions(false);
    
    // Add to selected applicants if not already selected
    if (!selectedApplicants.find(a => a.applicant_id === applicant.applicant_id)) {
      setSelectedApplicants(prev => [...prev, applicant]);
    }
    
    // Focus back on text field
    if (textFieldRef.current) {
      textFieldRef.current.focus();
    }
  };

  useEffect(() => {
    if (!showMentionSuggestions) {
      setMentionResults([]);
      return;
    }
    const t = setTimeout(() => {
      searchApplicants(mentionQuery)
        .then(setMentionResults)
        .catch(() => setMentionResults([]));
    }, 250);
    return () => clearTimeout(t);
  }, [mentionQuery, showMentionSuggestions, searchApplicants]);

  const filteredApplicants = showMentionSuggestions ? mentionResults.slice(0, 5) : [];

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(false);
    
    console.log('Drop event triggered');
    const data = e.dataTransfer.getData('application/json');
    console.log('Dropped data:', data);
    
    if (data) {
      try {
        const applicant = JSON.parse(data) as ApplicantFull;
        console.log('Parsed applicant:', applicant);
        handleApplicantDrop(applicant);
      } catch (error) {
        console.error('Error parsing dropped data:', error);
      }
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    e.dataTransfer.dropEffect = 'copy';
  };

  const handleDragEnter = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    // Only set isDragOver to false if we're leaving the main container
    if (!e.currentTarget.contains(e.relatedTarget as Node)) {
      setIsDragOver(false);
    }
  };

  // Handlers for mutually exclusive panel toggling
  const handleTimelineToggle = () => {
    if (isApplicantSelectorOpen) {
      // If applicants are open, close them and open timeline
      setIsApplicantSelectorOpen(false);
    }
    // Timeline is always the opposite of applicant selector
    // Since applicant selector is now closed, timeline will be visible
  };

  const handleApplicantSelectorToggle = () => {
    setIsApplicantSelectorOpen(!isApplicantSelectorOpen);
    // Timeline visibility is automatically opposite of applicant selector
  };

  // Calculate timeline visibility based on applicant selector state
  const isTimelineOpen = !isApplicantSelectorOpen;

  return (
    <motion.div
      key={chatId}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.15 }}
      style={{ display: 'flex', height: '100%', overflow: 'hidden' }}
    >
        <Box 
            sx={{ 
              flex: 1, 
              display: 'flex', 
              flexDirection: 'column', 
              minWidth: 0,
              position: 'relative',
              // Visual feedback for drag over
              bgcolor: isDragOver ? 'action.hover' : 'transparent',
              border: isDragOver ? '2px dashed' : '2px solid transparent',
              borderColor: isDragOver ? 'primary.main' : 'transparent',
              transition: 'all 0.2s ease-in-out',
            }}
            onDrop={handleDrop}
            onDragOver={handleDragOver}
            onDragEnter={handleDragEnter}
            onDragLeave={handleDragLeave}
        >
            {/* Drop zone indicator */}
            {isDragOver && (
              <Box
                sx={{
                  position: 'absolute',
                  top: 0,
                  left: 0,
                  right: 0,
                  bottom: 0,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  bgcolor: 'rgba(25, 118, 210, 0.1)',
                  zIndex: 1000,
                  pointerEvents: 'none',
                }}
              >
                <Paper
                  elevation={8}
                  sx={{
                    p: 3,
                    textAlign: 'center',
                    bgcolor: 'primary.main',
                    color: 'primary.contrastText',
                    borderRadius: 2,
                  }}
                >
                  <Typography variant="h6" gutterBottom>
                    Drop applicant here
                  </Typography>
                  <Typography variant="body2">
                    Release to add to chat
                  </Typography>
                </Paper>
              </Box>
            )}

            <Box
                ref={chatContainerRef}
                sx={{
                flexGrow: 1,
                overflow: 'hidden',
                p: 3
                }}
            >
                {hasMoreHistory && (
                    <Box sx={{ textAlign: 'center', mb: 2 }}>
                        <Button size="small" variant="outlined" onClick={loadOlderMessages}>Load older messages</Button>
                    </Box>
                )}
                <FixedSizeList
                    ref={listRef}
                    height={listHeight}
                    width="100%"
                    itemSize={100}
                    itemCount={messages.length}
                    itemData={messages}
                >
                    {({ index, style, data }: ListChildComponentProps<Message[]>) => {
                        const msg = data[index];
                        const messageContent = useMemo(() => (
                            <>
                                <ReactMarkdown
                                  rehypePlugins={[rehypeRaw]}
                                  components={{
                                    // @ts-ignore
                                    span: ({node, className, children, ...props}) => {
                                      if (className === 'mention') {
                                        const text = React.Children.toArray(children).join('');
                                        return (
                                          <Chip
                                            avatar={<Avatar>{text.charAt(1)}</Avatar>}
                                            label={text}
                                            size="small"
                                            sx={{
                                              color: 'inherit',
                                              borderColor: 'currentColor',
                                              backgroundColor: 'rgba(255, 255, 255, 0.2)',
                                              '& .MuiChip-label': { color: 'inherit' },
                                              '& .MuiChip-avatar': { color: 'inherit', backgroundColor: 'transparent' },
                                            }}
                                            />
                                        );
                                      }
                                      return <span className={className} {...props}>{children}</span>;
                                    }
                                  }}
                                >{msg.content}</ReactMarkdown>
                                {msg.selectedApplicantIds && msg.selectedApplicantIds.length > 0 && (
                                    <Box sx={{ mt: 1, pt: 1, borderTop: '1px solid', borderColor: 'currentColor', opacity: 0.3 }}>
                                        <Typography variant="caption" sx={{ opacity: 0.8 }}>
                                            Discussing applicants:
                                        </Typography>
                                        <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
                                            {msg.selectedApplicantIds.map((id) => {
                                                const applicant = applicants.find(a => a.applicant_id === id);
                                                return applicant ? (
                                                    <Chip
                                                        key={id}
                                                        label={`${applicant.first_name} ${applicant.last_name}`}
                                                        size="small"
                                                        variant="outlined"
                                                        sx={{
                                                            color: 'inherit',
                                                            borderColor: 'currentColor',
                                                            '& .MuiChip-label': { color: 'inherit' }
                                                        }}
                                                    />
                                                ) : null;
                                            })}
                                        </Box>
                                    </Box>
                                )}
                            </>
                        ), [msg.id]);

                        return (
                            <div style={style}>
                                <motion.div
                                    initial={{ opacity: 0, y: 10 }}
                                    animate={{ opacity: 1, y: 0 }}
                                    exit={{ opacity: 0, y: -10 }}
                                    transition={{ duration: 0.2, ease: "easeOut" }}
                                >
                                    <Box sx={{ display: 'flex', justifyContent: msg.isUser ? 'flex-end' : 'flex-start' }}>
                                        {msg.isUser ? (
                                            <Paper
                                                elevation={1}
                                                sx={{
                                                    p: 2,
                                                    maxWidth: '70%',
                                                    bgcolor: 'primary.main',
                                                    color: 'primary.contrastText',
                                                    borderRadius: 2,
                                                }}
                                            >
                                                {messageContent}
                                            </Paper>
                                        ) : (
                                            <Box sx={{ width: '100%' }}>
                                                {messageContent}
                                            </Box>
                                        )}
                                    </Box>
                                </motion.div>
                            </div>
                        );
                    }}
                </FixedSizeList>
                {isLoading && (
                    <Box sx={{ display: 'flex', justifyContent: 'flex-start', alignItems: 'center', gap: 1, p: 1.5 }}>
                        <CircularProgress size={20} />
                        <Typography variant="body2" color="text.secondary">AI is thinking...</Typography>
                    </Box>
                )}
            </Box>

            {/* Input Section */}
            <Paper 
                elevation={3} 
                sx={{ 
                    m: 2, 
                    p: 2, 
                    borderRadius: 2,
                    border: '1px solid',
                    borderColor: 'divider'
                }}
            >
                {/* Connection Status */}
                {connectionStatus !== 'connected' && (
                    <Alert 
                        severity={connectionStatus === 'error' ? 'error' : 'warning'} 
                        sx={{ mb: 2 }}
                    >
                        {connectionStatus === 'connecting' && 'Connecting to chat server...'}
                        {connectionStatus === 'disconnected' && 'Disconnected from chat server. Attempting to reconnect...'}
                        {connectionStatus === 'error' && (error || 'Connection error. Please refresh the page.')}
                    </Alert>
                )}
                
                {error && connectionStatus === 'connected' && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
                
                {/* Selected Applicants */}
                {selectedApplicants.length > 0 && (
                    <Box sx={{ mb: 2 }}>
                        <Typography variant="caption" color="text.secondary" gutterBottom>
                            Selected applicants:
                        </Typography>
                        <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mt: 1 }}>
                            {selectedApplicants.map((applicant) => (
                                <Chip
                                    key={applicant.applicant_id}
                                    label={`${applicant.first_name} ${applicant.last_name}`}
                                    onDelete={() => removeSelectedApplicant(applicant.applicant_id)}
                                    size="small"
                                    color="primary"
                                />
                            ))}
                        </Box>
                    </Box>
                )}
                
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, position: 'relative' }}>
                <TextField
                    fullWidth
                    variant="outlined"
                    placeholder="Type your message... Use @ to mention applicants"
                    value={message}
                    onChange={handleMessageChange}
                    onKeyPress={(e) => e.key === 'Enter' && !e.shiftKey && handleSend()}
                    disabled={isLoading || connectionStatus !== 'connected'}
                    multiline
                    maxRows={5}
                    inputRef={textFieldRef}
                />
                
                {/* Mention Suggestions */}
                {showMentionSuggestions && filteredApplicants.length > 0 && (
                    <Paper
                        elevation={8}
                        sx={{
                            position: 'absolute',
                            bottom: '60px',
                            left: 0,
                            right: '70px',
                            maxHeight: 200,
                            overflowY: 'auto',
                            zIndex: 1000,
                        }}
                    >
                        {filteredApplicants.map((applicant) => (
                            <Box
                                key={applicant.applicant_id}
                                sx={{
                                    p: 1,
                                    display: 'flex',
                                    alignItems: 'center',
                                    cursor: 'pointer',
                                    '&:hover': { bgcolor: 'action.hover' },
                                }}
                                onClick={() => insertMention(applicant)}
                            >
                                <Avatar sx={{ mr: 1, width: 24, height: 24, fontSize: '0.75rem' }}>
                                    {applicant.first_name.charAt(0)}{applicant.last_name.charAt(0)}
                                </Avatar>
                                <Typography variant="body2">
                                    {applicant.first_name} {applicant.last_name}
                                </Typography>
                            </Box>
                        ))}
                    </Paper>
                )}

                <Button 
                    variant="contained" 
                    onClick={handleSend} 
                    disabled={isLoading || !message.trim() || connectionStatus !== 'connected'}
                    sx={{
                    height: '56px',
                    minWidth: '56px',
                    p: 0,
                    }}
                >
                    <SendIcon />
                </Button>
                </Box>
            </Paper>
        </Box>
        
        <Box sx={{ 
            display: 'flex', 
            alignItems: 'center', 
            borderLeft: '1px solid', 
            borderColor: 'divider',
        }}>
            <Tooltip title={isTimelineOpen ? "Hide Progress" : "Show Progress"}>
                <IconButton 
                    onClick={handleTimelineToggle}
                    size="small"
                >
                    <DoubleArrowIcon sx={{ 
                        transform: isTimelineOpen ? 'rotate(180deg)' : 'rotate(0deg)',
                        transition: 'transform 0.3s'
                    }} />
                </IconButton>
            </Tooltip>
        </Box>
        
        <Box
            component={Paper}
            square
            elevation={2}
            sx={{ 
                width: isTimelineOpen ? 400 : 0,
                height: '100%',
                transition: 'width 0.3s ease-in-out',
                display: 'flex',
                flexDirection: 'column',
                flexShrink: 0,
                border: 'none'
            }}
        >
            <Timeline items={timelineItems} />
        </Box>
        
        {/* Applicant Selector */}
        <ApplicantSelector
            applicants={applicants}
            onApplicantSelect={handleApplicantDrop}
            isOpen={isApplicantSelectorOpen}
            onToggle={handleApplicantSelectorToggle}
        />
    </motion.div>
  );
};

export default Chat; 