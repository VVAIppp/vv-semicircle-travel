"""Local sources only. One decoded RGB frame serves both outputs."""
from pathlib import Path
from subprocess import Popen, PIPE
from plan import shots, lengths, meta

mode = meta.get('motion_mode', 'quick')
if mode not in ('quick', 'enhanced', 'cinema'):
    raise ValueError('Unknown motion_mode: ' + str(mode))


class Source:
    def __init__(self, index, row):
        self.index = index
        self.count = lengths[index]
        self.key = row['id']
        options = {
            'video': Path('clips', self.key + '.mp4'),
            'sequence': Path('frames', self.key),
            'image': Path('art', self.key + '.png'),
        }
        kind = row.get('media') or 'auto'
        if kind == 'auto':
            kind = next((k for k in options if options[k].exists()), 'image')
        if kind not in options:
            raise ValueError(f'Shot {index+1}: invalid media {kind}')
        self.kind = kind
        self.path = options[kind]
        self.dynamic = kind != 'image'
        self.start = int(row.get('in_frame') or 0)
        if self.start < 0 or (not self.dynamic and self.start):
            raise ValueError(f'Shot {index+1}: invalid in_frame')
        # Play the last shot first in source time so the wrap is contiguous.
        if index == 0 and self.dynamic:
            self.start += lengths[-1]

    def files(self):
        if self.kind == 'sequence':
            return [self.path / f'{i:06d}.png' for i in range(self.start, self.start+self.count)]
        return [self.path]

    def validate(self):
        for f in self.files():
            if not f.is_file():
                raise FileNotFoundError(f'Shot {self.index+1}: provide {f}')

    def decode(self):
        self.validate()
        args = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-protocol_whitelist', 'file']
        if self.kind == 'sequence':
            args += ['-f', 'image2', '-framerate', '30', '-start_number', str(self.start),
                     '-start_number_range', '1', '-i', str(self.path / '%06d.png')]
            filters = []
        else:
            args += ['-f', 'mov', '-i', str(self.path)]
            filters = ['setpts=PTS-STARTPTS', 'fps=30', f'trim=start_frame={self.start}', 'setpts=PTS-STARTPTS']
        filters += ['scale=1920:1080:force_original_aspect_ratio=increase', 'crop=1920:1080', 'setsar=1']
        args += ['-map', '0:v:0', '-an', '-sn', '-dn', '-vf', ','.join(filters),
                 '-frames:v', str(self.count), '-fps_mode', 'passthrough',
                 '-pix_fmt', 'rgb24', '-f', 'rawvideo', 'pipe:1']
        size = 1920*1080*3
        with Popen(args, stdout=PIPE) as proc:
            try:
                for k in range(self.count):
                    rgb = proc.stdout.read(size)
                    if len(rgb) != size:
                        raise ValueError(f'{self.path}: short or invalid at 30 fps frame {self.start+k}, '
                                         f'need frames [{self.start}, {self.start+self.count})')
                    if k == self.count-1 and proc.wait():
                        raise RuntimeError(f'FFmpeg failed for {self.path}')
                    yield rgb
            finally:
                if proc.poll() is None:
                    proc.kill()


sources = [Source(i, r) for i, r in enumerate(shots)]


def validate_timeline():
    for src in sources:
        src.validate()
    if sources[0].kind != sources[-1].kind or sources[0].start != (
        sources[-1].start + (lengths[-1] if sources[0].dynamic else 0)
    ):
        raise ValueError('Use the same media and in_frame for the opening and reprise')
    if mode == 'cinema' and any(not s.dynamic for s in sources):
        raise ValueError('cinema needs a clip or PNG sequence for every shot')
    if mode == 'enhanced' and len({s.key for s in sources if s.dynamic}) < 2:
        raise ValueError('enhanced needs at least two distinct motion IDs. For stills choose quick explicitly.')
