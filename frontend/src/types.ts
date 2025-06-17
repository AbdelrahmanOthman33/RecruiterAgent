export interface User {
  id: string;
  name: string;
  email: string;
}

export interface Applicant {
  id: string;
  name: string;
  email: string;
  // other applicant details
}

export interface Message {
  id: string;
  content: string;
  timestamp: Date;
  isUser?: boolean;
  selectedApplicantIds?: string[]; // IDs of applicants mentioned/selected in this message
}

export interface TimelineItem {
  type: 'agent_update' | 'tool_call' | 'tool_output';
  content: string;
  timestamp: Date;
}

export interface Chat {
  chat_id: string;
  job_id?: string;
  chat_name: string | null;
  job_description: string;
  messages: Message[];
  timeline?: TimelineItem[];
  job?: Job;
  created_at?: string;
  updated_at?: string;
}

export interface Job {
  job_id: string;
  job_title: string;
  job_description: string;
  application_stages?: string[];
  created_at?: string;
  chat_count?: number;
  chats?: Chat[];
}

export interface JobCreate {
  job_title: string;
  job_description: string;
  application_stages?: string[];
}

export interface JobApplication {
  application_id: string;
  job_id: string;
  applicant_id: string;
  status: string;
  applied_at?: string;
  notes?: string;
  fit_score?: number;
  short_reason?: string;
  applicant: ApplicantFull;
  job?: Job;
}

export interface ResumeUploadResult {
  filename: string;
  status: 'processed' | 'error';
  resume_markdown?: string;
  detail?: string;
}

export interface ApplicantFull {
  applicant_id: string;
  email: string;
  first_name: string;
  last_name: string;
  phone_number?: string;
  resume_markdown: string;
  socials?: Social[];
  created_at?: string;
}

export interface Social {
  social_id: string;
  platform: string;
  url: string;
}

export interface ApplicantCreate {
  email: string;
  first_name: string;
  last_name: string;
  phone_number?: string;
  resume_markdown: string;
  socials?: SocialCreate[];
}

export interface SocialCreate {
  platform: string;
  url: string;
}

export interface ScanApplicant {
  applicant_id: string;
  first_name: string;
  last_name: string;
  email: string;
  fit_score?: number;
  short_reason?: string;
}
