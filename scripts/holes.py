"""render on magenta and count magenta pixels enclosed by the icon (holes, dents that cut through)"""
import sys, os, subprocess, cv2, numpy as np
from scipy.ndimage import binary_fill_holes
js, out = sys.argv[1], sys.argv[2]
subprocess.run(['python3', 'shots_m.py', out, js, ','.join(str(i) for i in range(0, 300, 2))], cwd='/home/claude/lottie', capture_output=True)
bad = []
for t in range(0, 300, 2):
    im = cv2.imread(f'/home/claude/lottie/{out}/f{t:06.1f}.png').astype(np.int16)
    bg = (np.abs(im - np.array([255, 0, 255])).max(2) < 60)
    # mostly-transparent pixels: strong magenta tint
    mag = (im[:, :, 0] - im[:, :, 1] > 40) & (im[:, :, 2] - im[:, :, 1] > 40)
    obj = ~mag
    hole = binary_fill_holes(obj) & mag
    n = int(hole.sum())
    if n > 2: bad.append((t, n))
print('frames with holes:', len(bad), bad[:30])
