export async function fetchWithETag(url: string, options: RequestInit = {}): Promise<Response> {
  const method = options.method ? options.method.toUpperCase() : 'GET';
  const isGet = method === 'GET';
  const etagKey = `etag:${url}`;
  const bodyKey = `etag-body:${url}`;
  const typeKey = `etag-type:${url}`;

  const headers = new Headers(options.headers || {});
  const token = localStorage.getItem('token');
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }
  if (isGet) {
    const storedETag = localStorage.getItem(etagKey);
    if (storedETag) {
      headers.set('If-None-Match', storedETag);
    }
  }

  const response = await fetch(url, { ...options, headers });

  if (response.status === 401) {
    localStorage.removeItem('token');
    if (typeof window !== 'undefined') {
      window.location.assign('/login');
    }
    return response;
  }

  if (isGet) {
    if (response.status === 304) {
      const cached = localStorage.getItem(bodyKey);
      const type = localStorage.getItem(typeKey) || 'application/json';
      if (cached) {
        return new Response(cached, {
          status: 200,
          headers: { 'Content-Type': type, 'ETag': headers.get('If-None-Match') || '' },
        });
      }
    } else if (response.ok && response.status !== 204) {
      const etag = response.headers.get('ETag');
      if (etag) {
        const text = await response.clone().text();
        localStorage.setItem(etagKey, etag);
        localStorage.setItem(bodyKey, text);
        localStorage.setItem(typeKey, response.headers.get('Content-Type') || 'application/json');
      }
    }
  }

  return response;
}

export async function fetchWithAuth(url: string, options: RequestInit = {}): Promise<Response> {
  const headers = new Headers(options.headers || {});
  const token = localStorage.getItem('token');
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  const response = await fetch(url, { ...options, headers });

  if (response.status === 401) {
    localStorage.removeItem('token');
    if (typeof window !== 'undefined') {
      window.location.assign('/login');
    }
  }

  return response;
}
