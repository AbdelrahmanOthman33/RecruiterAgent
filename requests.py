import json
import types

GET = 'GET'
POST = 'POST'

class Response:
    def __init__(self, status_code=200, headers=None, body=''):
        self.status_code = status_code
        self.headers = headers or {}
        self._body = body if isinstance(body, bytes) else str(body).encode()

    def json(self):
        return json.loads(self._body.decode()) if self._body else None

    def raise_for_status(self):
        if self.status_code >= 400:
            raise Exception(f'{self.status_code} Error')

    @property
    def text(self):
        return self._body.decode()

class Session:
    def request(self, method, url, **kwargs):
        return request(method, url, **kwargs)

sessions = types.SimpleNamespace(Session=Session)

def request(method, url, **kwargs):
    raise RuntimeError('HTTP requests are disabled in this test environment')

def get(url, **kwargs):
    return request('GET', url, **kwargs)

def post(url, **kwargs):
    return request('POST', url, **kwargs)
