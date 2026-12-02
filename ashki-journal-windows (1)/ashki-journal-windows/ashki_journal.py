"""Ashki Journal - Windows launcher. Uses only the Python standard library.

It starts a tiny web server that only your own computer can reach, then opens the
app in its own window using Chrome or Edge. When you close the window, it stops.
Your journal is stored in a private browser profile in %LOCALAPPDATA%\\AshkiJournal.
"""
import os
import sys
import time
import shutil
import threading
import subprocess
import urllib.request
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

APP_TITLE = 'Ashki Journal'
PORTS = [8473, 8474, 8475]          # data is stored per port, so the first one is normally used
USE_PRIVATE_PROFILE = True           # keeps your journal separate from your everyday browsing
PREFER = ('chrome', 'edge')          # which browser to use first
HB_TIMEOUT = float(os.environ.get('ASHKI_HB_TIMEOUT', '120'))
NO_BROWSER = os.environ.get('ASHKI_NO_BROWSER') == '1'   # used for testing only

BASE = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.join(BASE, 'app')
PROFILE_DIR = os.path.join(os.environ.get('LOCALAPPDATA') or os.path.expanduser('~'), 'AshkiJournal', 'profile')

MIME = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
        '.webmanifest': 'application/manifest+json', '.json': 'application/json',
        '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
        '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.css': 'text/css; charset=utf-8',
        '.txt': 'text/plain; charset=utf-8'}
HEARTBEAT = '<script>setInterval(function(){fetch("/__ping",{cache:"no-store"}).catch(function(){})},4000);</script>'
state = {'last': 0.0, 'seen': False}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=APP_DIR, **k)

    def log_message(self, *a):
        pass

    def guess_type(self, path):
        # Windows can map .js to the wrong type, which breaks the offline service worker.
        return MIME.get(os.path.splitext(path)[1].lower(), 'application/octet-stream')

    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def _send(self, body, ctype):
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def do_GET(self):
        path = self.path.split('?', 1)[0].split('#', 1)[0]
        if path == '/__ping':
            state['last'] = time.time()
            state['seen'] = True
            return self._send(b'ok', 'text/plain')
        if path == '/__ashki':
            return self._send(b'ashki-journal', 'text/plain')
        if path in ('/', '/index.html'):
            with open(os.path.join(APP_DIR, 'index.html'), 'rb') as f:
                html = f.read().decode('utf-8')
            i = html.rfind('</body>')
            html = html + HEARTBEAT if i < 0 else html[:i] + HEARTBEAT + html[i:]
            return self._send(html.encode('utf-8'), 'text/html; charset=utf-8')
        return super().do_GET()


def msg(text):
    try:
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, text, APP_TITLE, 0x40)
    except Exception:
        print(text)


def is_ours(port):
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open('http://127.0.0.1:%d/__ashki' % port, timeout=1.5) as r:
            return r.read() == b'ashki-journal'
    except Exception:
        return False


def start_server():
    for port in PORTS:
        if is_ours(port):
            return None, port            # already running: just open another window
        try:
            return ThreadingHTTPServer(('127.0.0.1', port), Handler), port
        except OSError:
            continue
    return None, None


def find_browser():
    roots = [os.environ.get(k) for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA')]
    rel = {'chrome': ('Google', 'Chrome', 'Application', 'chrome.exe'),
           'edge': ('Microsoft', 'Edge', 'Application', 'msedge.exe')}
    exe_name = {'chrome': 'chrome', 'edge': 'msedge'}
    for name in PREFER:
        for r in roots:
            if r:
                p = os.path.join(r, *rel[name])
                if os.path.isfile(p):
                    return p
        w = shutil.which(exe_name[name])
        if w:
            return w
    return None


def open_window(url):
    if NO_BROWSER:
        return None
    exe = find_browser()
    if not exe:
        webbrowser.open(url)             # falls back to your default browser
        return None
    args = [exe, '--app=' + url, '--no-first-run', '--no-default-browser-check']
    if USE_PRIVATE_PROFILE:
        os.makedirs(PROFILE_DIR, exist_ok=True)
        args.append('--user-data-dir=' + PROFILE_DIR)
    return subprocess.Popen(args)


def main():
    srv, port = start_server()
    if port is None:
        msg('Could not start %s because ports %s are all in use. Close other programs and try again.'
            % (APP_TITLE, ', '.join(str(p) for p in PORTS)))
        return
    url = 'http://127.0.0.1:%d/' % port
    if srv is None:
        open_window(url)
        return
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    if NO_BROWSER:
        print('READY', port, flush=True)
    t0 = time.time()
    proc = open_window(url)
    while True:
        time.sleep(1)
        now = time.time()
        if proc is not None and proc.poll() is not None:
            if now - t0 > 8:
                break                    # you closed the window
            proc = None                  # the browser handed off to an already-running copy
        if proc is None:
            if state['seen'] and now - state['last'] > HB_TIMEOUT:
                break
            if not state['seen'] and now - t0 > HB_TIMEOUT:
                break
    srv.shutdown()


if __name__ == '__main__':
    try:
        main()
    except Exception as e:  # show the problem instead of silently closing
        msg('%s hit a problem:\n\n%s' % (APP_TITLE, e))
