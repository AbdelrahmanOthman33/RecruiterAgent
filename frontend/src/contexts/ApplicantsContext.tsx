import React, { createContext, useContext, useEffect, useRef, useState, ReactNode } from 'react';
import type { ApplicantFull } from '../types';
import { fetchWithETag } from '../utils/etagFetch';

interface ApplicantsContextType {
  applicants: ApplicantFull[];
  searchApplicants: (query: string) => Promise<ApplicantFull[]>;
  refreshApplicants: () => Promise<void>;
}

const ApplicantsContext = createContext<ApplicantsContextType | undefined>(undefined);
const API_BASE = 'http://localhost:8000';

export const ApplicantsProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [applicants, setApplicants] = useState<ApplicantFull[]>([]);
  const searchTimeout = useRef<number | null>(null);
  const pending = useRef<{ query: string; resolve: (results: ApplicantFull[]) => void; reject: (e: unknown) => void } | null>(null);

  useEffect(() => {
    const loadInitial = async () => {
      try {
        const res = await fetchWithETag(`${API_BASE}/applicants?skip=0&limit=100`);
        if (res.ok) {
          setApplicants(await res.json());
          return;
        }
      } catch {
        // ignore
      }
      try {
        const res = await fetchWithETag(`${API_BASE}/applicants`);
        if (res.ok) {
          setApplicants(await res.json());
        }
      } catch (err) {
        console.error('Failed to fetch applicants', err);
      }
    };
    loadInitial();
  }, []);

  const refreshApplicants = async () => {
    try {
      const res = await fetchWithETag(`${API_BASE}/applicants`);
      if (res.ok) {
        setApplicants(await res.json());
      }
    } catch (err) {
      console.error('Failed to fetch applicants', err);
    }
  };

  const searchApplicants = (query: string): Promise<ApplicantFull[]> => {
    if (searchTimeout.current) {
      clearTimeout(searchTimeout.current);
    }
    return new Promise((resolve, reject) => {
      pending.current = { query, resolve, reject };
      searchTimeout.current = window.setTimeout(async () => {
        if (!pending.current) return;
        const { query: q, resolve, reject } = pending.current;
        pending.current = null;
        try {
          const res = await fetchWithETag(`${API_BASE}/applicants?search=${encodeURIComponent(q)}&limit=20`);
          if (res.ok) {
            resolve(await res.json());
            return;
          }
        } catch {
          // ignore
        }
        try {
          const res = await fetchWithETag(`${API_BASE}/applicants`);
          if (res.ok) {
            const data: ApplicantFull[] = await res.json();
            const filtered = data.filter(a => `${a.first_name} ${a.last_name}`.toLowerCase().includes(q.toLowerCase())).slice(0, 20);
            resolve(filtered);
            return;
          }
        } catch (e) {
          reject(e);
          return;
        }
        resolve([]);
      }, 300);
    });
  };

  return (
    <ApplicantsContext.Provider value={{ applicants, searchApplicants, refreshApplicants }}>
      {children}
    </ApplicantsContext.Provider>
  );
};

export const useApplicants = (): ApplicantsContextType => {
  const ctx = useContext(ApplicantsContext);
  if (!ctx) throw new Error('useApplicants must be used within an ApplicantsProvider');
  return ctx;
};
