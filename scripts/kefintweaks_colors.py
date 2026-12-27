"""Writes skins/keycap/src/30-kefintweaks-colors.css.

KefinTweaks hard-codes white text and dark panels in its own CSS and JS. This reads a KefinTweaks checkout and
maps each of those colours to one of Keycap's. Run it when a new KefinTweaks version changes its panels:

    git clone --depth 1 --branch v0.5.3 https://github.com/ranaldsgift/KefinTweaks ../KefinTweaks
    python scripts/kefintweaks_colors.py ../KefinTweaks
"""
import re,os,sys
if len(sys.argv)!=2: sys.exit(__doc__)
K=sys.argv[1]
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','skins','keycap','src','30-kefintweaks-colors.css')
C=[f'scripts/{x}.css' for x in 'breadcrumbNav configuration modal search seriesEpisodes subtitleSearch userManager watchlist'.split()]+[f'configuration/{x}.css' for x in ('homeScreen-configuration','homeScreenAdvancedEditor','homeScreenSectionEditor')]
J=[f'scripts/{x}.js' for x in 'ui multiUserSession toaster modal skinManager homeScreenSectionConfigure homeScreenPin watchTogether hamburgerMenu search configuration watchlist'.split()]+[f'configuration/{x}.js' for x in ('homeScreen-configuration','homeScreenSectionEditor','versionPreferences-configuration','homescreenBenchmark')]
css=[]
for f in C: css.append(open(f'{K}/{f}',encoding='utf8').read())
for f in J:
    s=open(f'{K}/{f}',encoding='utf8').read()
    css+=re.findall(r'tyle\w*\.(?:textContent|innerHTML) ?= ?`(.*?)`',s,re.S)+re.findall(r'<style[^>]*>(.*?)</style>',s,re.S)
txt='\n'.join(css)
txt=re.sub(r'/\*.*?\*/','',txt,flags=re.S)
def rgba(v):
    v=v.strip().lower()
    n={'white':'#ffffff','black':'#000000'}; v=n.get(v,v)
    m=re.fullmatch(r'#([0-9a-f]{3}|[0-9a-f]{6})',v)
    if m:
        h=m[1]; h=''.join(c*2 for c in h) if len(h)==3 else h
        return (*[int(h[i:i+2],16) for i in (0,2,4)],1.0)
    m=re.fullmatch(r'rgba?\(\s*(\d+)[, ]+(\d+)[, ]+(\d+)(?:\s*[,/]\s*([\d.]+))?\s*\)',v)
    if m: return (int(m[1]),int(m[2]),int(m[3]),float(m[4] or 1))
def kind(c):
    r,g,b,a=c
    if max(r,g,b)-min(r,g,b)<=24: return 'light' if min(r,g,b)>=170 else 'dark' if max(r,g,b)<=70 else 'grey'
    if b>=200 and b>=g>=110 and r<=110: return 'blue'
    return 'other'
CP=r'(#[0-9a-fA-F]{3,6}\b|rgba?\([^)]*\)|\bwhite\b|\bblack\b)'
out={}
def blocks(t):
    i=0
    while True:
        m=re.compile(r'([^{};]+)\{').search(t,i)
        if not m: return
        d=1;j=m.end()
        while j<len(t) and d: d+= (t[j]=='{')-(t[j]=='}'); j+=1
        if m[1].strip().startswith('@media'): yield from blocks(t[m.end():j-1])
        else: yield m[1].strip(),t[m.end():j-1]
        i=j
