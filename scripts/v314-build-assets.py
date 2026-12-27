# -*- coding: utf-8 -*-
import os, subprocess, time, urllib.request, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

root = Path.cwd()

# 1) OG version pill
og = root / 'og-image.png'
im = Image.open(og).convert('RGB')
d = ImageDraw.Draw(im)
d.rounded_rectangle((396, 64, 478, 98), radius=17, fill=(236, 244, 232), outline=(184, 206, 183), width=1)
font = None
for fp in [
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',
    '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf',
]:
    if os.path.exists(fp):
        try:
            font = ImageFont.truetype(fp, 19)
            break
        except Exception:
            pass
if font is None:
    font = ImageFont.load_default()
d.text((438, 81), 'v3.14', font=font, fill=(50, 98, 58), anchor='mm')
im.save(og, optimize=True)
print('og', og.stat().st_size)

# 2) PWA screenshots from local http server
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8103', '--bind', '127.0.0.1'], cwd=root,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(40):
        try:
            urllib.request.urlopen('http://127.0.0.1:8103/', timeout=2).read(100)
            break
        except Exception:
            time.sleep(0.5)
    with sync_playwright() as p:
        kw = {'headless': True, 'args': ['--no-sandbox']}
        for cand in ['/usr/local/bin/chromium', '/usr/bin/chromium', '/usr/bin/chromium-browser']:
            if os.path.exists(cand):
                kw['executable_path'] = cand
                break
        b = p.chromium.launch(**kw)
        for w, h, file in [(540, 1170, 'screenshot-mobile-home.png'), (1280, 720, 'screenshot-wide-home.png')]:
            ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1, is_mobile=False)
            pg = ctx.new_page()
            pg.route('*cdn.jsdelivr.net*', lambda r: r.abort())
            pg.goto(f'http://127.0.0.1:8103/?shot=v314-{w}', wait_until='domcontentloaded', timeout=60000)
            pg.wait_for_function("document.querySelector('.logo small') && document.querySelector('.logo small').textContent==='v3.14'", timeout=60000)
            pg.evaluate("""(()=>{try{localStorage.clear();}catch(e){};const sb=document.getElementById('swUpdateBar');if(sb)sb.remove();document.documentElement.removeAttribute('data-theme');setFruit('kiwi');month=12;setView('home');window.scrollTo(0,0);if(!document.getElementById('__shot_hide_scroll')){const st=document.createElement('style');st.id='__shot_hide_scroll';st.textContent='html{scrollbar-width:none}html::-webkit-scrollbar{display:none}';document.head.appendChild(st);}})()""")
            pg.wait_for_timeout(700)
            pg.evaluate("(()=>{const sb=document.getElementById('swUpdateBar');if(sb)sb.remove();})()")
            pg.wait_for_timeout(150)
            pg.screenshot(path=str(root / file))
            print(file, (root / file).stat().st_size)
            ctx.close()
        b.close()
finally:
    srv.terminate()
    try:
        srv.wait(timeout=5)
    except Exception:
        srv.kill()
