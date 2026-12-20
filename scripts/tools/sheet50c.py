import sys, io, json
from playwright.sync_api import sync_playwright
from PIL import Image
sys.path.insert(0, '/home/claude/lot25')
names = sys.argv[1].split(','); d = sys.argv[2]; frames = [int(x) for x in sys.argv[3].split(',')]; bg = sys.argv[4]; out = sys.argv[5]
cell = int(sys.argv[6]) if len(sys.argv) > 6 else 160; cols = 10
rows = (len(names) + cols - 1) // cols
sheets = {t: Image.new('RGB', (cell * cols, cell * rows), bg) for t in frames}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    pg = b.new_page(viewport={'width': 512, 'height': 512})
    for k, n in enumerate(names):
        pg.goto(f'http://127.0.0.1:8766/preview.html?f={d}/{n}.json')
        pg.evaluate(f"() => document.body.style.background = '{bg}'")
        pg.wait_for_function('() => window.ready === true', timeout=30000)
        for t in frames:
            pg.evaluate(f'() => window.anim.goToAndStop({t}, true)')
            im = Image.open(io.BytesIO(pg.screenshot(type='jpeg', quality=95))).convert('RGB').resize((cell, cell), Image.LANCZOS)
            sheets[t].paste(im, ((k % cols) * cell, (k // cols) * cell))
    b.close()
for t, s in sheets.items(): s.save(out.replace('.jpg', f'_{t:02d}.jpg'), quality=90)
print('ok')
