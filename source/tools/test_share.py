# «انشر لمساعدة جيرانك» section, on Chromium (Pixel 7) and WebKit (iPhone 13), over file:// and http(s), with and without JavaScript:
#  - WhatsApp button: real <a href="https://wa.me/?text=..."> fully percent-encoded; decodes to the exact message with the page address; opens wa.me
#  - «مشاركة…» calls navigator.share({title,text,url}) synchronously inside the tap, and is shown only when supported
#  - «نسخ الرابط» copies the address; the QR code decodes to the address; «امسح للدخول، أو اضغط هنا» links to it
#  - header share icon jumps to the section; «طباعة» opens the A5 sign (only the sign prints, one A5 page) and calls print()
# Usage: python test_share.py <path-or-url>
import sys,os,io,re,urllib.parse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pageurl import page_url
from localserve import http_version
from site_config import SITE_URL
from playwright.sync_api import sync_playwright
import zxingcpp
from PIL import Image
url=page_url(sys.argv[1]); http_url,srv=http_version(url); bad=0
MSG=('ملاك نكست بوينت 🏢\n'
     'بوابة معلومات للملاك: مديونية عدادات الكهرباء برسائل جاهزة، والتسجيل في الغاز الطبيعي وآخر أخباره، بمصادرها. لا تجمع أي بيانات.\n'
     '{URL}\n'
     'انشره لمساعدة جيرانك.')
def check(tag,name,ok,extra=''):
  global bad; bad+=not ok; print(tag,'|',name,'|','OK' if ok else 'FAIL',extra)
def decode(png): return [x.text for x in zxingcpp.read_barcodes(Image.open(io.BytesIO(png)).convert('L'))]
def wa_ok(h,u):
  if not re.fullmatch(r"https://wa\.me/\?text=[A-Za-z0-9%\-_.!~*'()]+",h or ''): return False
  return urllib.parse.parse_qs(urllib.parse.urlparse(h).query)['text'][0]==MSG.replace('{URL}',u)
