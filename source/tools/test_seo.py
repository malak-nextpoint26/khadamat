# Search + link previews, over HTTP (a dist folder is served on 127.0.0.1; a URL is checked as published):
#   main page: title/description/keywords/og/twitter as in CONTENT.md, canonical, lang/dir, no noindex, valid JSON-LD WebSite;
#   robots.txt and sitemap.xml return 200 and list the page + section links; for every page the og:image read from its own HTML is absolute https,
#   has secure_url/type/size/alt + twitter:image, and returns 200 as image/jpeg 1200x630 under 200KB (versioned -v3 name);
#   section links (gas/, kahraba/, qadaya/, news/): 200, own og tags + image, canonical to the main page, no script,
#   and they land on the right section in Chromium and WebKit.
# Usage: python test_seo.py <dist-folder-or-site-url>
import sys,os,io,re,json,html,datetime,urllib.request,xml.etree.ElementTree as ET
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from site_config import SITE_URL,BRAND,SECTIONS,og_name,section_url,section_title,OG_VER,OG_MAX
from localserve import http_version
from pageurl import page_url
from PIL import Image
from playwright.sync_api import sync_playwright
arg=sys.argv[1]; bad=0
if arg.startswith('http'): base,srv=arg if arg.endswith('/') else arg+'/',None
else:
  u,srv=http_version(page_url(os.path.join(arg,'index.html'))); base=u.rsplit('/',1)[0]+'/'
def check(name,ok,extra=''):
  global bad; bad+=not ok; print(name,'|','OK' if ok else 'FAIL',extra)
def get(u):
  try:
    r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (preview check)','Cache-Control':'no-cache'}),timeout=30)
    return r.status,r.headers.get('Content-Type',''),r.read()
  except urllib.error.HTTPError as e: return e.code,'',b''
local=lambda u:u.replace(SITE_URL,base)   # published address -> the server under test
def meta(page,attr,key):
  m=re.search(rf'<meta {attr}="{re.escape(key)}" content="([^"]*)">',page); return html.unescape(m.group(1)) if m else None
def img_ok(name,u):
  st,ct,b=get(local(u)); ok=st==200 and ct.startswith('image/jpeg')
  if ok: im=Image.open(io.BytesIO(b)); ok=im.format=='JPEG' and im.size==(1200,630) and len(b)<OG_MAX
  check(f'{name}: {u.rsplit("/",1)[1]} 200, image/jpeg 1200x630, <200KB',ok,(st,ct,len(b)))
def preview_ok(name,pg_html):
  # what WhatsApp/Facebook/Telegram read: og:image from the page itself, absolute https, with type/size/alt/secure_url/twitter:image
  img=meta(pg_html,'property','og:image') or ''
  ok=(img.startswith('https://') and img.startswith(SITE_URL) and f'-{OG_VER}.' in img and meta(pg_html,'property','og:image:secure_url')==img
      and meta(pg_html,'property','og:image:type')=='image/jpeg' and meta(pg_html,'property','og:image:width')=='1200' and meta(pg_html,'property','og:image:height')=='630'
      and bool(meta(pg_html,'property','og:image:alt')) and meta(pg_html,'name','twitter:image')==img and bool(meta(pg_html,'name','twitter:image:alt')))
  check(f'{name}: og:image absolute https + secure_url, type, width/height, alt, twitter:image',ok,img)
  img_ok(name,img)
TITLE='ملاك نكست بوينت — الكهرباء والغاز الطبيعي | كمبوند نكست بوينت، الهضبة الوسطى، المقطم'
OGT='ملاك نكست بوينت — الكهرباء والغاز الطبيعي'
DESC='بوابة معلومات لملاك كمبوند نكست بوينت بالمقطم: مديونية عدادات الكهرباء الكودية برسائل جاهزة، والتسجيل في الغاز الطبيعي وآخر أخباره، بمصادرها. مبادرة مستقلة من الملاك، لا تجمع أي بيانات.'
KW='كمبوند نكست بوينت, الغاز الطبيعي نكست بوينت, معاينة الغاز, نيكست بوينت, نكست بوينت المقطم, Next Point Compound, Next Point Mokattam, الهضبة الوسطى, المقطم, نكست هوم للتطوير العقاري, عدادات الكهرباء الكودية, مديونية سابقة, العداد الكودي مسبق الدفع, جنوب القاهرة لتوزيع الكهرباء, توصيل الغاز الطبيعي, التسجيل في الغاز الطبيعي, ملاك نكست بوينت'
st,ct,body=get(base); page=body.decode('utf-8'); check('page 200',st==200,st)
check('<title>',re.search(r'<title>(.*?)</title>',page).group(1)==TITLE)
check('<html lang="ar" dir="rtl">','<html lang="ar" dir="rtl">' in page)
for attr,k,v in [('name','description',DESC),('name','keywords',KW),('property','og:title',OGT),('property','og:description',DESC),('property','og:url',SITE_URL),
                 ('property','og:type','website'),('property','og:locale','ar_AR'),('property','og:image',SITE_URL+og_name()),('property','og:image:width','1200'),
                 ('property','og:image:height','630'),('name','twitter:card','summary_large_image'),('name','apple-mobile-web-app-title',BRAND)]:
  check(k,meta(page,attr,k)==v,meta(page,attr,k))
