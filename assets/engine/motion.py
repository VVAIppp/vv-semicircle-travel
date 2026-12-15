"""Screen clean frames for local change after global camera compensation."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from media import mode, sources
from plan import frames


def local_change(a, b):
    import cv2 as cv
    gray = [cv.cvtColor(x, cv.COLOR_RGB2GRAY) for x in (a, b)]
    ref, cur = [cv.GaussianBlur(x, (5, 5), 1) for x in gray]
    points = cv.goodFeaturesToTrack(ref, 300, .01, 6)
    transform = None
    if points is not None and len(points) >= 6:
        moved, ok, _ = cv.calcOpticalFlowPyrLK(ref, cur, points, None, winSize=(17, 17), maxLevel=2)
        valid = ok.ravel() == 1
        if valid.sum() >= 6:
            matrix, mask = cv.estimateAffinePartial2D(points[valid], moved[valid],
                                                      ransacReprojThreshold=1.25)
            if matrix is not None and mask.sum() >= max(5, .45*valid.sum()):
                transform = matrix
    h, w = ref.shape
    if transform is None:
        transform = np.eye(2, 3)
        aligned = False
    else:
        aligned = True
    flags = cv.INTER_LINEAR | cv.WARP_INVERSE_MAP
    warped = cv.warpAffine(cur, transform, (w, h), flags=flags)
    valid = cv.warpAffine(np.full_like(cur, 255), transform, (w, h), flags=flags) == 255
    if valid.mean() < .55:
        return 0., False
    diff = warped.astype('float32') - ref
    residual = np.abs(diff - np.median(diff[valid]))
    hot = ((residual > 15) & valid).astype('uint8')
    hot = cv.morphologyEx(hot, cv.MORPH_OPEN, np.ones((3, 3), 'uint8'))
    return float(hot.mean()), aligned


def audit(raw):
    board = Image.new('RGB', (960, 180*len(sources)))
    rows, flagged = [], []
    for i, src in enumerate(sources):
        shot = raw[frames[i]:frames[i+1]]
        for col, k in enumerate((0, len(shot)//2, len(shot)-1)):
            board.paste(Image.fromarray(shot[k]), (320*col, 180*i))
        row = dict(shot=i+1, id=src.key, media=src.kind, source=src.path.as_posix(),
                   in_frame=src.start, frames=src.count, status='still_source')
        if src.dynamic:
            pairs = [local_change(shot[0], shot[k]) for k in
                     np.linspace(1, len(shot)-1, min(12, len(shot)-1), dtype=int)]
            peak = max(p[0] for p in pairs)
            ratio = sum(p[1] for p in pairs)/len(pairs)
            status = 'review_alignment' if ratio < .5 else 'local_change'
            if peak < .001:
                status = 'weak_or_static'
                flagged.append(i+1)
            row.update(peak_changed_fraction=round(peak, 6), aligned_fraction=round(ratio, 3),
                       status=status)
        rows.append(row)
    board.save('review/motion.jpg', quality=94)
    counts = {kind: sum(s.kind == kind for s in sources) for kind in ('video', 'sequence', 'image')}
    report = dict(mode=mode, counts=counts, flagged=flagged, shots=rows,
                  note='Screening only. Inspect action, alignment and continuity at playback speed.')
    Path('review/motion.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), 'utf8')
    print('Motion sources:', counts, 'weak/static:', flagged)
    if flagged and mode != 'quick':
        raise ValueError('Weak motion, inspect review/motion.jpg and motion.json: ' + str(flagged))
