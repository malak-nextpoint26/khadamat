# Text integrity against the previous published version (docs/index.html at BASE_COMMIT):
# every text segment, link, Arabic JS string and number (3+ digits, with its count) of the old page must still be in the new page,
# except the changes requested explicitly (SPEC3.md / NEWS2.md), listed in ALLOWED below. Prints the full difference list.
# Usage: python test_integrity.py <new-page-path-or-url>
import sys,os,re,subprocess,urllib.request,urllib.parse
from collections import Counter
BASE_COMMIT='759aa2f'   # second update, as published
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
old=subprocess.run(['git','-C',ROOT,'show',f'{BASE_COMMIT}:docs/index.html'],capture_output=True,check=True).stdout.decode('utf-8')
arg=sys.argv[1]
new=urllib.request.urlopen(arg,timeout=30).read().decode('utf-8') if arg.startswith('http') else open(arg,encoding='utf-8').read()
def texts(s):
  s=re.sub(r'<style.*?</style>','',s,flags=re.S); s=re.sub(r'<script.*?</script>','',s,flags=re.S)
  return set(re.sub(r'\s+',' ',t).strip() for t in re.split(r'<[^>]+>',s) if t.strip())
hrefs=lambda s:set(urllib.parse.unquote(h) for h in re.findall(r'href="([^"]*)"',s) if not h.startswith('data:'))
def js(s):
  sc=''.join(re.findall(r'<script>(.*?)</script>',s,flags=re.S))
  return set(re.findall(r'[؀-ۿ][؀-ۿ0-9\s\.\،\(\)\«\»/:\-—…،؛]{3,}',sc))
nums=lambda s:Counter(re.findall(r'\d{3,}',re.sub(r'href="([^"]*)"',lambda m:urllib.parse.unquote(m.group(1)),re.sub(r'data:[a-z/+]+;base64,[A-Za-z0-9+/=]+','',re.sub(r'<style.*?</style>','',s,flags=re.S)))))
# (kind, text-prefix) -> reason. Each must actually be missing (a stale entry fails too).
ALLOWED={
 ('T','عناوين وأخبار — العدادات الكودية'):'SPEC3 §2: the news view now covers every topic → title «الأخبار — أحكام وأخبار تخص ملاك الكمبوندات»; electricity news kept under «الكهرباء والمرافق»',
}
# SPEC2 item 1, inside letters and messages (and their no-JS copies): an old text passes when it is present after exactly this change
def repl(s): return s.replace('المجموعة العامة لملاك الكمبوند','قناة الإعلانات بمجتمع الكمبوند').replace(' الساعة 3:00 م','')
replaced=[]
def gone(old_set,new_set,kind):
  out=[]
  for x in old_set:
    if x in new_set: continue
    if repl(x)!=x and (repl(x) in new_set or (kind=='J' and any(repl(x) in y for y in new_set))): replaced.append((kind,x)); continue
    out.append((kind,x))
  return out
to,tn=texts(old),texts(new); missing=gone(to,tn,'T')
missing+=gone(hrefs(old),hrefs(new),'H')
jn=js(new); missing+=gone(js(old),jn,'J')
no,nn=nums(old),nums(new); missing+=[('N',k) for k in no if nn[k]<no[k]]
def rule(kind,val):
  for (k,pre),why in ALLOWED.items():
    if k==kind and (val.startswith(pre) or (k=='J' and pre in val)): return (k,pre)
used=set(); bad=0
print(f'Differences vs {BASE_COMMIT} (texts/links/JS strings/numbers of the old page not found unchanged in the new one):')
for kind,val in sorted(missing):
  r=rule(kind,val); used.add(r)
  print(f"  {kind} | {val[:90].replace(chr(10),' ')} | {'allowed: '+ALLOWED[r] if r else 'NOT ALLOWED  FAIL'}"); bad+=r is None
print(f'  {len(replaced)} letter/message texts (and their no-JS copies and wa.me/mailto links) differ only by SPEC2 item 1: «المجموعة العامة لملاك الكمبوند» → «قناة الإعلانات بمجتمع الكمبوند», « الساعة 3:00 م» removed')
for r in ALLOWED:
  if r not in used: print('  stale allowance (not missing any more):',r,'FAIL'); bad+=1
added=sorted(t for t in tn if t not in to and len(t)>2)
print(f'New text segments: {len(added)} (CONTENT.md texts, section titles, buttons)')
print('FAILS',bad); sys.exit(1 if bad else 0)
