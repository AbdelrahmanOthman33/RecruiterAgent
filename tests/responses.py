import json
from types import SimpleNamespace
from unittest.mock import patch

GET = 'GET'
POST = 'POST'

class RequestsMock:
    def __init__(self, assert_all_requests_are_fired=True):
        self.assert_all = assert_all_requests_are_fired
        self.callbacks = []
        self.patcher = None

    def __enter__(self):
        self.patcher = patch('requests.sessions.Session.request', self._dispatch)
        self.patcher.start()
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.patcher:
            self.patcher.stop()
        if self.assert_all and self.callbacks:
            raise AssertionError('Not all requests were fired')

    def add_callback(self, method, url, callback):
        self.callbacks.append((method.upper(), url, callback))

    def _dispatch(self, session, method, url, *args, **kwargs):
        for idx, (m, u, cb) in enumerate(self.callbacks):
            if m == method.upper() and u == url:
                self.callbacks.pop(idx)
                req = SimpleNamespace(headers=kwargs.get('headers', {}), body=kwargs.get('data') or kwargs.get('json'))
                status, headers, body = cb(req)
                return _MockResponse(status, headers, body)
        raise AssertionError(f'Unexpected request: {method} {url}')

class _MockResponse:
    def __init__(self, status, headers, body):
        self.status_code = status
        self.headers = headers
        self._body = body if isinstance(body, bytes) else str(body).encode()

    def json(self):
        return json.loads(self._body.decode()) if self._body else None

    def raise_for_status(self):
        if self.status_code >= 400:
            raise Exception(f'{self.status_code} Error')

    @property
    def text(self):
        return self._body.decode()
