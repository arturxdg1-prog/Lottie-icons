import sys, os, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
files = sys.argv[1].split(','); frames = [int(x) for x in sys.argv[2].split(',')]; out = sys.argv[3]
bg = sys.argv[4] if len(sys.argv) > 4 else '#f1f1f1'
cell = 256
sheet = Image.new('RGB', (cell * len(frames), cell * len(files)), bg)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    pg = b.new_page(viewport={'width': 512, 'height': 512})
    errs = []
    pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.on('pageerror', lambda e: errs.append(str(e)))
    for r, f in enumerate(files):
        pg.goto(f'http://127.0.0.1:8766/preview.html?f={f}')
        pg.evaluate(f"() => document.body.style.background = '{bg}'")
        pg.wait_for_function('() => window.ready === true', timeout=20000)
        for c, t in enumerate(frames):
            pg.evaluate(f'() => window.anim.goToAndStop({t}, true)')
            im = Image.open(io.BytesIO(pg.screenshot(type='png'))).convert('RGB').resize((cell, cell), Image.LANCZOS)
            sheet.paste(im, (c * cell, r * cell))
    b.close()
    if errs: print('ERRORS', errs[:5])
sheet.save(out, quality=90)
print(out)
