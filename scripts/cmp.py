import sys, cv2, numpy as np, subprocess
name, js, ts = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')]
out = f'/home/claude/lottie/i4/shots_{name}'
subprocess.run(['python3', '/home/claude/lottie/shots.py', out, js, ','.join(str(t) for t in ts)], cwd='/home/claude/lottie', capture_output=True)
A, B = [], []
for t in ts:
    a = cv2.resize(cv2.imread(f'/home/claude/icons_vid/frames/{name}_{t // 2:04d}.png'), (300, 300), interpolation=cv2.INTER_AREA)
    b = cv2.resize(cv2.imread(f'{out}/f{t:06.1f}.png'), (300, 300), interpolation=cv2.INTER_AREA)
    A.append(a); B.append(b)
rows = []
for k in range(0, len(ts), 6):
    rows += [np.hstack(A[k:k + 6]), np.hstack(B[k:k + 6])]
cv2.imwrite(f'/home/claude/lottie/i4/cmp_{name}.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
