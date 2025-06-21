import './App.css'
import { ChatProvider } from './contexts/ChatContext';
import { ThemeProvider } from './contexts/ThemeContext';
import { ApplicantsProvider } from './contexts/ApplicantsContext';
import type { ReactNode } from 'react';

interface AppProps {
  children: ReactNode;
}

function App({ children }: AppProps) {
  return (
    <ThemeProvider>
      <ApplicantsProvider>
        <ChatProvider>
          {children}
        </ChatProvider>
      </ApplicantsProvider>
    </ThemeProvider>
  );
}

export default App;
