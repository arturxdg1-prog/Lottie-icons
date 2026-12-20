import sys, io
import numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image
files = sys.argv[1].split(',')
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    pg = b.new_page(viewport={'width': 512, 'height': 512})
    for f in files:
        pg.goto(f'http://127.0.0.1:8766/first.html?f={f}')
        pg.wait_for_function('() => window.ready === true', timeout=20000)
        a = np.asarray(Image.open(io.BytesIO(pg.screenshot(type='png'))).convert('RGB'), float)
        pg.goto(f'http://127.0.0.1:8766/preview.html?f={f}')
        pg.wait_for_function('() => window.ready === true', timeout=20000)
        pg.evaluate('() => window.anim.goToAndStop(5, true)'); pg.evaluate('() => window.anim.goToAndStop(0, true)')
        b0 = np.asarray(Image.open(io.BytesIO(pg.screenshot(type='png'))).convert('RGB'), float)
        pg.evaluate('() => window.anim.goToAndStop(72, true)')
        c = np.asarray(Image.open(io.BytesIO(pg.screenshot(type='png'))).convert('RGB'), float)
        print(f.split('/')[-1], 'first-load vs frame0: %.3f' % np.abs(a - b0).mean(), ' max %.0f' % np.abs(a - b0).max(), '| frame0 vs 72: %.3f' % np.abs(b0 - c).mean())
    b.close()
