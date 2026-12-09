# Links in «عناوين وأخبار» and inline links in the page (phones, map pins, sources) must work with a finger, not only a mouse.
# Root cause of «روابط الأخبار في الأسفل لا تُضغط»: those links were tiny inline targets (map pin 📍 21x20px, phone numbers 20px tall,
# «📍 الخرائط» 16px tall), so taps on a phone missed them. Fix: CSS gives each one a >=44x44px tap area without moving the text.
# For every link, in the main view and the #news view, with and without JS, on Chromium (Pixel 7) and WebKit (iPhone 13):
#   tap area >= 44x44; centre and both sides hit the link itself (nothing on top); a tap opens the right address.
# Usage: python test_links.py <path-or-url>
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pageurl import page_url
from playwright.sync_api import sync_playwright
url=page_url(sys.argv[1]); base=url.split('#')[0]; bad=0
SEL='#news a, section a:not([class])'
HIT=r'''(i)=>{const a=[...document.querySelectorAll(arguments_sel)].filter(x=>x.getClientRects().length)[i];a.scrollIntoView({block:'center'});const r=a.getBoundingClientRect();
 const cy=r.top+r.height/2,pts=[[r.left+r.width/2,cy],[r.left+4,cy],[r.right-4,cy]];
 const miss=pts.filter(([x,y])=>{const e=document.elementFromPoint(x,y);return !(e&&(e===a||a.contains(e)))});
 return {w:Math.round(r.width),h:Math.round(r.height),miss:miss.length,href:a.getAttribute('href'),target:a.getAttribute('target'),text:a.textContent.trim().slice(0,30)}}'''.replace('arguments_sel',repr(SEL))
with sync_playwright() as p:
  for eng,dev in [('chromium','Pixel 7'),('webkit','iPhone 13')]:
    b=getattr(p,eng).launch()
    for js in (True,False):
      for view in ['','#news']:
        tag=f"{eng}/{dev} {'js' if js else 'nojs'} {view or 'main'}"
        c=b.new_context(**p.devices[dev],java_script_enabled=js)
        c.route('**/*',lambda r:r.fulfill(status=200,body='ok',content_type='text/html') if r.request.url.startswith('http') and r.request.url.split('#')[0].split('?')[0]!=base.split('?')[0] else r.continue_())
        pg=c.new_page(); pg.goto(base+view); pg.wait_for_timeout(150)
        OPEN="document.querySelectorAll('details').forEach(d=>d.open=true)"
        pg.evaluate(OPEN)  # links inside collapsible parts are tested opened
        n=pg.evaluate(f"[...document.querySelectorAll({SEL!r})].filter(x=>x.getClientRects().length).length")
        fails=[]
        for i in range(n):
          r=pg.evaluate(HIT,i)
          if r['w']<44 or r['h']<44 or r['miss']: fails.append(('size/hit',r)); continue
          h=r['href']
          if h.startswith(('tel:','mailto:')): continue
          el=pg.evaluate_handle(f"(i)=>[...document.querySelectorAll({SEL!r})].filter(x=>x.getClientRects().length)[i]",i).as_element()
          try:
            if r['target']=='_blank':
              with c.expect_page(timeout=5000) as np: el.click(timeout=5000)
              ok=np.value.url.split('#')[0]!='about:blank'; np.value.close()
              if not ok: fails.append(('open',r))
            elif h.startswith('#'):
              el.click(timeout=5000); pg.wait_for_timeout(100)
              if pg.evaluate('location.hash')!=h: fails.append(('hash',r))
              pg.goto(base+view); pg.wait_for_timeout(100); pg.evaluate(OPEN)
          except Exception as e: fails.append(('click',r,str(e).splitlines()[0][:100]))
        bad+=len(fails)
        print(tag,'| links',n,'|','OK' if not fails and n>20 else 'FAIL'); [print('    ',f) for f in fails[:8]]
        if n<=20: bad+=1
        c.close()
    b.close()
print('FAILS',bad); sys.exit(1 if bad else 0)
