"""Build in the copied project. Nothing is written to the skill installation."""
from plan import root,shots,frames,meta
from media import validate_timeline
import argparse,sys,subprocess
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument('step',choices=['pilot','score','proof','render','check','pack','all'])
parser.add_argument('--ids', nargs=2, help='Two distinct dynamic shot IDs for pilot')
args=parser.parse_args()
step=args.step
if step=='pilot' and not args.ids:parser.error('pilot requires --ids ID1 ID2')
if step in ('score','all') and meta.get('score_sha256'):
 raise ValueError('Fixed score project: use proof, render, check and pack separately')
def run(name,*args):
 subprocess.run([sys.executable,'-B','-X','utf8',str(root/'edit'/name),*args],cwd=root,check=True)
if step=='pilot':run('render.py','--pilot',*args.ids)
if step in ('proof','render','check','pack','all'):
 validate_timeline()
 for i,r in enumerate(shots):
  if not r['zh'].strip() or not r['en'].strip():raise ValueError('Set titles for shot '+str(i+1))
 if any(shots[0][s]!=shots[-1][s] for s in ('y0','y1','zoom','effect','birds','ink','zh','en')):raise ValueError('Match the opening and reprise settings')
if step in ('score','all'):run('arrange.py')
if step in ('proof','all'):run('render.py','--proof')
if step in ('render','all'):
 import soundfile as sf
 if meta.get('score_sha256'):
  import hashlib
  if hashlib.sha256(Path('audio/score.wav').read_bytes()).hexdigest()!=meta['score_sha256']:
   raise ValueError('Fixed score mismatch')
 info=sf.info('audio/score.wav')
 if info.frames!=frames[-1]*1600 or info.samplerate!=48000:raise ValueError('Rebuild score to match the timeline')
 run('render.py')
 run('exchange.py')
if step in ('check','all'):run('check.py')
if step in ('pack','all'):run('package.py')
