"""render chosen frames of g25 icons and tile them: one row per icon"""
import sys, os, subprocess, cv2, numpy as np
names = sys.argv[1].split(','); ts = [int(x) for x in sys.argv[2].split(',')]; out = sys.argv[3]
rows = []
for n in names:
    d = f'g25/shots/{n}'
    subprocess.run(['python3', 'shots.py', d, f'g25/out/{n}.json', ','.join(map(str, ts))], cwd='/home/claude/lottie', capture_output=True)
    ims = []
    for t in ts:
        im = cv2.imread(f'/home/claude/lottie/{d}/f{t:06.1f}.png')
        ims.append(cv2.resize(im, (200, 200), interpolation=cv2.INTER_AREA))
    rows.append(np.hstack(ims))
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
