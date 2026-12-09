# Every link in the page must work with a finger, in the main page and inside every section (news, gas, cases, updates, share).
# History: «روابط الأخبار في الأسفل لا تُضغط» came from tiny inline targets (map pin 📍 21x20px, phone numbers 20px tall);
# CSS now gives each a >=44x44px tap area without moving the text, and nothing on the page is fixed/sticky over links.
# For every visible link, with and without JS, on Chromium (Pixel 7) and WebKit (iPhone 13):
#   tap area >= 44x44; the centre and both sides hit the link itself (elementFromPoint: nothing on top); a tap opens it.
# Usage: python test_links.py <path-or-url>
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pageurl import page_url
from playwright.sync_api import sync_playwright
url=page_url(sys.argv[1]); base=url.split('#')[0]; bad=0
SCOPES={'main':"body>*:not(.view):not(#poster) a[href]",'news':'#news a[href]','gas':'#gas a[href]','cases':'#cases a[href]','updates':'#updates a[href]','share':'#share a[href]'}
MIN={'news':20,'main':20,'gas':4,'cases':3,'updates':1,'share':3}
LIST="(sel)=>[...document.querySelectorAll(sel)].filter(x=>x.getClientRects().length&&getComputedStyle(x).visibility!=='hidden')"
HIT='''([sel,i])=>{const a=('''+LIST+''')(sel)[i];a.scrollIntoView({block:'center',inline:'center'});const r=a.getBoundingClientRect();
 const cy=r.top+r.height/2,pts=[[r.left+r.width/2,cy],[r.left+4,cy],[r.right-4,cy]];
 const miss=pts.filter(([x,y])=>{const e=document.elementFromPoint(x,y);return !(e&&(e===a||a.contains(e)))});
 return {w:Math.round(r.width),h:Math.round(r.height),miss:miss.length,href:a.getAttribute('href'),target:a.getAttribute('target'),dl:a.hasAttribute('download'),text:a.textContent.trim().slice(0,30)}}'''
OPEN="()=>{document.querySelectorAll('details').forEach(d=>d.open=true)}"
with sync_playwright() as p:
  for eng,dev in [('chromium','Pixel 7'),('webkit','iPhone 13')]:
    b=getattr(p,eng).launch()
    for js in (True,False):
      for scope,sel in SCOPES.items():
        tag=f"{eng}/{dev} {'js' if js else 'nojs'} {scope}"
        view='' if scope=='main' else '#'+scope
        c=b.new_context(**p.devices[dev],java_script_enabled=js)
        c.route('**/*',lambda r:r.fulfill(status=200,body='ok',content_type='text/html') if r.request.url.startswith('http') and r.request.url.split('#')[0].split('?')[0]!=base.split('?')[0] else r.continue_())
        # links, not the system share sheet; and a name so the send buttons open instead of asking for it
        c.add_init_script("Object.defineProperty(Navigator.prototype,'share',{configurable:true,value:undefined})")
        if js: OPEN="()=>{document.querySelectorAll('details').forEach(d=>d.open=true);const n=document.getElementById('name');if(n&&!n.value){n.value='اختبار';n.dispatchEvent(new Event('input'))}}"
        pg=c.new_page(); pg.goto(base+view); pg.wait_for_timeout(150); pg.evaluate(OPEN)
        n=pg.evaluate(f"({LIST})({sel!r}).length")
        fails=[]
        for i in range(n):
          r=pg.evaluate(HIT,[sel,i])
          if r['w']<44 or r['h']<44 or r['miss']: fails.append(('size/hit',r)); continue
          h=r['href']
          if h.startswith(('tel:','mailto:')) or r['dl']: continue
          el=pg.evaluate_handle(f"(i)=>({LIST})({sel!r})[i]",i).as_element()
          try:
            if r['target']=='_blank':
              with c.expect_page(timeout=5000) as np: el.click(timeout=5000)
              ok=np.value.url.split('#')[0]!='about:blank'; np.value.close()
              if not ok: fails.append(('open',r))
            elif h.startswith('#'):
              el.click(timeout=5000); pg.wait_for_timeout(120)
              if pg.evaluate('location.hash')!=h: fails.append(('hash',r))
              pg.goto(base+view); pg.wait_for_timeout(120); pg.evaluate(OPEN)
          except Exception as e: fails.append(('click',r,str(e).splitlines()[0][:100]))
        if n<MIN[scope]: fails.append(('too few links',n))
        bad+=len(fails)
        print(tag,'| links',n,'|','OK' if not fails else 'FAIL'); [print('    ',f) for f in fails[:8]]
        c.close()
    b.close()
print('FAILS',bad); sys.exit(1 if bad else 0)
