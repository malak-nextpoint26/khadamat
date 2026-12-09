# Verifies every send button on emulated iPhone and Android: real <a href>, official wa.me / mailto formats, text matches the page's generated text, tap opens the target.
# Engines: Chromium (iPhone 13 + Pixel 7 profiles) and WebKit (iPhone 13 profile — the engine Safari uses on iOS).
# Usage: python test_send.py <path-or-url>
import sys,os,urllib.parse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pageurl import page_url
from playwright.sync_api import sync_playwright
url=page_url(sys.argv[1]); bad=0
EXT=('https://wa.me','http://www.moere')
with sync_playwright() as p:
  for eng,dev in [('chromium','iPhone 13'),('chromium','Pixel 7'),('webkit','iPhone 13')]:
    try: b=getattr(p,eng).launch()
    except Exception as e:
      print(eng,dev,'| launch failed |',str(e)[:120],'| FAIL'); bad+=1; continue
    tag_=f'{eng}/{dev}'
    c=b.new_context(**p.devices[dev]); pg=c.new_page(); errs=[]; ext=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    c.route('**/*',lambda r:(ext.append(r.request.url),r.fulfill(status=200,body='ok')) if r.request.url.startswith(EXT) else (ext.append(r.request.url),r.continue_()))
    base=url.split('#')[0]
    pg.goto(url)
    for k,v in {'name':'عصام تجربة','phone':'01000000000','meter':'12345678','d1':'3000'}.items(): pg.fill('#'+k,v)
    n=pg.evaluate('TO.length')
    for i in range(n):
      o=pg.evaluate(f'({{k:TO[{i}].k,n:TO[{i}].n,t:TO[{i}].t,x:TO[{i}].x()}})')
      h=pg.get_attribute(f'#sa{i}','href'); tag=pg.evaluate(f"document.getElementById('sa{i}').tagName")
      if o['k']=='wa':
        u=urllib.parse.urlparse(h); q=urllib.parse.parse_qs(u.query)
        ok=u.scheme=='https' and u.netloc=='wa.me' and u.path=='/'+o['n'] and q.get('text',[''])[0]==o['x'] and 'عصام تجربة' in o['x']
        ok=ok and pg.get_attribute(f'#sa{i}','target')=='_blank' and 'noopener' in (pg.get_attribute(f'#sa{i}','rel') or '')
        with c.expect_page() as np: pg.click(f'#sa{i}')
        newp=np.value; newp.wait_for_load_state(); ok=ok and newp.url.startswith('https://wa.me/'+o['n']); newp.close()
      elif o['k']=='mail':
        u=urllib.parse.urlparse(h); q=urllib.parse.parse_qs(u.query)
        ok=h.startswith('mailto:'+o['n']+'?') and q.get('body',[''])[0]==o['x'] and not pg.get_attribute(f'#sa{i}','target')
      else:
        pg.click(f'[data-c="{i}"]'); copied=pg.locator(f'[data-c="{i}"]').inner_text()
        with c.expect_page() as np: pg.click(f'#sa{i}')
        newp=np.value; ok=h==o['n'] and newp.url.startswith(o['n'].split('/index')[0]) and 'نُسخ' in copied; newp.close()
      done=pg.evaluate(f"document.getElementById('sl{i}').classList.contains('done')") if o['k']!='mail' else True
      ok=ok and tag=='A' and done; bad+=not ok
      print(tag_,'|',o['t'][:40],'|',o['k'],'|',len(h),'|','OK' if ok else 'FAIL')
    # edited-text send
    pg.evaluate("document.querySelector('#send').closest('details').open=true"); pg.select_option('#to','0')
    pg.fill('#preview','نص معدّل للتجربة'); h=pg.get_attribute('#send','href')
    ok=urllib.parse.parse_qs(urllib.parse.urlparse(h).query)['text'][0]=='نص معدّل للتجربة'; bad+=not ok
    print(tag_,'| إرسال النص المعدّل |',('OK' if ok else 'FAIL'))
    # nothing but the page itself (and the targets the test clicked) may be requested
    other=[e for e in ext if not e.startswith(EXT) and e.split('#')[0]!=base]
    ok=not errs and not other; bad+=not ok
    print(tag_,'| page errors',errs,'| other requests',other,'|','OK' if ok else 'FAIL')
    c.close(); b.close()
print('FAILS',bad); sys.exit(1 if bad else 0)
