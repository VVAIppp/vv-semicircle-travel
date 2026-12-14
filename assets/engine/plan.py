from pathlib import Path
import os, json, csv, re
from itertools import accumulate
root=Path(__file__).resolve().parents[1]
os.chdir(root)
meta=json.loads(Path('edit/project.json').read_text('utf-8-sig'))
shots=list(csv.DictReader(Path('edit/shots.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
if len(shots)<8:raise ValueError('Expected at least eight rows')
lengths=[int(r['frames']) for r in shots]
if min(lengths)<5:raise ValueError('Each shot must have at least five frames')
frames=[0,*accumulate(lengths)]
N=frames[-1]
for i,r in enumerate(shots):
 if not re.fullmatch(r'[a-zA-Z0-9_-]+',r['id']):raise ValueError('Bad image id at row '+str(i+1))
 if r['role'] not in ('hero','hold','detail'):raise ValueError('Check role')
 if r['ink'] not in ('w','d') or r['birds'] not in ('0','1'):raise ValueError('Check ink and birds')
 if not 0.05<float(r['y0'])<.94 or not .32<float(r['y1'])<.8 or not 1<=float(r['zoom'])<=2.5:raise ValueError('Check y0/y1/zoom for '+r['id'])
if shots[0]['id']!=shots[-1]['id'] or shots[0]['role']!='hero' or shots[-1]['role']!='hero':raise ValueError('Reprise must use the opening hero id and role')
