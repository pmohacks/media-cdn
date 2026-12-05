#!/usr/bin/env python3
"""PMO Hacks yellow carousel renderer. Usage: render.py spec.json outdir"""
import json, sys, os, subprocess, html, base64, re
HERE = os.path.dirname(os.path.abspath(__file__))
def b64(p): return base64.b64encode(open(os.path.join(HERE,p),'rb').read()).decode()
THEMES = {
 'yellow': dict(bg='#F7E018', frame='#111214', ink='#111214', sub='#2B2C2E', tagbg='#111214', tagfg='#F7E018', tagbd='#111214', cardbg='#FFFFFF', cardbd='#111214', cardsh='#111214', chipbg='#111214', chipfg='#F7E018', cardfg='#111214', rule='#111214', ctabg='#111214', ctafg='#F7E018', ctash='#FFFFFF'),
 'light':  dict(bg='#F5F5F2', frame='#111214', ink='#111214', sub='#4A4D52', tagbg='#F7E018', tagfg='#111214', tagbd='#111214', cardbg='#F7E018', cardbd='#111214', cardsh='#111214', chipbg='#111214', chipfg='#F7E018', cardfg='#111214', rule='#111214', ctabg='#111214', ctafg='#F7E018', ctash='#F7E018'),
 'dark':   dict(bg='#111214', frame='#F7E018', ink='#F5F5F2', sub='#D2D2CE', tagbg='#F7E018', tagfg='#111214', tagbd='#F7E018', cardbg='#1B1C1F', cardbd='#F7E018', cardsh='#F7E018', chipbg='#F7E018', chipfg='#111214', cardfg='#F5F5F2', rule='#F7E018', ctabg='#F7E018', ctafg='#111214', ctash='#F5F5F2'),
}
BANNED = [r'\bUSD\b', r'ten-dollar', r'\bleverage\b', r'\bsynerg']
def esc(s): return html.escape(s)
def lint(spec):
    blob = json.dumps(spec)
    bad = [p for p in BANNED if re.search(p, blob, re.I)]
    if bad: sys.exit('Copy lint failed (use $ not USD, plain English): %s' % bad)
def hl_size(text, n_extra):
    L = len(text)
    if L <= 30: return 96
    if L <= 45: return 86
    if L <= 60: return 76
    return 68
def slide_html(s, i, n, fonts):
    t = THEMES[s.get('theme','yellow')]
    logo = s.get('theme','yellow')
    hs = s.get('headline_size') or hl_size(s['headline'], len(s.get('cards',[])))
    cards = ''.join(f'''<div class="card"><span class="chip">{esc(c['label'])}</span><p>{esc(c['text'])}</p></div>''' for c in s.get('cards',[]))
    box = ''
    if s.get('box'):
        box = f'<div class="card box"><span class="chip">{esc(s["box"]["label"])}</span><p>{esc(s["box"]["text"])}</p></div>'
    cta = f'<div class="cta">{esc(s["cta"])}</div>' if s.get('cta') else ''
    sub = f'<p class="sub">{esc(s["sub"])}</p>' if s.get('sub') else ''
    page = s.get('page') or (f'SWIPE -> {i:02d} / {n:02d}' if i==1 else f'{i:02d} / {n:02d}')
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><style>
@font-face{{font-family:Archivo;src:url(data:font/ttf;base64,{fonts['arch']}) format('truetype');font-weight:100 900;font-stretch:62% 125%;}}
@font-face{{font-family:Plex;src:url(data:font/ttf;base64,{fonts['mono']}) format('truetype');font-weight:700;}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{background:{t['frame']};padding:14px;font-family:Archivo}}
.s{{width:1052px;height:1322px;background:{t['bg']};position:relative;padding:62px 72px 0 72px;display:flex;flex-direction:column}}
.hdr{{display:flex;justify-content:space-between;align-items:center;height:80px}}
.brand{{display:flex;align-items:center;gap:12px;font-weight:900;font-stretch:118%;font-size:30px;color:{t['ink']};letter-spacing:.5px}}
.brand img{{width:82px;height:80px;margin-left:-4px}}
.tag{{font-family:Plex;font-weight:700;font-size:20px;letter-spacing:3.2px;background:{t['tagbg']};color:{t['tagfg']};border:3px solid {t['tagbd']};padding:10px 18px 9px}}
.mid{{flex:1;display:flex;flex-direction:column;justify-content:center;padding-bottom:20px}}
h1{{font-weight:900;font-stretch:72%;font-size:{hs}px;line-height:.93;letter-spacing:-1.5px;color:{t['ink']};text-transform:uppercase}}
.sub{{margin-top:30px;font-weight:600;font-size:35px;line-height:1.38;letter-spacing:-.3px;color:{t['sub']}}}
.cards{{margin-top:22px}}
.card{{position:relative;background:{t['cardbg']};border:3px solid {t['cardbd']};box-shadow:10px 10px 0 {t['cardsh']};padding:28px 30px 28px;margin-top:26px}}
.chip{{display:inline-block;font-family:Plex;font-weight:700;font-size:20px;letter-spacing:2.4px;background:{t['chipbg']};color:{t['chipfg']};padding:5px 12px 4px}}
.card p{{margin-top:14px;font-weight:700;font-size:32px;line-height:1.38;letter-spacing:-.4px;color:{t['cardfg']}}}
.box{{margin-top:48px}}
.cta{{margin-top:56px;background:{t['ctabg']};color:{t['ctafg']};box-shadow:10px 10px 0 {t['ctash']};text-align:center;font-weight:900;font-stretch:118%;font-size:38px;letter-spacing:.8px;padding:26px 20px}}
.ftr{{position:absolute;left:72px;right:72px;bottom:0;height:110px;border-top:3px solid {t['rule']};display:flex;justify-content:space-between;align-items:flex-start;padding-top:28px;font-family:Plex;font-weight:700;font-size:20px;letter-spacing:2.4px;color:{t['ink']};padding-bottom:4px}}
</style></head><body><div class="s">
<div class="hdr"><div class="brand"><img src="data:image/png;base64,{b64('logo-'+logo+'.png')}">PMO HACKS</div><div class="tag">{esc(s['tag'])}</div></div>
<div class="mid"><h1>{esc(s['headline'])}</h1>{sub}{box}<div class="cards">{cards}</div>{cta}</div>
<div class="ftr"><span>{esc(s['footer'])}</span><span>{esc(page)}</span></div>
</div></body></html>'''
def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    lint(spec)
    fonts = dict(arch=b64('fonts/Archivo.ttf'), mono=b64('fonts/PlexMono-Bold.ttf'))
    n = len(spec['slides'])
    for i, s in enumerate(spec['slides'], 1):
        if not s: continue
        hp = os.path.join(out, f"{spec['slug']}-slide-{i:02d}.html")
        open(hp,'w').write(slide_html(s, i, n, fonts))
        png = hp[:-5] + '.png'
        subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1',
                        '--window-size=1080,1350','--screenshot='+png,'file://'+hp], check=True, capture_output=True)
        os.remove(hp); print(png)
main()
