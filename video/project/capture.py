import sys, os, json
from playwright.sync_api import sync_playwright
lang, W, H, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
times = json.loads(sys.argv[5]) if len(sys.argv) > 5 else None   # list of seconds, else all frames at fps
fps = int(os.environ.get('FPS', '30'))
os.makedirs(out, exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8766/video/{os.environ.get("PAGE", "stage")}.html?lang={lang}&w={W}&h={H}')
    pg.wait_for_function('() => window.ready === true', timeout=60000)
    pg.evaluate('() => document.fonts.ready')
    end = pg.evaluate('() => window.END')
    json.dump({'events': pg.evaluate('() => window.EVENTS || []'), 'wave': pg.evaluate('() => window.WAVE || 0'), 'end': end, 'missed': pg.evaluate('() => window.MISSED || []')}, open(out + '_events.json', 'w'))
    if times is None:
        times = [k / fps for k in range(int(round(end * fps)) + 1)]
        names = [f'{out}/{k:04d}.jpg' for k in range(len(times))]
    else:
        names = [f'{out}/t{t:05.2f}.jpg' for t in times]
    for t, nm in zip(times, names):
        pg.evaluate(f'() => window.render({t})')
        pg.screenshot(path=nm, type='jpeg', quality=92)
    print('frames', len(times), 'errors', errs[:3])
    b.close()
