# Generates the link-preview image (src/og.png, 1200x630) and the home-screen icon (src/icon.png, 180x180)
# from the HTML templates below, in the page's colours. Edit the text/design here, then run:  python tools/make_og.py
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from site_config import SITE_URL,BRAND
from playwright.sync_api import sync_playwright
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src')
FONT='"Noto Kufi Arabic","Segoe UI","Geeza Pro",Tahoma,sans-serif'
BOLT='<svg viewBox="0 0 24 24" width="{s}" height="{s}"><path d="M13.2 2 4.5 13.4h6.1L9.4 22l9.1-12.2h-6.3L13.2 2z" fill="{c}"/></svg>'
CHECK='<svg viewBox="0 0 24 24" width="30" height="30"><circle cx="12" cy="12" r="11" fill="rgb(255 255 255 / .16)"/><path d="m7 12.5 3.2 3.2L17.5 8.5" stroke="rgb(190 242 225)" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
OG=f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0}}
body{{width:1200px;height:630px;overflow:hidden;font-family:{FONT};color:#fff;
 background:radial-gradient(circle at 12% 18%,rgb(42 157 143 / .55),transparent 42%),radial-gradient(circle at 95% 110%,rgb(22 105 122 / .9),transparent 55%),linear-gradient(135deg,#082f39,#0f4c5c 55%,#145f6e)}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgb(255 255 255 / .045) 1px,transparent 1px),linear-gradient(90deg,rgb(255 255 255 / .045) 1px,transparent 1px);background-size:48px 48px}}
.wrap{{position:absolute;inset:0;padding:96px 84px 60px;display:flex;flex-direction:column}}
.top{{display:flex;align-items:center;gap:26px}}
.logo{{width:118px;height:118px;border-radius:30px;display:grid;place-items:center;background:#1f8478;box-shadow:0 18px 40px rgb(0 0 0 / .28),inset 0 0 0 2px rgb(255 255 255 / .18)}}
h1{{font-size:70px;font-weight:800;line-height:1.2;letter-spacing:0;white-space:nowrap}}
h2{{font-size:42px;font-weight:600;color:#cdeef0;margin-top:30px;line-height:1.4}}
.tags{{display:flex;gap:16px;margin-top:40px;flex-wrap:wrap}}
.tag{{display:flex;align-items:center;gap:12px;font-size:31px;font-weight:700;padding:12px 24px 12px 28px;border-radius:999px;background:rgb(0 0 0 / .22);border:2px solid rgb(255 255 255 / .22)}}
.url{{margin-top:auto;direction:ltr;text-align:left;font-family:"Segoe UI",Tahoma,sans-serif;font-size:27px;color:rgb(255 255 255 / .78);letter-spacing:.3px}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:10px;background:linear-gradient(90deg,#15803d,#2a9d8f,#5fb3c4)}}
</style></head><body><div class="grid"></div><div class="wrap">
<div class="top"><div class="logo">{BOLT.format(s=72,c='#fff')}</div><h1>{BRAND}</h1></div>
<h2>دليل طلبات الكهرباء والعدادات الكودية</h2>
<div class="tags"><div class="tag">{CHECK}رسائل جاهزة</div><div class="tag">{CHECK}أخبار بروابطها</div><div class="tag">{CHECK}لا تجمع بيانات</div></div>
<div class="url">{SITE_URL.replace('https://','').rstrip('/')}</div></div><div class="bar"></div></body></html>'''
ICON=f'''<!DOCTYPE html><html><head><style>*{{margin:0}}body{{width:180px;height:180px;overflow:hidden;display:grid;place-items:center;
background:radial-gradient(circle at 25% 20%,#2a9d8f,transparent 60%),linear-gradient(145deg,#145f6e,#0b3c48)}}</style></head>
<body>{BOLT.format(s=112,c='#fff')}</body></html>'''
with sync_playwright() as p:
  b=p.chromium.launch()
  for html,w,h,name in [(OG,1200,630,'og.png'),(ICON,180,180,'icon.png')]:
    pg=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1); pg.set_content(html); pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(SRC,name)); pg.close()
  b.close()
# keep og.png small (WhatsApp may skip previews of large images): 256-colour palette PNG
try:
  from PIL import Image
  f=os.path.join(SRC,'og.png'); im=Image.open(f).convert('RGB')
  im.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.FLOYDSTEINBERG).save(f,optimize=True)
except ImportError:
  print('Pillow not installed: og.png left as full-colour PNG')
print('og.png + icon.png ->',os.path.abspath(SRC))
