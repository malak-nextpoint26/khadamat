# Tests for the three extras from IDEAS.md:
#  1) charge log: two rows -> total + sentence appended to ded() in the complaint link; delete; optional local save + clear
#  2) follow-up reminder: .ics text is valid (BEGIN:VCALENDAR ... END:VCALENDAR), date = today + N days, download works
#  3) QR poster: hidden on file://, shown on http(s); decoding the generated QR gives location.href without the hash; print shows only the poster
# Usage: python test_extras.py <path-or-url>      (a local path is also served over a temporary local HTTP server for part 3)
# Test-only dependencies: playwright, zxing-cpp, pillow (never loaded by the page).
import sys,os,io,re,datetime,threading,functools,http.server,urllib.parse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pageurl import page_url
from playwright.sync_api import sync_playwright
import zxingcpp
from PIL import Image
arg=sys.argv[1]; url=page_url(arg); bad=0
def check(tag,name,ok,extra=''):
  global bad; bad+=not ok; print(tag,'|',name,'|','OK' if ok else 'FAIL',extra)
SEG='، وبلغ مجموع ما خُصم من شحناتي حتى تاريخه {x} جنيه على {n} شحنة'
def wa_text(pg,i):
  h=pg.get_attribute(f'#sa{i}','href'); return urllib.parse.parse_qs(urllib.parse.urlparse(h).query)['text'][0]
def unfold(t): return t.replace('\r\n ','')
def decode_png(png):
  img=Image.open(io.BytesIO(png)).convert('L'); r=zxingcpp.read_barcodes(img)
  return [x.text for x in r]

# serve a local file over http for the poster test
http_url=None; srv=None
if url.startswith('file:'):
  path=urllib.parse.unquote(urllib.parse.urlparse(url).path).lstrip('/') if os.name=='nt' else urllib.parse.unquote(urllib.parse.urlparse(url).path)
  d,fn=os.path.split(os.path.abspath(path))
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
  srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=d))
  threading.Thread(target=srv.serve_forever,daemon=True).start()
  http_url=f'http://127.0.0.1:{srv.server_address[1]}/{fn}'
else:
  http_url=url

