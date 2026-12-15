"""Run with a NEW output folder. Uses only generated test signals, never personal footage."""
from pathlib import Path
import csv, json, subprocess as sp, sys, zipfile
import numpy as np
from PIL import Image, ImageDraw

home = Path(__file__).resolve().parents[1]
root = Path(sys.argv[1]).resolve()
fixed = '--fixed' in sys.argv
quick = '--quick' in sys.argv
cinema = '--cinema' in sys.argv
py = [sys.executable, '-B', '-X', 'utf8']
build = py + [str(root/'edit/build.py')]
args = ['--out', str(root), '--zh', '动态测试', '--en', 'MOTION']
if quick or cinema:
    args += ['--mode', 'quick' if quick else 'cinema']
if not fixed:
    args += ['--seconds', '8', '--shots', '8']
sp.run(py + [str(home/'scripts'/('lakesong.py' if fixed else 'start.py'))] + args, check=True)
table = root/'edit/shots.tsv'
with table.open(encoding='utf8') as f:
    rows = list(csv.DictReader(f, delimiter='\t'))


def signal(i, k):
    rng = np.random.default_rng(i+82)
    bg = tuple(int(x) for x in rng.integers(18, 136, 3))
    im = Image.new('RGB', (640, 360), bg)
    d = ImageDraw.Draw(im)
    for x, y in rng.integers([0, 0], [640, 360], (130, 2)):
        d.rectangle((x, y, x+5, y+5), fill='#a5c8da')
    d.ellipse((-140, 169, 780, 900), fill=tuple(190-v for v in bg))
    for x in range(15, 640, 23):
        d.rectangle((x, 316, x+8, 324), fill='#0e1e35')
    if i % 2:
        x = 120 + (k*7) % 400
        d.ellipse((x, 196, x+64, 260), fill='#ffeb64')
    else:
        y = round(199+48*np.cos(k*.11))
        d.polygon([(320, y), (370, y+70), (270, y+70)], fill='#f4fbff')
    return im


def make_video(i, count):
    dest = root/'clips'/f'{i:02d}.mp4'
    with sp.Popen(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-s', '640x360', '-pix_fmt',
                   'rgb24', '-framerate', '30', '-i', 'pipe:0', '-c:v', 'libx264',
                   '-pix_fmt', 'yuv420p', str(dest)], stdin=sp.PIPE) as proc:
        for k in range(count):
            proc.stdin.write(signal(i, k).tobytes())
        proc.stdin.close()
        assert proc.wait() == 0


def save():
    with table.open('w', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), delimiter='\t')
        writer.writeheader()
        writer.writerows(rows)


for i, r in enumerate(rows[:-1]):
    n = int(r['frames']) + (int(rows[-1]['frames']) if i == 0 else 0)
    if i and not r['zh']:
        r.update(zh=f'测试 {i}', en=f'TEST {i}')
    if not quick and i == 2:
        folder = root/'frames'/r['id']
        folder.mkdir()
        r.update(media='sequence', in_frame='3')
        for k in range(3, 3+n):
            signal(i, k).save(folder/f'{k:06d}.png')
    elif not quick and (cinema or i < 2):
        make_video(i, n+2)
        r.update(media='video', in_frame='2')
        if not i:
            rows[-1].update(media='video', in_frame='2')
    else:
        signal(i, 0).save(root/'art'/(r['id']+'.png'))
save()
if not quick:
    sp.run(build+['pilot', '--ids', '01', '02'], check=True)
    rows[1]['in_frame'] = '3'
    save()
    short = sp.run(build+['pilot', '--ids', '01', '02'], capture_output=True)
    assert short.returncode and b'short or invalid' in short.stderr
    rows[1]['in_frame'] = '2'
    save()
    sp.run(build+['pilot', '--ids', '01', '02'], check=True)
for step in (['proof','render','check','pack'] if fixed else ['all']):
    sp.run(build+[step], check=True)
report = json.loads((root/'review/motion.json').read_text('utf8'))
assert not report['flagged']
if not quick:
    assert report['counts']['sequence'] == 1
    assert report['shots'][0]['in_frame'] == int(rows[-1]['frames']) + 2
    assert report['shots'][-1]['in_frame'] == 2
    # Verify movement in the actual titled master, including the wrap and trim offsets.
    pixels = sp.check_output(['ffmpeg', '-v', 'error', '-i', str(root/'film.mp4'), '-an',
                              '-vf', 'scale=320:180', '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1'])
    v = np.frombuffer(pixels, 'uint8').reshape(-1,180,320,3)
    assert len(v) == sum(int(r['frames']) for r in rows)
    starts = np.cumsum([0]+[int(r['frames']) for r in rows])
    for i in (0, 1, 2, len(rows)-1):
        for k in (0, int(rows[i]['frames'])//2, int(rows[i]['frames'])-1):
            idx = int(rows[i]['id'])
            t = k + report['shots'][i]['in_frame']
            x = (152+(t*7)%400) if idx%2 else 320
            y = 228 if idx%2 else 244+48*np.cos(t*.11)
            assert v[starts[i]+k, round(y/2), round(x/2), 0] > 190
with zipfile.ZipFile(root/'edit-pack.zip') as z:
    assert z.testzip() is None
    if not quick:
        for name in ['clips/01.mp4','frames/02/000003.png','film.mp4','review/motion.json']:
            assert root.name+'/'+name in z.namelist()
if not quick:
    import cv2 as cv
    sys.path.insert(0, str(root/'edit'))
    from motion import local_change
    a = cv.resize(np.array(signal(1, 0)), (320, 180))
    zoom = cv.getRotationMatrix2D((160, 90), 0, 1.06)
    zoom[:, 2] += [1, -1]
    assert local_change(a, a)[0] == 0
    assert local_change(a, cv.warpAffine(a, zoom, (320, 180)))[0] < .001
    assert local_change(a, cv.resize(np.array(signal(1, 10)), (320, 180)))[0] >= .001
print('PASS', report['mode'], report['counts'])
