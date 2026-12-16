"""Build in the copied project. Nothing is written to the skill installation."""
from plan import root,shots,frames
import argparse,sys,subprocess
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument('step',choices=['score','proof','render','check','pack','all'])
step=parser.parse_args().step
def run(name,*args):
 subprocess.run([sys.executable,'-B','-X','utf8',str(root/'edit'/name),*args],cwd=root,check=True)
if step in ('proof','render','all'):
 for i,r in enumerate(shots):
  if not (root/'art'/(r['id']+'.png')).is_file():raise FileNotFoundError('Provide art/'+r['id']+'.png')
  if not r['zh'].strip() or not r['en'].strip():raise ValueError('Set titles for shot '+str(i+1))
 if any(shots[0][s]!=shots[-1][s] for s in ('y0','y1','zoom','effect','birds','ink','zh','en')):raise ValueError('Match the opening and reprise settings')
if step in ('score','all'):run('arrange.py')
if step in ('proof','all'):run('render.py','--proof')
if step in ('render','all'):
 import soundfile as sf
 info=sf.info('audio/score.wav')
 if info.frames!=frames[-1]*1600 or info.samplerate!=48000:raise ValueError('Rebuild score to match the timeline')
 run('render.py')
 run('exchange.py')
if step in ('check','all'):run('check.py')
if step in ('pack','all'):run('package.py')
