# Public address of the page (used for og:url, og:image, the share link and the QR code when the page is opened as a local file).
SITE_URL='https://malak-nextpoint26.github.io/khadamat/'
BRAND='ملاك نكست بوينت'
TAGLINE='معاً لرفاهية كمبوند نكست بوينت'
STRIP='مبادرة مستقلة من الملاك — غير تابعة للشركة المطوّرة'
OG_VER='v2'   # bump when the preview images change, so WhatsApp does not show its cached copy
# section links with their own preview: folder -> (anchor in the page, og:title suffix, big title, sub line, og:description)
SECTIONS={
 'gas':    ('gas',     'الغاز الطبيعي',  'الغاز الطبيعي',         'معاينة الأسبوع القادم. سجّل الآن',     'الغاز الطبيعي — معاينة الأسبوع القادم. سجّل الآن. مبادرة مستقلة من الملاك.'),
 'kahraba':('kahraba', 'الكهرباء',       'الكهرباء',              'مديونية العدادات الكودية: رسائل جاهزة', 'الكهرباء — مديونية العدادات الكودية: رسائل جاهزة. مبادرة مستقلة من الملاك.'),
 'qadaya': ('cases',   'متابعة القضايا', 'متابعة القضايا العامة',  'قريباً',                               'متابعة القضايا العامة — قريباً. مبادرة مستقلة من الملاك.'),
}
def og_name(key=None): return f'og-{key}-{OG_VER}.png' if key else f'og-{OG_VER}.png'
def section_url(key): return SITE_URL+key+'/'
def section_title(key): return f'{BRAND} | {SECTIONS[key][1]}'
