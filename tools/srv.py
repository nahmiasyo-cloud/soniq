import http.server,threading,functools,socketserver
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/kliv'); http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
try:
    s=http.server.ThreadingHTTPServer(('127.0.0.1',8811),H); threading.Thread(target=s.serve_forever,daemon=True).start()
except OSError: pass
