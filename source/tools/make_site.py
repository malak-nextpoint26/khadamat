# Link (hosted) version: same page, wording adapted for a public URL, plus search/preview tags and the published side files:
#   dist/index.html, og-v3.jpg, og-<section>-v3.jpg, <section>/index.html (own preview, then redirect), robots.txt, sitemap.xml
import sys,os,json,shutil,datetime,html
src,outdir=sys.argv[1],sys.argv[2]
s=open(src,encoding='utf-8').read()
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from site_config import SITE_URL,BRAND,SECTIONS,og_name,section_url,section_title
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src')
OG_TITLE='ملاك نكست بوينت — الكهرباء والغاز الطبيعي'
DESC='بوابة معلومات لملاك كمبوند نكست بوينت بالمقطم: مديونية عدادات الكهرباء الكودية برسائل جاهزة، والتسجيل في الغاز الطبيعي وآخر أخباره، بمصادرها. مبادرة مستقلة من الملاك، لا تجمع أي بيانات.'
KEYWORDS='كمبوند نكست بوينت, الغاز الطبيعي نكست بوينت, معاينة الغاز, نيكست بوينت, نكست بوينت المقطم, Next Point Compound, Next Point Mokattam, الهضبة الوسطى, المقطم, نكست هوم للتطوير العقاري, عدادات الكهرباء الكودية, مديونية سابقة, العداد الكودي مسبق الدفع, جنوب القاهرة لتوزيع الكهرباء, توصيل الغاز الطبيعي, التسجيل في الغاز الطبيعي, ملاك نكست بوينت'
def og_tags(title,desc,url,img,alt):
  return '\n'.join([
   '<meta property="og:type" content="website">','<meta property="og:locale" content="ar_AR">',
   f'<meta property="og:site_name" content="{BRAND}">',f'<meta property="og:title" content="{title}">',
   f'<meta property="og:description" content="{desc}">',f'<meta property="og:url" content="{url}">',
   f'<meta property="og:image" content="{SITE_URL}{img}">',f'<meta property="og:image:secure_url" content="{SITE_URL}{img}">',
   '<meta property="og:image:type" content="image/jpeg">',
   '<meta property="og:image:width" content="1200">','<meta property="og:image:height" content="630">',
   f'<meta property="og:image:alt" content="{alt}">','<meta name="twitter:card" content="summary_large_image">',
   f'<meta name="twitter:title" content="{title}">',f'<meta name="twitter:description" content="{desc}">',
   f'<meta name="twitter:image" content="{SITE_URL}{img}">',f'<meta name="twitter:image:alt" content="{alt}">'])
LD=json.dumps({'@context':'https://schema.org','@type':'WebSite','name':BRAND,'alternateName':'Next Point Compound','description':DESC,'url':SITE_URL,'inLanguage':'ar'},ensure_ascii=False)
SEO='\n'.join([f'<meta name="description" content="{DESC}">',f'<meta name="keywords" content="{KEYWORDS}">',
  f'<link rel="canonical" href="{SITE_URL}">',og_tags(OG_TITLE,DESC,SITE_URL,og_name(),'ملاك نكست بوينت — معاً لرفاهية كمبوند نكست بوينت'),
  f'<script type="application/ld+json">{LD}</script>'])
R=[
('<li>هذه الصفحة ملف مستقل يُفتح على جهازك، ولا ترتبط بأي موقع أو خادم.</li>','<li>الصفحة منشورة على رابط عام، لكنها لا تحتوي على أي نموذج يُرسَل إلى الموقع، ولا تستعمل ملفات تتبّع (كوكيز) ولا إحصاءات.</li>'),
('<li>لا تجمع أي بيانات ولا تحفظها. ما تكتبه يبقى على جهازك، ويُمحى عند إغلاق الصفحة.</li>','<li>لا تجمع أي بيانات ولا تحفظها. ما تكتبه يبقى في متصفحك على جهازك، ويُمحى عند إغلاق الصفحة.</li>'),
('<li>الملف صار ملكك على جهازك: احتفظ به، وعدّل في الكلام كما تحب قبل الإرسال أو الطباعة، وشاركه مع من تريد.</li>','<li>الكلام كله قابل للتعديل قبل الإرسال أو الطباعة، وشارك الرابط مع من تريد.</li>'),
('الصفحة لا تجمع بيانات ولا تتصل بأي خادم','الصفحة لا تجمع بيانات ولا ترسل ما تكتبه إلى أي موقع'),
('أخبرنا لنحدّث الملف.','أخبرنا لنحدّث الصفحة.'),
('<meta name="color-scheme" content="light dark">','<meta name="color-scheme" content="light dark">\n'+SEO),
]
for a,b in R:
  assert a in s,a[:40]; s=s.replace(a,b)
assert 'noindex' not in s
os.makedirs(outdir,exist_ok=True)
open(os.path.join(outdir,'index.html'),'w',encoding='utf-8',newline='\n').write(s)
# preview images: versioned names, so WhatsApp fetches them again instead of reusing a cached (failed) preview
shutil.copyfile(os.path.join(SRC,og_name()),os.path.join(outdir,og_name()))
# one small page per section: its own preview, then straight to the section (no script, no extra request)
for k,(anchor,suffix,big,sub,desc) in SECTIONS.items():
  shutil.copyfile(os.path.join(SRC,og_name(k)),os.path.join(outdir,og_name(k)))
  t=section_title(k)
  page=f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE_URL}">
{og_tags(t,desc,section_url(k),og_name(k),html.escape(big+' — '+sub))}
<meta http-equiv="refresh" content="0; url=../#{anchor}">
<style>body{{font-family:"Noto Kufi Arabic","Segoe UI",Tahoma,sans-serif;margin:0;padding:32px 16px;text-align:center;background:#f4f6f7;color:#1b2430}}a{{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:999px;background:#0f4c5c;color:#fff;font-weight:700;text-decoration:none}}</style>
</head>
<body><p><a href="../#{anchor}">{t}</a></p></body>
</html>
'''
  os.makedirs(os.path.join(outdir,k),exist_ok=True)
  open(os.path.join(outdir,k,'index.html'),'w',encoding='utf-8',newline='\n').write(page)
# search engines
bd=datetime.date.fromisoformat(os.environ['BUILD_DATE']) if os.environ.get('BUILD_DATE') else datetime.date.today()
open(os.path.join(outdir,'robots.txt'),'w',encoding='utf-8',newline='\n').write(f'User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n')
urls=[SITE_URL]+[section_url(k) for k in SECTIONS]
open(os.path.join(outdir,'sitemap.xml'),'w',encoding='utf-8',newline='\n').write(
  '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
  ''.join(f'  <url><loc>{u}</loc><lastmod>{bd.isoformat()}</lastmod></url>\n' for u in urls)+'</urlset>\n')
print(os.path.join(outdir,'index.html'))
