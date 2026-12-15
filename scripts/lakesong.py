"""Prepare a new 600-frame edit on the fixed Hu Shang Qi Feng score."""
from pathlib import Path
import sys, csv, json, hashlib, shutil, argparse, subprocess
home=Path(__file__).resolve().parent
preset=home.parent/'assets'/'lakesong'
ap=argparse.ArgumentParser()
ap.add_argument('--out',type=Path,required=True)
ap.add_argument('--zh',required=True)
ap.add_argument('--en',required=True)
ap.add_argument('--mode', choices=['quick','enhanced','cinema'], default='enhanced')
a=ap.parse_args()
dest=a.out.resolve()
if dest.exists(): raise SystemExit('Choose an unused output folder')
sha='f0fe44fec2870798ba62cda88846ee2f2acb1366bbededaa69979a8d64ab4023'
if hashlib.sha256((preset/'score.wav').read_bytes()).hexdigest()!=sha:raise SystemExit('Incomplete audio preset')
subprocess.run([sys.executable,'-B','-X','utf8',str(home/'start.py'),'--out',str(dest),'--zh',a.zh,'--en',a.en,'--seconds','20','--shots','30','--style','pentatonic','--seed','430219','--mode',a.mode],check=True)
for name in ['score.wav','score.mp3','Drums.wav','Orchestra.wav','Theme.wav','Air.wav','melody.json']:
 shutil.copy2(preset/name,dest/'audio'/name)
for name in ['arrange.py','render.py','scenes.frag']:shutil.copy2(preset/name,dest/'edit'/name)
meta=json.loads((preset/'project.json').read_text('utf8'))
meta.update(motion_mode=a.mode,title=a.zh,english=a.en.upper(),score_sha256=sha)
(dest/'edit'/'project.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
p=dest/'edit'/'shots.tsv'
with p.open(encoding='utf8') as f:rows=list(csv.DictReader(f,delimiter='\t'))
frames=[40,32,32]+[20]*8+[15]*8+[12]*5+[8]*4+[54,70]
assert len(rows)==len(frames)==30 and sum(frames)==600
with p.open('w',encoding='utf8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader()
 for r,n in zip(rows,frames):r['frames']=n;w.writerow(r)
print('Preset ready. Keep the frame counts. Use proof, render, check and pack. No score step is needed.')