check('canonical',f'<link rel="canonical" href="{SITE_URL}">' in page)
check('no noindex / robots meta','noindex' not in page.lower() and 'name="robots"' not in page)
m=re.search(r'<script type="application/ld\+json">(.*?)</script>',page,re.S)
try: ld=json.loads(m.group(1)); ok=ld.get('@context')=='https://schema.org' and ld.get('@type')=='WebSite' and ld.get('name')==BRAND and ld.get('description')==DESC and ld.get('url')==SITE_URL
except Exception as e: ok=False; ld=str(e)
check('JSON-LD WebSite valid',ok,ld if not ok else '')
for rel in ['icon','apple-touch-icon']:
  check(f'{rel} inline data: PNG',bool(re.search(rf'<link rel="{rel}"[^>]*href="data:image/png;base64,[A-Za-z0-9+/=]+"',page)))
preview_ok('main',page); check('main og:image is '+og_name(),meta(page,'property','og:image')==SITE_URL+og_name())
st,ct,rb=get(base+'robots.txt'); rt=rb.decode('utf-8','replace')
check('robots.txt 200, Allow /, Sitemap',st==200 and 'User-agent: *' in rt and re.search(r'^Allow: /$',rt,re.M) and f'Sitemap: {SITE_URL}sitemap.xml' in rt,(st,rt))
st,ct,sb=get(base+'sitemap.xml')
try:
  ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}; root=ET.fromstring(sb)
  locs=[(u.find('s:loc',ns).text,u.find('s:lastmod',ns).text) for u in root.findall('s:url',ns)]
  ok=[l for l,_ in locs]==[SITE_URL]+[section_url(k) for k in SECTIONS] and all(datetime.date.fromisoformat(d) for _,d in locs)
except Exception as e: ok=False; locs=str(e)
check(f'sitemap.xml 200, page + {len(SECTIONS)} section links with lastmod',st==200 and ok,locs)
for k,(anchor,suffix,big,sub,desc) in SECTIONS.items():
  st,ct,b=get(section_url(k).replace(SITE_URL,base)); sp=b.decode('utf-8','replace')
  ok=(st==200 and re.search(r'<title>(.*?)</title>',sp).group(1)==section_title(k) and meta(sp,'property','og:title')==section_title(k)
      and meta(sp,'property','og:description')==desc and desc.endswith(' مبادرة مستقلة من الملاك.') and meta(sp,'property','og:url')==section_url(k)
      and meta(sp,'property','og:image')==SITE_URL+og_name(k) and meta(sp,'name','twitter:card')=='summary_large_image'
      and f'<link rel="canonical" href="{SITE_URL}">' in sp and f'<meta http-equiv="refresh" content="0; url=../#{anchor}">' in sp
      and f'<a href="../#{anchor}">{section_title(k)}</a>' in sp and '<script' not in sp)
  check(f'{k}/: 200, own og tags, canonical, refresh to #{anchor}, fallback link, no script',ok,st)
  preview_ok(k,sp)
with sync_playwright() as p:
  for eng,dev in [('chromium','Pixel 7'),('webkit','iPhone 13')]:
    b=getattr(p,eng).launch(); c=b.new_context(**p.devices[dev]); pg=c.new_page()
    for k,(anchor,*_ ) in SECTIONS.items():
      pg.goto(section_url(k).replace(SITE_URL,base))
      try: pg.wait_for_url(re.compile(re.escape(base)+r'(index\.html)?#'+anchor+'$'),timeout=10000); pg.wait_for_timeout(250)
      except Exception: pass
      okv=pg.locator('#'+anchor).first.is_visible() and (pg.locator('.hero').is_visible() if anchor=='kahraba' else not pg.locator('.hero').is_visible())
      check(f'{eng}/{dev}: {k}/ lands on #{anchor}',pg.url.endswith('#'+anchor) and okv,pg.url)
    c.close(); b.close()
if srv: srv.shutdown()
print('FAILS',bad); sys.exit(1 if bad else 0)
