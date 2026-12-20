import sys, io, os
from playwright.sync_api import sync_playwright
from PIL import Image
files = sys.argv[1].split(','); od = sys.argv[2]; bg = sys.argv[3] if len(sys.argv) > 3 else '#f1f1f1'; cell = int(sys.argv[4]) if len(sys.argv) > 4 else 256
os.makedirs(od, exist_ok=True)
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 3; rows = (len(files) + cols - 1) // cols
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    pages = []
    for f in files:
        pg = b.new_page(viewport={'width': 512, 'height': 512})
        pg.goto(f'http://127.0.0.1:8766/preview.html?f={f}')
        pg.evaluate(f"() => document.body.style.background = '{bg}'")
        pg.wait_for_function('() => window.ready === true', timeout=20000)
        pages.append(pg)
    for t in range(73):
        W = Image.new('RGB', (cell * cols, cell * rows), bg)
        for k, pg in enumerate(pages):
            pg.evaluate(f'() => window.anim.goToAndStop({t}, true)')
            im = Image.open(io.BytesIO(pg.screenshot(type='jpeg', quality=95))).convert('RGB').resize((cell, cell), Image.LANCZOS)
            W.paste(im, ((k % cols) * cell, (k // cols) * cell))
        W.save(f'{od}/{t:03d}.png')
    b.close()
print('ok')