SHARE_STUB="Object.defineProperty(Navigator.prototype,'share',{configurable:true,value:function(d){window.__shared=d;return Promise.resolve()}})"
NO_SHARE="Object.defineProperty(Navigator.prototype,'share',{configurable:true,value:undefined});try{delete navigator.share}catch(e){}"
COPY_SPY="(()=>{const o=document.execCommand.bind(document);document.execCommand=(c,...a)=>{const r=o(c,...a);if(c==='copy'){const e=document.activeElement;window.__copied=(e&&'value' in e)?e.value:String(getSelection())}return r}})()"
targets=[(url,'file' if url.startswith('file:') else 'live')]+([(http_url,'http')] if srv else [])
with sync_playwright() as p:
  for eng,dev in [('chromium','Pixel 7'),('webkit','iPhone 13')]:
    b=getattr(p,eng).launch()
    for u0,kind in targets:
      tag=f'{eng}/{dev}/{kind}'
      expect=SITE_URL if kind=='file' else u0.split('#')[0].split('?')[0]
      opts=dict(p.devices[dev])
      if eng=='chromium' and kind!='file': opts['permissions']=['clipboard-read','clipboard-write']
      c=b.new_context(**opts); c.add_init_script(SHARE_STUB); errs=[]
      c.route('https://wa.me/**',lambda r:r.fulfill(status=200,body='ok',content_type='text/html'))
      pg=c.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
      pg.goto(u0+('?fbclid=test123' if kind!='file' else '')+'#top'); pg.wait_for_timeout(150)
      # place + texts
      pos=pg.evaluate("(()=>{const s=document.getElementById('share');return s.parentElement===document.body&&s.classList.contains('view')&&!!s.querySelector('.vhead a.back')})()")
      check(tag,'own section (:target view) with «رجوع»',pos)
      check(tag,'title + line',pg.locator('#share h2').inner_text().strip()=='انشر لمساعدة جيرانك' and pg.locator('#share .lead').inner_text().strip()=='كل جار يستفيد يقوّي موقف الجميع. أرسل الرابط في جروب عمارتك.')
      # WhatsApp
      h=pg.get_attribute('#shWa','href')
      check(tag,'wa.me link encoded + exact text + address (query/hash dropped)',wa_ok(h,expect),urllib.parse.unquote(h)[-60:])
      check(tag,'wa.me is a real <a> in a new tab',pg.evaluate("document.getElementById('shWa').tagName")=='A' and pg.get_attribute('#shWa','target')=='_blank' and 'noopener' in pg.get_attribute('#shWa','rel'))
      with c.expect_page() as np: pg.click('#shWa')
      check(tag,'tap opens wa.me',np.value.url.startswith('https://wa.me/?text=')); np.value.close()
      # native share
      check(tag,'«مشاركة…» shown when supported',pg.locator('#shNative').is_visible())
      pg.click('#shNative'); sh=pg.evaluate('window.__shared||null')
      check(tag,'navigator.share called in the tap with title/text/url',bool(sh) and sh['url']==expect and sh['title']=='ملاك نكست بوينت — الكهرباء والغاز الطبيعي' and expect not in sh['text'] and sh['text'].startswith('ملاك نكست بوينت'),sh and sh.get('url'))
      # copy
      pg.evaluate(COPY_SPY); pg.click('#shCopy')
      copied=pg.evaluate('window.__copied||null'); label=pg.locator('#shCopy').inner_text()
      ok=copied==expect and 'نُسخ' in label
      if eng=='chromium' and kind!='file': ok=ok and pg.evaluate('navigator.clipboard.readText()')==expect
      check(tag,'«نسخ الرابط» copies the address',ok,(copied,label))
      # QR + direct link
      pg.evaluate("document.querySelector('#shQr svg').style.width='300px';document.querySelector('#shQr svg').style.maxWidth='none'")
      q=decode(pg.locator('#shQr svg').screenshot())
      check(tag,'QR decodes to the address',q==[expect],q)
      check(tag,'«امسح للدخول، أو اضغط هنا» links to the address',pg.get_attribute('#shLink','href')==expect and pg.locator('#shLink').inner_text().strip()=='امسح للدخول، أو اضغط هنا')
      # header icon
      pg.evaluate('scrollTo(0,0)'); pg.click('.shareico'); pg.wait_for_timeout(250)
      inview=pg.evaluate("(()=>{const r=document.getElementById('share').getBoundingClientRect();return r.top>=-2&&r.top<innerHeight})()")
      check(tag,'header share icon jumps to the section',pg.evaluate('location.hash')=='#share' and inview)
      # print (A5)
      pg.evaluate('window.__printed=0;window.print=()=>{window.__printed++};0')
      check(tag,'«طباعة» is a small secondary button',pg.locator('#shPrint').is_visible() and pg.locator('#shPrint').bounding_box()['height']<pg.locator('#shWa').bounding_box()['height'])
      pg.click('#shPrint')
      st=(pg.evaluate('window.__printed'),pg.locator('#poster').is_visible(),pg.locator('#out').is_visible())
      check(tag,'print: sign shown + print() called',st==(1,True,False),st)
      pg.evaluate("document.querySelector('#qr svg').style.width='300px'")
      q=decode(pg.locator('#qr svg').screenshot())
      check(tag,'print: sign QR decodes to the address',q==[expect] and pg.locator('#purl').inner_text()==expect,q)
      pg.emulate_media(media='print')
      check(tag,'print: only the sign is printed',pg.locator('#qr svg').is_visible() and not pg.locator('#poster .pbar').is_visible() and not pg.locator('.hero').is_visible() and not pg.locator('footer').is_visible() and not pg.locator('#share').is_visible())
      if eng=='chromium':
        pg.evaluate("document.querySelector('#qr svg').style.width=''")
        pdf=pg.pdf(prefer_css_page_size=True)
        pages=len(re.findall(rb'/Type\s*/Page[^s]',pdf)); mb=re.search(rb'/MediaBox\s*\[\s*0 0 ([\d.]+) ([\d.]+)',pdf)
        size=(round(float(mb.group(1))),round(float(mb.group(2)))) if mb else None
        check(tag,'print: one A5 page',pages==1 and size==(420,595),(pages,size))
      pg.emulate_media(media='screen'); pg.click('#posterClose')
      check(tag,'print: close returns to the share section',pg.locator('#share .sharecard').is_visible() and not pg.locator('#poster').is_visible() and not pg.evaluate("document.body.classList.contains('pmode')") and not pg.evaluate("!!document.getElementById('pgA5')"))
      check(tag,'no page errors',not errs,errs)
      c.close()
      # browser without navigator.share
      c=b.new_context(**p.devices[dev]); c.add_init_script(NO_SHARE); pg=c.new_page(); pg.goto(u0)
      check(tag,'«مشاركة…» hidden when not supported',not pg.locator('#shNative').is_visible() and pg.locator('#shCopy').is_visible())
      c.close()
      # without JavaScript: the WhatsApp button still works with the public address
      c=b.new_context(**p.devices[dev],java_script_enabled=False); pg=c.new_page(); pg.goto(u0)
      check(tag,'no-JS: wa.me link works with the public address',wa_ok(pg.get_attribute('#shWa','href'),SITE_URL) and pg.get_attribute('#shLink','href')==SITE_URL and not pg.locator('#shCopy').is_visible())
      c.close()
    b.close()
if srv: srv.shutdown()
print('FAILS',bad); sys.exit(1 if bad else 0)
