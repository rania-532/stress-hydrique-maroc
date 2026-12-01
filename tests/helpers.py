"""Faux objets HTTP pour tester les clients sans réseau."""
 
 
class FakeResponse:
    def __init__(self, payload=None, content=b"", status=200):
        self._payload, self.content, self.status_code = payload, content, status
 
    def raise_for_status(self):
        if self.status_code >= 400:
            import requests
 
            raise requests.HTTPError(f"HTTP {self.status_code}")
 
    def json(self):
        return self._payload
 
    def iter_content(self, chunk_size=1):
        yield self.content
 
 
class FakeSession:
    """Session HTTP factice : enregistre les appels et renvoie des réponses prévues."""
 
    def __init__(self, routes):
        self.routes, self.calls = routes, []
 
    def _route(self, method, url, **kw):
        self.calls.append((method, url, kw))
        for (m, suffix), resp in self.routes.items():
            if m == method and url.endswith(suffix):
                return resp
        raise AssertionError(f"Appel inattendu {method} {url}")
 
    def get(self, url, **kw):
        return self._route("GET", url, **kw)
 
    def post(self, url, **kw):
        return self._route("POST", url, **kw)
