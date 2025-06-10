import React, { createContext, useState, useContext } from 'react';
import type { ReactNode } from 'react';
import type { Job } from '../types';

interface ChatContextType {
  currentChatId: string | null;
  setCurrentChatId: (id: string | null) => void;
  currentJobDescription: string | null;
  setCurrentJobDescription: (desc: string | null) => void;
  currentJobId: string | null;
  setCurrentJobId: (id: string | null) => void;
  currentJob: Job | null;
  setCurrentJob: (job: Job | null) => void;
  initialMessages: any[];
  setInitialMessages: (messages: any[]) => void;
  handleChatSelect: (chatId: string, jobId?: string, jobDescription?: string, messages?: any[]) => void;
  handleJobSelect: (job: Job) => void;
}

const ChatContext = createContext<ChatContextType | undefined>(undefined);

export const ChatProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [currentChatId, setCurrentChatId] = useState<string | null>(null);
  const [currentJobDescription, setCurrentJobDescription] = useState<string | null>(null);
  const [currentJobId, setCurrentJobId] = useState<string | null>(null);
  const [currentJob, setCurrentJob] = useState<Job | null>(null);
  const [initialMessages, setInitialMessages] = useState<any[]>([]);

  const handleChatSelect = (chatId: string, jobId?: string, jobDescription?: string, messages?: any[]) => {
    setCurrentChatId(chatId);
    setCurrentJobId(jobId || null);
    setCurrentJobDescription(jobDescription || null);
    setInitialMessages(messages || []);
  };

  const handleJobSelect = (job: Job) => {
    setCurrentJob(job);
    setCurrentJobId(job.job_id);
    setCurrentJobDescription(job.job_description);
    // Clear current chat when selecting a job
    setCurrentChatId(null);
    setInitialMessages([]);
  };

  return (
    <ChatContext.Provider value={{
      currentChatId,
      setCurrentChatId,
      currentJobDescription,
      setCurrentJobDescription,
      currentJobId,
      setCurrentJobId,
      currentJob,
      setCurrentJob,
      initialMessages,
      setInitialMessages,
      handleChatSelect,
      handleJobSelect
    }}>
      {children}
    </ChatContext.Provider>
  );
};

export const useChat = () => {
  const context = useContext(ChatContext);
  if (context === undefined) {
    throw new Error('useChat must be used within a ChatProvider');
  }
  return context;
}; 