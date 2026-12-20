import sys, subprocess, cv2, numpy as np
name = sys.argv[1]
fr_dir = f'i4/full_{name}'
subprocess.run(['python3', 'shots.py', fr_dir, f'i4/{name}.json', ','.join(str(i) for i in range(300))], cwd='/home/claude/lottie', capture_output=True)
W = 512
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{2 * W + 8}x{W}', '-r', '60', '-i', '-',
       '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f'/home/claude/lottie/review_i4/{name}_3d_vs_lottie.mp4']
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
sep = np.full((W, 8, 3), 255, np.uint8)
for loop in range(2):
    for t in range(300):
        b = cv2.imread(f'/home/claude/lottie/{fr_dir}/f{t:06.1f}.png')
        a = cv2.resize(cv2.imread(f'/home/claude/icons_vid/frames/{name}_{t // 2:04d}.png'), (W, W), interpolation=cv2.INTER_AREA)
        p.stdin.write(np.hstack([a, sep, b]).tobytes())
p.stdin.close(); p.wait()
print(name, 'ok')
