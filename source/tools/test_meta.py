# Link identity: <title>, og/twitter tags, og.png (1200x630 PNG, reachable with 200 when given a URL), inline icons (no request).
# Usage: python test_meta.py <dist-folder-or-site-url>
import sys,os,re,io,html,urllib.request
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from site_config import SITE_URL
from PIL import Image
arg=sys.argv[1]; bad=0
def check(name,ok,extra=''):
  global bad; bad+=not ok; print(name,'|','OK' if ok else 'FAIL',extra)
def get(u):
  r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (link preview check)','Cache-Control':'no-cache'}),timeout=30)
  return r.status,r.headers.get('Content-Type',''),r.read()
if arg.startswith('http'):
  st,ct,body=get(arg); page=body.decode('utf-8'); check('page 200',st==200,st)
  st,ct,png=get(arg.rstrip('/')+'/og.png'); check('og.png 200 image/png',st==200 and ct.startswith('image/png'),(st,ct,len(png)))
else:
  page=open(os.path.join(arg,'index.html'),encoding='utf-8').read(); png=open(os.path.join(arg,'og.png'),'rb').read()
def meta(attr,key):
  m=re.search(rf'<meta {attr}="{re.escape(key)}" content="([^"]*)">',page); return html.unescape(m.group(1)) if m else None
T='بوابة ملاك نيكست بوينت — دليل طلبات الكهرباء'
D='خطوات واضحة ورسائل جاهزة لكل وحدة، وآخر الأخبار بروابطها. مبادرة مستقلة من الملاك، ولا تجمع أي بيانات.'
check('<title>',re.search(r'<title>(.*?)</title>',page).group(1)==T)
for k,v in [('og:title',T),('og:description',D),('og:url',SITE_URL),('og:type','website'),('og:locale','ar_AR'),('og:image',SITE_URL+'og.png'),('og:image:width','1200'),('og:image:height','630')]:
  check(k,meta('property',k)==v,meta('property',k))
check('twitter:card',meta('name','twitter:card')=='summary_large_image')
check('apple-mobile-web-app-title',meta('name','apple-mobile-web-app-title')=='ملاك نيكست بوينت')
check('noindex kept',meta('name','robots')=='noindex')
for rel in ['icon','apple-touch-icon']:
  m=re.search(rf'<link rel="{rel}"[^>]*href="(data:image/png;base64,[A-Za-z0-9+/=]+)"',page); check(f'{rel} inline data: PNG',bool(m))
im=Image.open(io.BytesIO(png)); check('og.png 1200x630',im.size==(1200,630) and im.format=='PNG',(im.size,im.format,len(png)))
check('og.png under 300 KB (WhatsApp preview limit)',len(png)<300*1024,len(png))
print('FAILS',bad); sys.exit(1 if bad else 0)
