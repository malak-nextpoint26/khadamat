# For tests: if the URL is a local file, serve its folder over http://127.0.0.1 so http-only behaviour can be checked too.
import os,threading,functools,http.server,urllib.parse
def http_version(url):
  """Returns (http_url, server_or_None)."""
  if not url.startswith('file:'): return url,None
  p=urllib.parse.unquote(urllib.parse.urlparse(url).path)
  if os.name=='nt': p=p.lstrip('/')
  d,fn=os.path.split(os.path.abspath(p))
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
  srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=d))
  threading.Thread(target=srv.serve_forever,daemon=True).start()
  return f'http://127.0.0.1:{srv.server_address[1]}/{fn}',srv
