import React, { createContext, useContext, useEffect, useRef, useState, useMemo } from 'react';
import type { ReactNode } from 'react';
import type { ApplicantFull } from '../types';
import { fetchWithETag } from '../utils/etagFetch';
import { debounce } from '../utils/debounce';
import { API_BASE } from '../config';
import { useAuth } from './AuthContext';

interface ApplicantsContextType {
  applicants: ApplicantFull[];
  searchApplicants: (query: string) => Promise<ApplicantFull[]>;
}

const ApplicantsContext = createContext<ApplicantsContextType | undefined>(undefined);

export const ApplicantsProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const { token } = useAuth();
  const [applicants, setApplicants] = useState<ApplicantFull[]>([]);
  const pending = useRef<{ query: string; resolve: (results: ApplicantFull[]) => void; reject: (e: unknown) => void } | null>(null);
  const debouncedFetch = useMemo(
    () =>
      debounce(async () => {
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
            const filtered = data
              .filter(a => `${a.first_name} ${a.last_name}`.toLowerCase().includes(q.toLowerCase()))
              .slice(0, 20);
            resolve(filtered);
            return;
          }
        } catch (e) {
          reject(e);
          return;
        }
        resolve([]);
      }, 300),
    [token]
  );

  useEffect(() => {
    if (!token) {
      setApplicants([]);
      return;
    }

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
  }, [token]);

  const searchApplicants = (query: string): Promise<ApplicantFull[]> => {
    return new Promise((resolve, reject) => {
      pending.current = { query, resolve, reject };
      debouncedFetch();
    });
  };

  return (
    <ApplicantsContext.Provider value={{ applicants, searchApplicants }}>
      {children}
    </ApplicantsContext.Provider>
  );
};

export const useApplicants = (): ApplicantsContextType => {
  const ctx = useContext(ApplicantsContext);
  if (!ctx) throw new Error('useApplicants must be used within an ApplicantsProvider');
  return ctx;
};