for sel,body in blocks(txt):
    if sel.startswith('@') or '${' in sel+body and '${' in sel: continue
    if re.search(r'spotlight|\.card|videoOsd|osd|scrubber|trickplay|keyframes|snow|:root|^html$|^\.(listItem|badge)',sel,re.I): continue
    decl=dict((a.strip().lower(),b.replace('!important','').strip()) for a,b in re.findall(r'([\w-]+)\s*:\s*([^;]+)',body))
    bg=decl.get('background-color') or decl.get('background') or ''
    over=re.search(r'overlay|backdrop',sel,re.I) and 'fixed' in decl.get('position','')
    bgc=re.match(CP,bg); bgc=rgba(bgc[1]) if bgc else None
    if re.match(r'var\(--theme-primary-color',bg): solid='blue'
    elif bgc and bgc[3]>=.6 and kind(bgc) in('blue','other'): solid=kind(bgc)
    elif 'gradient' in bg and re.search(r'#00a4dc|#4caf50|#f44|#667',bg): solid='other'
    else: solid=None
    d=[]
    for p,v in decl.items():
        if p=='color':
            if '${' in v: continue
            m=re.search(CP,v) if v.startswith('var(--main') else re.fullmatch(CP,v)
            c=rgba(m[1]) if m else None
            if not c: continue
            k=kind(c)
            if solid=='blue' and k=='light': d.append('color: var(--k-on-blue) !important')
            elif solid: continue
            elif k in('light','dark','grey'): d.append(f"color: var(--k-ink{'' if c[3]>=.8 and k!='grey' else '-2'}) !important")
            elif k=='blue': d.append('color: var(--k-blue) !important')
        elif p in('background','background-color') and not over:
            if 'url(' in v or '${' in v: continue
            if solid=='blue': d.append('background: var(--k-blue) !important')
            elif 'gradient' in v:
                if '#00a4dc' in v: d.append('background: var(--k-blue) !important')
                continue
            elif bgc:
                k,a=kind(bgc),bgc[3]
                if k=='light' and a<.6: d.append(f'background: rgb(from var(--k-ink) r g b / {round(a*.75,3)}) !important')
                elif k in('dark','grey') and a>=.5: d.append('background: var(--k-sheet) !important')
                elif k=='dark': d.append(f'background: rgb(from var(--k-ink) r g b / {round(a*.2,3)}) !important')
                elif k=='blue': d.append('background: var(--k-blue-soft) !important')
        elif p.startswith('border') and 'radius' not in p:
            m=re.search(CP,v); c=rgba(m[1]) if m else None
            if not c: continue
            side=p if p.endswith('color') else p+'-color'
            if side.count('color')>1: continue
            k=kind(c)
            if k in('light','dark','grey'): d.append(f'{side}: var(--k-hair) !important')
            elif k=='blue': d.append(f'{side}: var(--k-blue) !important')
    if not d: continue
    ss=[]
    for x in re.split(r',(?![^(]*\))',re.sub(r'\s+',' ',sel)):
        x=x.strip()
        if x.count('[')!=x.count(']') or x.count('(')!=x.count(')'): continue
        if not x or re.match(r'(html|body)\b',x): x=re.sub(r'^(html|body)',r'\1:not(#k)',x); ss.append(x) if x else 0
        else: ss.append('body:not(#k) '+x)
    if ss: out.setdefault('; '.join(d),[]).extend(s for s in ss if s not in out.get('; '.join(d),[]))
# order matters (hover after base), so keep one line per source rule group in first-seen order
def rank(s): return 2 if re.search(r'\.active|\.selected|is-active|:checked',s) else 1 if ':hover' in s or ':focus' in s else 0
lines=[]
for r in (0,1,2):
    for d,ss in out.items():
        q=[s for s in ss if rank(s)==r]
        if q: lines.append(', '.join(q)+' { '+d+'; }')
def both(tmpl,alphas,c='255,255,255'):
    return ', '.join(f'[style*="{tmpl.replace("@",x)}"]' for a in alphas for x in (f'rgba({c},{a}', f'rgba({c.replace(",",", ")}, {a}'))
SC=':is(.page, .dialog, [class*="modal"], [class*="kefin"], [id*="kefin"], [class*="configPage"])'
P=';'
inline=f"""/* the same colours written straight into its elements */
{SC} :is({both('color: @',('0.5','0.6','0.7'))}, [style*="color: #ccc"]):not([style*="-color: rgba(255"]) {{ color: var(--k-ink-2) !important; }}
{SC} :is({both('color: @',('0.8','0.9'))}, [style*="color: white"], [style*="color: #fff"], [style*="color: rgb(255, 255, 255)"]):not([style*="-color: rgba(255"], [style*="background: #4CAF50"], [style*="background: #f"], [style*="background: rgb(2"], .subtitleappearance-preview-text) {{ color: var(--k-ink) !important; }}
{both('border: 1px solid @',('',))}, {both('border-top: 1px solid @',('',))}, {both('border-bottom: 1px solid @',('',))}, [style*="border:1px solid rgba(255,255,255"], [style*="border-bottom:1px solid rgba(255,255,255"] {{ border-color: var(--k-hair) !important; }}
{both('background: @',('0.0',))} {{ background: rgb(from var(--k-ink) r g b / 0.04) !important; }}
{both('background: @',('0.1',))} {{ background: var(--k-sheet) !important; }}
{both('background: @',('0.2','0.3'),'0,0,0')} {{ background: rgb(from var(--k-ink) r g b / 0.05) !important; }}
[style*="background: #1a1a1a"], [style*="background: rgba(26"] {{ background: var(--k-sheet) !important; color: var(--k-ink) !important; }}
[style*="color: #00a4dc"] {{ color: var(--k-blue) !important; }}"""
open(OUT,'w',encoding='utf8',newline='\n').write('\n/* ───────── KefinTweaks panels ─────────\n   KefinTweaks writes white text for dark themes; these lines put its panels on paper. */\n'+'\n'.join(lines)+'\n'+inline+'\n')
print(len(lines),'rules')
