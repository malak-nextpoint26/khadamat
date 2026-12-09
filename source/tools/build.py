import base64,sys,re,urllib.parse
import os
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src')+os.sep
h=open(S+'compound_head.html').read(); i=open(S+'info2.html').read(); t=open(S+'compound_tail.html').read(); n=open(S+'news.html').read()
b=base64.b64encode(open(S+'hassan_msg.jpg','rb').read()).decode()
import os
st=open(S+'static.html').read() if os.path.exists(S+'static.html') else ''
out=(h.replace('__STATIC__',st)+i+t.replace('__NEWS__',n)).replace('__IMG__',b)
# «آخر تحديث» of the updates section = build date (local), e.g. «9 ديسمبر 2026». Override with BUILD_DATE=YYYY-MM-DD.
import datetime
MONTHS=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
bd=datetime.date.fromisoformat(os.environ['BUILD_DATE']) if os.environ.get('BUILD_DATE') else datetime.date.today()
out=out.replace('__BUILD_DATE__',f'{bd.day} {MONTHS[bd.month-1]} {bd.year}')
assert '__BUILD_DATE__' not in out
# home-screen icon (inline data: so opening the page makes no request), public address, and the no-JS WhatsApp share link
import html as _html
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from site_config import SITE_URL,SECTIONS,section_url,section_title
out=out.replace('__ICON__',base64.b64encode(open(S+'icon.png','rb').read()).decode()).replace('__SITE_URL__',SITE_URL)
# gas post screenshot: already redacted, embedded byte-for-byte (no re-encoding)
out=out.replace('__GASIMG__',base64.b64encode(open(S+'gas_post_9-12.jpg','rb').read()).decode())
# «مشاركة هذا القسم»: wa.me link carrying the section's own address (its preview comes from that address's og tags)
SHICON='<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><circle class="f" cx="18" cy="5" r="3"/><circle class="f" cx="6" cy="12" r="3"/><circle class="f" cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg>'
for k in SECTIONS:
  u=section_url(k)
  out=out.replace(f'__SECSHARE_{k}__',f'<a class="secshare" id="ss-{k}" href="https://wa.me/?text={urllib.parse.quote(u,safe="")}" data-url="{u}" data-title="{section_title(k)}" target="_blank" rel="noopener">{SHICON}مشاركة هذا القسم</a>')
m=re.search(r'<p id="shareMsg" hidden>(.*?)</p>',out,re.S); assert m,'shareMsg missing'
out=out.replace('__SHARE_WA__','https://wa.me/?text='+urllib.parse.quote(_html.unescape(m.group(1)).replace('{URL}',SITE_URL),safe=''))
assert not re.search(r'__[A-Z_]+__',out),re.search(r'__[A-Z_]+__',out)
# percent-encode non-ASCII characters inside href values
out=re.sub(r'href="([^"]*)"',lambda m:'href="'+urllib.parse.quote(m.group(1),safe=":/?&=%#@+,;~!*'()-._")+'"',out)
open(sys.argv[1],'w',encoding='utf-8',newline='\n').write(out)
