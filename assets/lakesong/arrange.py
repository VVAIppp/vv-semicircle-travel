"""Score generator. All locations are frame numbers, including fractional pickup notes."""
from pathlib import Path
import numpy as np, os, re
import soundfile as sf
from scipy import signal as fx
from scipy.ndimage import maximum_filter1d,uniform_filter1d
os.chdir(Path(__file__).resolve().parents[1])
fps=30
S=48000
fr=1600
from plan import meta,frames,N,shots
if __name__!='__main__': pass
else:
 rng=np.random.default_rng(meta["seed"])
 tau=2*np.pi
 tracks={k:np.zeros((N*fr,2)) for k in ['Drums','Orchestra','Theme','Air']}
 inst={}
 def filt(x,edge,kind='bandpass',order=2):
  return fx.sosfilt(fx.butter(order,edge,kind,fs=S,output='sos'),x,axis=0)
 for path in Path('audio/ensemble').glob('*.flac'):
  kind=path.name[:2]
  nn=re.search('_([A-G])([0-5])_',path.name)
  if nn: note=(int(nn[2])+(1 if kind=='hp' else 2))*12+[0,2,4,5,7,9,11]['CDEFGAB'.index(nn[1])]
  else: note=(49.6 if 'Timpani3' in path.name else 52.5) if kind=='dr' else 60
  y,s=sf.read(path,always_2d=True)
  y=y.mean(axis=-1);y/=abs(y).max()
  lead=np.argmax(abs(y)>.036)
  y=y[max(0,lead-round(s*(.001 if kind in ['dr','hp'] else .006))):int(6*s)]
  inst.setdefault(kind,{})[note]=(y,s)
 def put(bus,f,x,p=0):
  j=round(f*fr);k=min(len(x),N*fr-j);i=max(0,-j)
  if k>i:tracks[bus][j+i:j+k]+=x[i:k,None]*np.sqrt([1-p,1+p])
 def note(k,f,n,d,v,p=0,attack=.004,tail=.14,bus=None):
  bk=inst[k];src=min(bk,key=lambda a:abs(a-n))
  y,s=bk[src];speed=s/S*2**((n-src)/12)
  u=np.arange(int(min((d/30+tail)*S,(len(y)-1)/speed)))
  z=np.interp(u*speed,np.arange(len(y)),y);u=u/S
  z*=.16/(.027+(np.mean(z[:S//3]**2))**.5)
  z*=np.minimum(1,u/attack)*np.minimum(1,(u[-1]-u)/tail)**1.55
  put(bus or ('Drums' if k in ['dr','go','cy'] else 'Theme' if k in ['fl','ft','hp'] else 'Orchestra'),f,z*v,p)
 def mallet(f,n,g,p=0):
  u=np.arange(S*2)/S;h=440*2**((n-69)/12)
  y=sum(a*np.sin(tau*h*ratio*u)*np.exp(-u/b) for ratio,a,b in [(1,1,.225),(2.002,.32,.122),(3.01,.09,.10),(4.016,.16,.06),(5.44,.13,.042),(7.88,.045,.058)])
  put('Theme',f,y*np.minimum(u/.0025,1)*g*.23,p)
  note('hp',f,n,14,g*.56,-p*.55,.001,.49)
 def hit(f,amp,fund,style,pan):
  u=np.arange(int(S*.94))/S;g=style=='big';sn=style=='rim'
  tone=np.sin(tau*(fund*u+(1.9 if g else 1.02)*(1-np.exp(-u*51))))
  body=tone*np.exp(-u*(8 if g else 15))
  body+=.41*np.sin(tau*(fund*1.535*u+.61*(1-np.exp(-u*62))))*np.exp(-u*19)
  body+=.21*np.sin(tau*(fund*2.12*u+.8*(1-np.exp(-u*67))))*np.exp(-u*32)
  slap=filt(rng.standard_normal(len(u)),[490,6700])*.59*np.exp(-u*92)
  if sn:
   slap+=filt(rng.standard_normal(len(u)),[730,6950])*.28*np.exp(-u*26)
  hit=np.tanh(.95*body+slap)*np.minimum(1,u/.0006)
  put('Drums',f,amp*hit,pan)
  note('dr',f,39 if g else 48 if sn else 45,6,amp*.68,pan,.00055,.22)
 def wash(f,d,g,p):
  t=np.arange(round(d*fr))/S
  noise=filt(rng.normal(size=len(t)),[300,7600])
  env=np.sin(t/t[-1]*np.pi/2)**4*np.minimum(1,(t[-1]-t)*25)
  put('Air',f-d,noise*env*g,p)
 def hat(f,g,p):
  t=np.arange(int(.16*S))/S
  put('Drums',f,filt(rng.normal(size=len(t)),[5900,13300])*np.exp(-t*41)*np.minimum(1,t*1000)*g,p)

 # Original motif, varying by destination, editable in the local project.
 import subprocess,json
 M=len(shots)
 stop=frames[-3]/30;last=frames[-2]/30;breaklen=last-stop
 tonic=int(meta['key'])
 pent=meta['style']=='pentatonic'
 deg=[0,2,4,7,9] if pent else [0,2,4,5,7,9,11]
 def pitch(j):return tonic+12*(j//len(deg))+deg[j%len(deg)]
 count=M-2
 # A-D-E opening, then a falling answer on F# E D A. All pitches on D E F# A B.
 lead=meta['melody']
 assert len(lead)==count and all((n-tonic)%12 in deg for n in lead)
 Path('audio/melody.json').write_text(json.dumps(lead),'utf8')
 # Harmonic changes follow phrases rather than every drum hit.
 # D, Bm, open fifths. Grouped 4+4 / 4+4 / 5+4, last phrase accelerates.
 starts=[0,1,2,3,7,11,15,19,24,count,count+1,M]
 progression=[0,1,3,0,1,0,3,1,3,1,0]
 chords=[(-24,[0,4,7,14]),(-27,[-3,0,4,7]),(-32,[-8,-3,4,7]),(-29,[-5,2,7,9])]
 group=[]
 for pos,j in enumerate(starts[:-1]):
  i=progression[pos]
  bass,ns=chords[i];bass+=tonic
  notes=[tonic+n for n in ns]
  group.extend([(bass,notes)]*(starts[pos+1]-j))
  f=frames[j];d=frames[starts[pos+1]]-f
  lvl=.165+.056*j if j<3 else .14 if j==count else .57 if j==M-1 else .36+.18*j/count
  note('vc',f,bass,d,lvl*1.2,.17,.036,.28)
  note('vc',f,bass+12,d,lvl*.57,.35,.039,.23)
  note('hr',f,bass+12,d,lvl*(.37 if pent else .78),-.32,.064,.3)
  for k,n in enumerate(notes):note('vn',f-.38,n,d,lvl*[.48,.42,.53,.33][k],[-.55,.42,-.24,.08][k],.065,.29)
  if j!=0:wash(f,min(24,d*.78),.064 if j==M-1 else .042,.27)
  if j in (3,M-1) or (pos%3==1 and j<count):
   note('cy',f,58,14,.135 if j<M-1 else .24,.35,.002,.87)
   if j>=3:note('go',f,54,12,.14,.08,.001,1.0)
 for i,f in enumerate(frames[:-1]):
  d=frames[i+1]-f;major=i in starts
  bass,ns=group[i]
  amp=.45 if i==0 else .63 if i<3 else .52 if i==count else 1.08 if i==M-1 else .95 if major else .78
  kind='big' if major else 'rim' if i%3==1 else 'tom'
  base=440.*2**((bass+7-69)/12)
  hit(f,amp,base if major else base*([1.5,2.,2.25,1.75][i%4]),kind,0 if major else (-1)**i*.13)
  if i in [1,3,7,11,15,19]:
   # Short pentatonic pickup into the flute line.
   grace={1:71,3:76,7:69,11:71,15:81,19:69}[i]
   note('ft',f-2.28,grace,1.8,.25,-.11,.003,.039)
  if i<count:
   n=lead[i];g=.68 if i<3 else .79
   mallet(f,n,g*.81,(-1)**i*.23)
   note('fl' if d>=15 else 'ft',f-.19,n,d*.56,g*(.96 if d>=15 else .8),-.07,.003,.16 if d>=15 else .087)
   if i<3:
    for step in range(3):mallet(f+d*(step+1)/4,ns[step],.32,.39*(-1)**step)
   else:
    note('sp',f-.35,n-12,d*.42,.43,.24,.003,.085)
    note('sp',f+d*.5-.24,ns[(i+1)%4],d*.28,.34,-.32,.002,.073)
    hat(f+d*.5,.054,(-1)**i*.49)
    if d>=12:mallet(f+d*.5,ns[2],.32,-.43)
    if i+1 in starts and i<count-1:hit(f+d*.77,.31,148,'tom',.29)
   if major:note('hr',f-.55,n-12,d*.66,.26 if pent else .42,.1,.029,.11)
 # Two pentatonic plucked-string ripples, rising from opposite sides of the ensemble.
 def string(f,n,amp,pan,bend):
  u=np.arange(int(S*1.21))/S
  freq=440.*2**((n-69)/12)
  phase0=tau*freq*np.cumsum(2**((bend*(1-np.exp(-u*10))*np.exp(-u*4)+.038*np.sin(32*u))/12))/S
  timbre=sum((np.sin(k*phase0*(1+.000081*k*k)) * np.sin(k*.74)/k * np.exp(-u*(3.5+1.42*k))) for k in range(1,12))
  put('Theme',f,amp*timbre*(1-np.exp(-u*850)),pan)
 for bar in (0,1,2):
  f=frames[bar]; d=frames[bar+1]-f
  for pos,offset in enumerate([[0,2,3,4,3],[2,3,4,5,3],[1,2,3,4,6]][bar]):
   string(f+d*[0,.25,.46,.51,.75][pos],pitch(offset),.15 if pos!=3 else .092,(-1)**bar*.28,1.23 if pos==0 else 0)
 for mark in [3,11,19,M-1]:
  for k in range(7):
   string(frames[mark]-(7-k)*.98,pitch(k-2),.068+.009*k,(k-3)*.19,0)
 # Chamber drum and wood answers alternate between left and right.
 for i in range(3,count):
  f=frames[i];d=frames[i+1]-f
  u=np.arange(int(.11*S))/S
  y=sum(v*np.sin(tau*frq*u)*np.exp(-u*g) for frq,v,g in [(710,1.,49),(962,.66,71),(1703,.49,87),(2611,.34,95)])
  put('Drums',f,y*.086*np.minimum(1,u/.0004),(-1)**i*.32)
  if i in (4,8,12,16,20,22):
   string(f+d*.48,lead[i]-12,.116,(-1)**(i//2)*.3,1.16)
 # The breath over the pillars leaves space between two notes.
 f=frames[-3];d=frames[-2]-f
 for p,j in [(0,3),(.48,2),(.58,1),(.71,0),(.87,-2)]:
  n=pitch(j)+12
  note('fl' if p==0 else 'ft',f+d*p,n,d*(.26 if not p else .091),.38,-.13,.002,.23)
  mallet(f+d*p,n,.38,.32)
 f=frames[-2];d=N-f
 for j,n in enumerate([-24,-17,-12,-8,-5,0,4,7,12]):
  mallet(f+min(2.7,d/19)*j,tonic+n,.48-.021*j,.6*np.sin(j*1.3))
 note('fl',f,tonic+12,d*.55,.63,-.08,.008,.38)
 for p,k,v in [(0,5,.17),(.36,3,.14),(.51,2,.11),(.65,0,.14)]:
  string(f+d*p,pitch(k),v,-.25,1.05 if not p else 0)
 note('vn',f,tonic+12,d*.66,.39,-.25,.065,.33)
 # Short room for percussion, wide hall decay on the theme, dynamic dip before the coda.
 time=np.arange(N*fr)/S
 for group,y in tracks.items():
  for c in range(2):
   u=np.arange(S*2)/S;w=2.95 if group!='Drums' else 5.65
   h=filt(rng.normal(size=len(u)),[150,5700])*np.exp(-w*u)
   h[:1250+c*197]=0;h/=np.linalg.norm(h)
   y[:,c]+=fx.fftconvolve(y[:,c],h)[:len(y)]*dict(Theme=.38,Orchestra=.24,Drums=.145,Air=.15)[group]
  if group in ('Orchestra','Drums'):
   y*=np.interp(time,[stop+.02,stop+breaklen*.24,last-.045,last],[1,.19,.19,1])[:,None]
  y*=np.minimum(1,(N/30-time)/min(1.17,(N/30-last)*.63))[:,None]**1.6
  y[:47]*=np.linspace(0,1,47)[:,None]
  if group=='Drums':
   y += filt(y,[1700,4800])*.14
  if group=='Air': y*=.73
  if group=='Orchestra': y*=.79
  sf.write('audio/'+group+'.wav',y*.38,S,subtype='PCM_24')
 mix=filt(sum(tracks.values()),29,'highpass')
 pk=uniform_filter1d(maximum_filter1d(abs(mix).max(axis=1),size=12000),size=4400)
 mix*=.86/np.maximum(.91,pk[:,None])**.42
 mix=np.tanh(mix*.78)
 mix*=.82/abs(mix).max()
 sf.write('audio/score.wav',mix,S,subtype='PCM_24')
 print('Seconds, samples, peak, integrated rms',len(mix)/S,len(mix),20*np.log10(abs(mix).max()),20*np.log10((mix**2).mean()**.5))


 subprocess.run(['ffmpeg','-y','-v','error','-i','audio/score.wav','-b:a','192k','audio/score.mp3'],check=True)