with sync_playwright() as p:
  for eng,dev in [('chromium','Pixel 7'),('webkit','iPhone 13')]:
    b=getattr(p,eng).launch(); tag=f'{eng}/{dev}'
    c=b.new_context(**p.devices[dev],accept_downloads=True); pg=c.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(url)
    for k,v in {'name':'عصام تجربة','phone':'01000000000','meter':'12345678','d1':'3000','prev':'CMP-111'}.items(): pg.fill('#'+k,v)
    pg.select_option('#tw','B'); pg.select_option('#fl','3'); pg.select_option('#ap','7')
    # ---------- 1) charge log ----------
    i_sc=pg.evaluate("TO.findIndex(o=>o.n==='201278117626'&&!o.em)")
    base=wa_text(pg,i_sc)
    check(tag,'log: no sentence before rows','وبلغ مجموع' not in base)
    closed=not pg.locator('#logAdd').is_visible()
    pg.click('#logW summary')
    check(tag,'log: collapsible section + add button',closed and pg.locator('#logW summary').inner_text().strip().startswith('سجل الشحنات (اختياري)') and pg.locator('#logAdd').is_visible() and pg.locator('#logW').evaluate('e=>!!e.closest("#out")'))
    pg.click('#logAdd'); pg.click('#logAdd')
    rows=pg.locator('#logRows .lrow')
    check(tag,'log: two rows added',rows.count()==2)
    rows.nth(0).locator('.l-dt').fill('2026-11-20'); rows.nth(0).locator('.l-amt').fill('500'); rows.nth(0).locator('.l-ded').fill('150')
    rows.nth(1).locator('.l-dt').fill('2026-12-01'); rows.nth(1).locator('.l-amt').fill('٣٠٠'); rows.nth(1).locator('.l-ded').fill('120.5')
    summ=pg.locator('#logSum').inner_text()
    check(tag,'log: total shown immediately','270.5' in summ and '2' in summ and '800' in summ,summ)
    t=wa_text(pg,i_sc); seg=SEG.format(x='270.5',n=2)
    check(tag,'log: sentence in complaint link',seg in t)
    check(tag,'log: nothing else changed',t.replace(seg,'')==base)
    letter=pg.locator('#letter').inner_text()
    check(tag,'log: sentence in printed letter',seg in letter)
    stored=pg.evaluate("(()=>{try{return localStorage.getItem('khadamat.chargelog.v1')}catch(e){return 'ERR'}})()")
    check(tag,'log: not saved unless chosen',stored is None,repr(stored))
    rows.nth(0).locator('.del').click()
    check(tag,'log: delete row updates total',SEG.format(x='120.5',n=1) in wa_text(pg,i_sc))
    pg.check('#logKeep')
    stored=pg.evaluate("(()=>{try{return localStorage.getItem('khadamat.chargelog.v1')}catch(e){return 'ERR'}})()")
    check(tag,'log: saved after opting in',stored is not None and '120.5' in stored,repr(stored)[:80])
    check(tag,'log: "يُحفظ على جهازك فقط" shown','يُحفظ على جهازك فقط' in pg.locator('#logW').inner_text())
    pg.click('#logClear')
    stored=pg.evaluate("(()=>{try{return localStorage.getItem('khadamat.chargelog.v1')}catch(e){return 'ERR'}})()")
    check(tag,'log: clear removes rows + storage',stored is None and rows.count()==0 and 'وبلغ مجموع' not in wa_text(pg,i_sc))
    # ---------- 2) calendar reminder ----------
    pg.evaluate("()=>{document.getElementById('nno').value='N-222';render()}")
    for days in (3,7,14):
      ics=pg.evaluate(f'icsText({days})')
      lines=ics.split('\r\n')
      okf=ics.startswith('BEGIN:VCALENDAR\r\n') and ics.endswith('END:VCALENDAR\r\n') and all(len(l.encode())<=75 for l in lines)
      u=unfold(ics).replace('\r\n','\n'); want=(datetime.date.today()+datetime.timedelta(days=days)).strftime('%Y%m%d')
      m=re.search(r'^DTSTART:(\d{8})T100000$',u,re.M)
      desc=re.search(r'^DESCRIPTION:(.*)$',u,re.M).group(1)
      okc=('SUMMARY:متابعة شكوى عداد الكهرباء' in u and 'CMP-111' in desc and 'N-222' in desc and 'BR-F03-F07' in desc
           and 'إن لم يصل رد، انتقل للمرحلة الثانية في الصفحة' in desc and 'مهلة' not in u and u.count('BEGIN:VEVENT')==1 and u.count('END:VEVENT')==1)
      check(tag,f'ics {days}d: valid + date',okf and m is not None and m.group(1)==want and okc,(m.group(1) if m else None,want))
    check(tag,'ics: day choices 3/7/14, default 7',pg.eval_on_selector_all('#remDays option','os=>os.map(o=>o.value).join()')=='3,7,14' and pg.input_value('#remDays')=='7')
    pg.select_option('#remDays','14')
    with pg.expect_download() as dl: pg.click('#remBtn')
    d=dl.value; pth=d.path(); data=open(pth,'rb').read().decode('utf-8')
    want=(datetime.date.today()+datetime.timedelta(days=14)).strftime('%Y%m%d')
    check(tag,'ics: download via Blob + <a download>',d.suggested_filename.endswith('.ics') and f'DTSTART:{want}T100000' in unfold(data) and pg.get_attribute('#remBtn','href').startswith('blob:'),d.suggested_filename)
    # ---------- 3) QR poster ----------
    if url.startswith('file:'):
      check(tag,'poster: button hidden on file://',not pg.locator('#posterBtn').is_visible())
    pg.goto(http_url+'#top'); pg.wait_for_timeout(100)
    check(tag,'poster: button visible on http(s)',pg.locator('#posterBtn').is_visible())
    pg.click('#posterBtn')
    expect=pg.evaluate('location.href.split("#")[0]')
    check(tag,'poster: overlay shown, rest hidden',pg.locator('#poster').is_visible() and not pg.locator('.hero').is_visible() and not pg.locator('#out').is_visible())
    pg.evaluate("document.querySelector('#qr svg').style.width='400px'")
    texts=decode_png(pg.locator('#qr svg').screenshot())
    check(tag,'poster: QR decodes to page URL (no hash)',texts==[expect],(texts,expect))
    check(tag,'poster: URL printed under QR',pg.locator('#purl').inner_text()==expect)
    pg.emulate_media(media='print')
    check(tag,'poster: print shows poster only',pg.locator('#qr svg').is_visible() and not pg.locator('#poster .pbar').is_visible() and not pg.locator('.hero').is_visible() and not pg.locator('footer').is_visible() and pg.evaluate("!!document.getElementById('pgA5')"))
    if eng=='chromium':
      pdf=pg.pdf(prefer_css_page_size=True)
      pages=len(re.findall(rb'/Type\s*/Page[^s]',pdf)); mb=re.search(rb'/MediaBox\s*\[\s*0 0 ([\d.]+) ([\d.]+)',pdf)
      size=(round(float(mb.group(1))),round(float(mb.group(2)))) if mb else None
      check(tag,'poster: prints on one A5 page',pages==1 and size==(420,595),(pages,size))
    pg.emulate_media(media='screen'); pg.click('#posterClose')
    check(tag,'poster: close restores page',pg.locator('.hero').is_visible() and not pg.locator('#poster').is_visible() and not pg.evaluate("!!document.getElementById('pgA5')"))
    if eng=='chromium':
      # encoder check across versions 1..~15 with varied content
      for s in ['a','https://x.io/','https://malak-nextpoint26.github.io/khadamat/','https://example.com/'+'p'*60+'?q=1&r=2','https://example.org/'+'x'*150,'نص عربي '+'z'*250]:
        pg.evaluate("s=>{let d=document.getElementById('qrt');if(!d){d=document.createElement('div');d.id='qrt';d.style.cssText='position:fixed;top:0;left:0;width:600px;background:#fff;z-index:99';document.body.appendChild(d)}d.innerHTML=QR.svg(s);d.firstChild.style.width='600px'}",s)
        texts=decode_png(pg.locator('#qrt svg').screenshot())
        check(tag,f'QR encoder roundtrip len {len(s.encode())}',texts==[s])
    check(tag,'no page errors',not errs,errs)
    c.close(); b.close()
if srv: srv.shutdown()
print('FAILS',bad); sys.exit(1 if bad else 0)
