from plan import root,shots
from zipfile import ZipFile,ZIP_STORED,ZIP_DEFLATED
from pathlib import Path
files=['clean.mp4','timeline.xml','sources.md','edit/titles.srt','edit/beat-map.csv','review/contact.jpg','review/sync.csv','review/measurements.json']
files+=['labels/%02d.png'%i for i in range(len(shots))]
files+=list(set('art/'+r['id']+'.png' for r in shots))
files+=[f.as_posix() for folder in ('audio','audio/ensemble','edit') for f in Path(folder).iterdir() if f.is_file() and f.suffix in ('.py','.json','.frag','.wav','.flac','.mp3','.tsv')]
assert all(Path(p).is_file() for p in files)
with ZipFile('edit-pack.zip','w') as archive:
 for p in sorted(set(files)):
  archive.write(p,root.name+'/'+p,compress_type=ZIP_STORED if Path(p).suffix in ['.mp4','.png','.flac','.mp3','.jpg'] else ZIP_DEFLATED)
with ZipFile('edit-pack.zip') as archive:
 assert archive.testzip() is None
 print(len(archive.namelist()),'items, CRC OK')
