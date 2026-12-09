import base64,sys,re,urllib.parse
import os
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src')+os.sep
h=open(S+'compound_head.html').read(); i=open(S+'info2.html').read(); t=open(S+'compound_tail.html').read(); n=open(S+'news.html').read()
b=base64.b64encode(open(S+'hassan_msg.jpg','rb').read()).decode()
import os
st=open(S+'static.html').read() if os.path.exists(S+'static.html') else ''
out=(h.replace('__STATIC__',st)+i+t.replace('__NEWS__',n)).replace('__IMG__',b)
# percent-encode non-ASCII characters inside href values
out=re.sub(r'href="([^"]*)"',lambda m:'href="'+urllib.parse.quote(m.group(1),safe=":/?&=%#@+,;~!*'()-._")+'"',out)
open(sys.argv[1],'w',encoding='utf-8',newline='\n').write(out)
