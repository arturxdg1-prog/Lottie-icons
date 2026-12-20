import sys, os, json
from playwright.sync_api import sync_playwright
names = sys.argv[1].split(',')
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    pg = b.new_page(viewport={'width': 512, 'height': 512})
    for n in names:
        out = f'/home/claude/lottie/g25/frames/{n}'; os.makedirs(out, exist_ok=True)
        pg.goto(f'http://127.0.0.1:8766/preview.html?f=g25/out/{n}.json')
        pg.wait_for_function('() => window.ready === true', timeout=20000)
        for t in range(73):
            pg.evaluate(f'() => window.anim.goToAndStop({t}, true)')
            pg.screenshot(path=f'{out}/{t:03d}.jpg', type='jpeg', quality=92)
    b.close()
