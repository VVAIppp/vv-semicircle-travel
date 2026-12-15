"""Set up a self-contained production folder without touching older edits."""
import argparse, hashlib, json, csv, shutil, sys
from pathlib import Path
from importlib.util import find_spec

def spans(seconds,count):
    goal=round(seconds*30)
    if not 8<=seconds<=90 or not 8<=count<=90:
        raise ValueError('Starter preset requires 8–90 seconds and 8–90 cuts including the reprise')
    mid=count-5
    first=round(9*mid/31)
    second=round(10*mid/31)
    last=mid-first-second
    weights=[36,30,30]+[16]*first+[12]*second+[8]*last+[60,84]
    ends=[round(sum(weights[:i])*goal/sum(weights)) for i in range(1,count+1)]
    spans=[b-a for a,b in zip([0]+ends,ends)]
    if min(spans)<5: raise ValueError('Too many shots. Allow at least five frames per image.')
    assert sum(spans)==goal
    return spans

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--zh',required=True)
    ap.add_argument('--en',required=True)
    ap.add_argument('--mode', choices=['quick','enhanced','cinema'], default='enhanced')
    ap.add_argument('--seconds',type=float,default=20)
    ap.add_argument('--shots',type=int)
    ap.add_argument('--style',choices=['pentatonic','cinematic'],default='pentatonic')
    ap.add_argument('--seed',type=int)
    a=ap.parse_args()
    missing=[n for n in ['numpy','PIL','moderngl','scipy','soundfile'] if not find_spec(n)]
    missing+=[n for n in ['ffmpeg','ffprobe'] if not shutil.which(n)]
    if missing:sys.exit('Install dependencies first: '+str(missing))
    lengths=spans(a.seconds,a.shots or min(60,max(12,round(a.seconds*1.8))))
    root=a.out.resolve()
    if root.exists():sys.exit('Choose a fresh output directory. Already exists: '+str(root))
    pack=Path(__file__).resolve().parents[1]/'assets'
    seed=a.seed if a.seed is not None else int(hashlib.sha256((a.zh+'|'+a.en).encode()).hexdigest()[:7],16)
    root.mkdir(parents=True)
    for d in ('art','clips','frames','labels','review','audio'): (root/d).mkdir()
    shutil.copytree(pack/'engine',root/'edit',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    shutil.copytree(pack/'ensemble',root/'audio'/'ensemble')
    meta={'motion_mode':a.mode,'title':a.zh,'english':a.en.upper(),'style':a.style,'seed':seed,'melody':[], 'key':60+seed%6}
    (root/'edit/project.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
    with (root/'edit/shots.tsv').open('w',encoding='utf8',newline='') as out:
        w=csv.writer(out,delimiter='\t')
        w.writerow(['id','zh','en','y0','y1','zoom','ink','effect','frames','role','birds','media','in_frame'])
        for i,n in enumerate(lengths):
            main=i in (0,len(lengths)-1)
            hold=i==len(lengths)-2
            name='00' if main else f'{i:02d}'
            w.writerow([name,a.zh if main else '这里是' if hold else '',a.en.upper() if main else 'THIS IS' if hold else '',.47,.47,1.03,'w','mist' if main or hold else 'still',n,'hero' if main else 'hold' if hold else 'detail','0','auto',0])
    (root/'sources.md').write_text('# '+a.zh+' · 素材记录\n\n|镜号|内容|类型|出处、作者、许可或生成方式|\n|---|---|---|---|\n','utf8')
    print(root,len(lengths),'shots,',sum(lengths),'frames. Fill edit/shots.tsv and clips/<id>.mp4, frames/<id>/ or art/<id>.png.')
if __name__=='__main__':main()
