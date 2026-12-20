import sys, json, os
from playwright.sync_api import sync_playwright
jobs = json.load(open(sys.argv[1]))   # [[json_rel_path, frame, out_png], ...]
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    pg = b.new_page(viewport={'width': 512, 'height': 512})
    for f, t, out in jobs:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        pg.goto(f'http://127.0.0.1:8766/transp.html?f={f}')
        pg.wait_for_function('() => window.ready === true', timeout=30000)
        pg.evaluate(f'() => window.anim.goToAndStop({t}, true)')
        pg.screenshot(path=out, omit_background=True)
    b.close()
print('ok', len(jobs))
