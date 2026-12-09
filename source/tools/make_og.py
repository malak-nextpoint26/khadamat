# Generates the link-preview images (1200x630) and the home-screen icon (180x180) from the HTML templates below,
# in the page's identity (same wordmark as the page header). Output in src/:
#   og-v3.jpg (main), og-gas-v3.jpg, og-kahraba-v3.jpg, og-qadaya-v3.jpg, og-news-v3.jpg, icon.png
# Edit the design here, then run:  python tools/make_og.py      (bump OG_VER in site_config.py when the images change)
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from site_config import SITE_URL,TAGLINE,STRIP,SECTIONS,og_name,OG_MAX
from playwright.sync_api import sync_playwright
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src')
FONT='"Noto Kufi Arabic","Segoe UI","Geeza Pro",Tahoma,sans-serif'
URL=SITE_URL.replace('https://','').rstrip('/')
BASE=f'''*{{box-sizing:border-box;margin:0}}
body{{width:1200px;height:630px;overflow:hidden;font-family:{FONT};color:#fff;position:relative;
 background:radial-gradient(circle at 10% 12%,var(--glow),transparent 40%),radial-gradient(circle at 96% 105%,rgb(22 105 122 / .9),transparent 55%),linear-gradient(135deg,#082f39,#0f4c5c 55%,#145f6e)}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgb(255 255 255 / .04) 1px,transparent 1px),linear-gradient(90deg,rgb(255 255 255 / .04) 1px,transparent 1px);background-size:48px 48px}}
.wm{{font-weight:900;line-height:1.15;white-space:nowrap}} .wm b{{color:#8ee6cf;font-weight:900}}
.wm::after{{content:"";display:block;height:var(--bar);width:calc(var(--bar)*12);border-radius:99px;margin-top:calc(var(--bar)*1.4);background:linear-gradient(90deg,#f59e0b,#8ee6cf)}}
.strip{{position:absolute;left:0;right:0;bottom:0;height:86px;display:flex;align-items:center;justify-content:space-between;gap:40px;padding:0 60px;background:rgb(3 25 31 / .62);border-top:2px solid rgb(255 255 255 / .12)}}
.strip .t{{font-size:27px;white-space:nowrap;font-weight:700;color:#fff}}
.strip .u{{direction:ltr;white-space:nowrap;font-family:"Segoe UI",Tahoma,sans-serif;font-size:22px;color:rgb(255 255 255 / .82)}}
.bar{{position:absolute;left:0;right:0;bottom:86px;height:6px;background:linear-gradient(90deg,#15803d,#2a9d8f,#f59e0b)}}'''
def page(css,body): return f'<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>{BASE}{css}</style></head><body><div class="grid"></div>{body}<div class="bar"></div><div class="strip"><span class="t">{STRIP}</span><span class="u">{URL}</span></div></body></html>'
MAIN=page(''':root{--glow:rgb(42 157 143 / .55);--bar:10px}
.box{position:absolute;inset:0 0 92px;padding:0 72px;display:flex;flex-direction:column;justify-content:center}
.wm{font-size:112px}
.tag{font-size:46px;font-weight:700;color:#d9f2ee;margin-top:22px}
.chips{display:flex;gap:16px;margin-top:34px}
.chip{display:flex;align-items:center;gap:12px;font-size:34px;font-weight:800;padding:10px 28px;border-radius:999px;background:rgb(0 0 0 / .24);border:2px solid rgb(255 255 255 / .24)}
.chip i{width:14px;height:14px;border-radius:50%;background:var(--c);flex:none}''',
f'''<div class="box"><div class="wm"><b>ملاك</b> نكست بوينت</div><div class="tag">{TAGLINE}</div>
<div class="chips"><span class="chip"><i style="--c:#8ee6cf"></i>الكهرباء</span><span class="chip"><i style="--c:#fb923c"></i>الغاز الطبيعي</span><span class="chip"><i style="--c:#fbbf24"></i>متابعة القضايا</span></div></div>''')
ACC={'gas':('#fb923c','rgb(234 88 12 / .26)'),'kahraba':('#8ee6cf','rgb(42 157 143 / .55)'),'qadaya':('#fbbf24','rgb(217 119 6 / .24)'),'news':('#93c5fd','rgb(59 130 246 / .22)')}
H1={'news':'82px'}
def section(k):
  _,_,big,sub,_=SECTIONS[k]; c,glow=ACC[k]
  return page(f''':root{{--glow:{glow};--bar:6px}}
.box{{position:absolute;inset:0 0 92px;padding:0 72px;display:flex;flex-direction:column;justify-content:center}}
.wm{{font-size:50px}}
.kick{{display:flex;align-items:center;gap:18px;margin-top:46px}}
.kick i{{width:22px;height:22px;border-radius:50%;background:{c};box-shadow:0 0 0 8px rgb(255 255 255 / .08)}}
h1{{font-size:{H1.get(k,"104px")};font-weight:900;line-height:1.15;white-space:nowrap}}
.sub{{font-size:48px;font-weight:700;color:{c};margin-top:18px}}''',
  f'<div class="box"><div class="wm"><b>ملاك</b> نكست بوينت</div><div class="kick"><i></i><h1>{big}</h1></div><div class="sub">{sub}</div></div>')
ICON='''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>*{margin:0}body{width:180px;height:180px;overflow:hidden;display:grid;place-items:center;
font-family:"Noto Kufi Arabic","Segoe UI",Tahoma,sans-serif;background:radial-gradient(circle at 25% 20%,#2a9d8f,transparent 60%),linear-gradient(145deg,#145f6e,#0b3c48)}
.m{color:#fff;font-size:74px;font-weight:900;line-height:1;text-align:center}.m b{color:#8ee6cf}
.m::after{content:"";display:block;width:64px;height:8px;border-radius:4px;margin:14px auto 0;background:linear-gradient(90deg,#f59e0b,#8ee6cf)}</style></head>
<body><div class="m"><b>م</b> ن</div></body></html>'''
JOBS=[(MAIN,1200,630,og_name())]+[(section(k),1200,630,og_name(k)) for k in SECTIONS]+[(ICON,180,180,'icon.png')]
with sync_playwright() as p:
  b=p.chromium.launch()
  for html,w,h,name in JOBS:
    pg=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1); pg.set_content(html); pg.wait_for_timeout(150)
    assert pg.evaluate('document.documentElement.scrollWidth')<=w,name+' overflows'
    pg.screenshot(path=os.path.join(SRC,name.replace('.jpg','.png'))); pg.close()
  b.close()
# previews as baseline JPEG q85, 1200x630, well under 200KB: WhatsApp tends to skip large images
from PIL import Image
for _,_,_,name in JOBS[:-1]:
  png=os.path.join(SRC,name.replace('.jpg','.png')); f=os.path.join(SRC,name)
  Image.open(png).convert('RGB').save(f,'JPEG',quality=85,optimize=True,progressive=False); os.remove(png)
  assert os.path.getsize(f)<OG_MAX,(name,os.path.getsize(f))
print('previews + icon ->',os.path.abspath(SRC),[(j[3],os.path.getsize(os.path.join(SRC,j[3]))) for j in JOBS])