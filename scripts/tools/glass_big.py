import sys, io
from playwright.sync_api import sync_playwright
from PIL import Image
specs = [s.split(':') for s in sys.argv[1].split(',')]; out = sys.argv[2]; bg = sys.argv[3] if len(sys.argv) > 3 else '#f1f1f1'
ims = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    pg = b.new_page(viewport={'width': 512, 'height': 512})
    for f, t in specs:
        pg.goto(f'http://127.0.0.1:8766/preview.html?f={f}')
        pg.evaluate(f"() => document.body.style.background = '{bg}'")
        pg.wait_for_function('() => window.ready === true', timeout=20000)
        pg.evaluate(f'() => window.anim.goToAndStop({t}, true)')
        ims.append(Image.open(io.BytesIO(pg.screenshot(type='png'))).convert('RGB'))
    b.close()
W = Image.new('RGB', (512 * len(ims), 512)); [W.paste(im, (512 * k, 0)) for k, im in enumerate(ims)]
W.save(out, quality=92); print(out)
