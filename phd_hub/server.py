"""Loopback browser UI. Mutations require the exact same origin."""
import json
import mimetypes
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from . import profile, store

WEB = Path(__file__).resolve().parents[1] / 'web'


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def send(self, status, value, content_type='application/json; charset=utf-8'):
        body = json.dumps(value, ensure_ascii=False).encode() if content_type.startswith('application/json') else value
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def allowed_host(self):
        return self.headers.get('Host') == f'127.0.0.1:{self.server.server_port}'

    def do_GET(self):
        if not self.allowed_host():
            return self.send(403, {'error': 'Use the printed loopback URL'})
        path = urlsplit(self.path).path
        try:
            if path == '/api/state':
                return self.send(200, dict(profile=profile.load(), portfolio=store.read()))
            if path.startswith('/api/runs/'):
                return self.send(200, store.imported_run(path.removeprefix('/api/runs/')))
            if path == '/api/health':
                return self.send(200, {'ok': True, 'product': 'PhD Compass', 'version': '0.1.0'})
            files = {'/': 'index.html', '/app.js': 'app.js', '/style.css': 'style.css'}
            if path not in files:
                return self.send(404, {'error': 'Not found'})
            file = WEB / files[path]
            return self.send(200, file.read_bytes(), mimetypes.guess_type(file.name)[0] + '; charset=utf-8')
        except (OSError, ValueError, KeyError) as error:
            return self.send(400, {'error': str(error)})

    def mutation(self):
        expected = f'http://127.0.0.1:{self.server.server_port}'
        if not self.allowed_host() or self.headers.get('Origin') != expected:
            return self.send(403, {'error': 'Mutation requires the local application origin'})
        try:
            length = int(self.headers.get('Content-Length', 0))
            if not 0 < length <= 256000 or self.headers.get('Content-Type', '').split(';')[0] != 'application/json':
                raise ValueError('Expected a JSON body below 256 KB')
            body = json.loads(self.rfile.read(length))
            path = urlsplit(self.path).path
            if self.command == 'POST' and path == '/api/profile':
                output = profile.save(body)
            elif self.command == 'POST' and path == '/api/leads':
                output = store.add_lead(body)
            elif self.command == 'PATCH' and path.startswith('/api/leads/'):
                output = store.curate(path.removeprefix('/api/leads/'), body)
            else:
                return self.send(404, {'error': 'Unknown operation'})
            return self.send(200, output)
        except (ValueError, OSError, KeyError) as error:
            return self.send(400, {'error': str(error)})

    do_POST = mutation
    do_PATCH = mutation


def serve(port, open_browser=True):
    if not 0 <= port <= 65535:
        raise ValueError('Port must be from 0 to 65535')
    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    url = f'http://127.0.0.1:{server.server_port}'
    print(f'PhD Compass: {url}\nPrivate workspace: {profile.home()}\nCtrl+C stops the server.', flush=True)
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
