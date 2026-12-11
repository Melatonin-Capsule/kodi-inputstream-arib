#!/usr/bin/env python3
"""Add Kodi InputStream properties to the existing Mirakurun playlist.

Media URLs, channel metadata and XMLTV URL are preserved. This service never
opens a tuner or processes audio/video/subtitle data.
"""
import json
import os
import re
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

UPSTREAM = os.environ.get('MIRAKURUN_URL', 'http://127.0.0.1:40772').rstrip('/') + '/api/iptv/playlist'
PUBLIC_URL = urlsplit(os.environ.get('MIRAKURUN_PUBLIC_URL', 'http://mirakurun.local:40772'))
if PUBLIC_URL.scheme != 'http' or not PUBLIC_URL.netloc or PUBLIC_URL.username or PUBLIC_URL.password or PUBLIC_URL.path not in ('', '/') or PUBLIC_URL.query or PUBLIC_URL.fragment:
    raise ValueError('MIRAKURUN_PUBLIC_URL must be an HTTP origin without credentials')
PUBLIC_HOST = PUBLIC_URL.netloc
LISTEN = (os.environ.get('ARIB_PLAYLIST_BIND', '127.0.0.1'), int(os.environ.get('ARIB_PLAYLIST_PORT', '40776')))
LOCK = threading.Lock()
CACHE = {'body': b'', 'updated': 0.0, 'channels': 0}


def transform_playlist(text):
    result = []
    channels = 0
    for line in text.splitlines():
        if line.strip() and not line.startswith('#'):
            url = urlsplit(line.strip())
            match = re.fullmatch(r'/api/services/(\d+)/stream', url.path)
            if url.scheme != 'http' or url.netloc != PUBLIC_HOST or not match:
                raise ValueError('Unexpected media URL in Mirakurun playlist')
            service_id = int(match.group(1)) % 100000
            if service_id <= 0:
                raise ValueError('Invalid service ID in playlist')
            result.extend([
                '#KODIPROP:inputstream=inputstream.arib',
                '#KODIPROP:inputstream.arib.open_mode=curl',
                '#KODIPROP:inputstream.arib.is_realtime_stream=true',
                '#KODIPROP:inputstream.arib.program_number=' + str(service_id),
            ])
            channels += 1
        result.append(line)
    if channels == 0 or text.count('#EXTINF:') != channels:
        raise ValueError('Empty or inconsistent channel playlist')
    return ('\n'.join(result) + '\n').encode('utf-8'), channels


def get_playlist():
    with LOCK:
        if time.monotonic() - CACHE['updated'] < 30 and CACHE['body']:
            return CACHE['body'], CACHE['channels'], False
        try:
            req = urllib.request.Request(UPSTREAM, headers={'Host': PUBLIC_HOST})
            with urllib.request.urlopen(req, timeout=10) as response:
                data = response.read(2_000_001)
            if len(data) > 2_000_000:
                raise ValueError('Oversized upstream playlist')
            body, count = transform_playlist(data.decode('utf-8-sig'))
        except Exception:
            if CACHE['body']:
                return CACHE['body'], CACHE['channels'], True
            raise
        CACHE.update(body=body, channels=count, updated=time.monotonic())
        return body, count, False


class Handler(BaseHTTPRequestHandler):
    server_version = 'KodiARIBPlaylist/1.0'

    def do_HEAD(self):
        self.handle_request(head=True)

    def do_GET(self):
        self.handle_request(head=False)

    def handle_request(self, head):
        path = urlsplit(self.path).path
        if path not in ('/playlist.m3u', '/health'):
            self.send_error(404)
            return
        try:
            body, channels, stale = get_playlist()
            content_type = 'application/vnd.apple.mpegurl; charset=utf-8'
            if path == '/health':
                body = json.dumps({'status': 'cached' if stale else 'ok',
                                   'channels': channels, 'addon': 'inputstream.arib',
                                   'media_proxy': False}).encode()
                content_type = 'application/json'
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            if not head:
                self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as error:
            self.log_error('Upstream playlist unavailable: %s', type(error).__name__)
            self.send_error(503, 'Upstream playlist unavailable')


if __name__ == '__main__':
    server = ThreadingHTTPServer(LISTEN, Handler)
    server.daemon_threads = True
    server.serve_forever()
