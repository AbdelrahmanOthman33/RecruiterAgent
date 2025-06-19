export type SSEClose = () => void;

export function streamWithAuth(url: string, onMessage: (data: any) => void, onError?: (err: any) => void): SSEClose {
  const token = localStorage.getItem('token');
  const controller = new AbortController();
  const headers = new Headers();
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  fetch(url, { headers, signal: controller.signal })
    .then((response) => {
      if (!response.ok || !response.body) {
        throw new Error('Failed to connect');
      }
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      const read = (): void => {
        reader.read().then(({ done, value }) => {
          if (done) {
            return;
          }
          buffer += decoder.decode(value, { stream: true });
          const events = buffer.split(/\r?\n\r?\n/);
          buffer = events.pop() || '';
          for (const event of events) {
            const lines = event.split(/\r?\n/);
            for (const line of lines) {
              if (line.startsWith('data:')) {
                const text = line.slice(5).trim();
                try {
                  onMessage(JSON.parse(text));
                } catch {
                  onMessage(text);
                }
              }
            }
          }
          read();
        }).catch(err => {
          if (onError) onError(err);
        });
      };
      read();
    })
    .catch((err) => {
      if (onError) onError(err);
    });

  return () => controller.abort();
}
