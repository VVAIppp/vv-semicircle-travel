from plan import root,shots
from media import mode,sources
import json
from zipfile import ZipFile,ZIP_STORED,ZIP_DEFLATED
from pathlib import Path
report=json.loads(Path('review/motion.json').read_text('utf8'))
if report['mode']!=mode or (mode!='quick' and report['flagged']):
 raise ValueError('Resolve motion findings and rerun check before pack')
files=['film.mp4','review/motion.jpg','review/motion.json','clean.mp4','timeline.xml','sources.md','edit/titles.srt','edit/beat-map.csv','review/contact.jpg','review/sync.csv','review/measurements.json']
files+=['labels/%02d.png'%i for i in range(len(shots))]
files += [p.as_posix() for src in sources for p in src.files()]
files+=[f.as_posix() for folder in ('audio','audio/ensemble','edit') for f in Path(folder).iterdir() if f.is_file() and f.suffix in ('.py','.json','.frag','.wav','.flac','.mp3','.tsv')]
assert all(Path(p).is_file() for p in files)
with ZipFile('edit-pack.zip','w') as archive:
 for p in sorted(set(files)):
  archive.write(p,root.name+'/'+p,compress_type=ZIP_STORED if Path(p).suffix in ['.mp4','.png','.flac','.mp3','.jpg'] else ZIP_DEFLATED)
with ZipFile('edit-pack.zip') as archive:
 assert archive.testzip() is None
 print(len(archive.namelist()),'items, CRC OK')
