# Turns a test argument into a URL: http(s)/file URLs pass through, local paths become file:// URIs (works on Windows and POSIX).
import pathlib,re
def page_url(a):
  if re.match(r'^(https?|file)://',a): return a
  return pathlib.Path(a).resolve().as_uri()
