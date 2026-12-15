from plan import frames,N
from pathlib import Path
import subprocess as sp, json, numpy as np, csv
from scipy import signal
import soundfile as sf
from PIL import Image,ImageFont,ImageDraw
def cmd(*args):return sp.check_output(args)
def video(path):
 info=json.loads(cmd('ffprobe','-v','error','-show_entries','stream=codec_name,codec_type,duration,width,height,r_frame_rate,sample_rate,nb_frames,start_time,color_space:format=duration,bit_rate','-of','json',path))
 s=info['streams'][0]
 assert s['nb_frames']==str(N) and s['r_frame_rate']=='30/1' and s['width']==1920 and s['height']==1080 and abs(float(s['duration'])-N/30)<.001
 v=cmd('ffmpeg','-v','error','-xerror','-i',path,'-an','-vf','scale=320:180:flags=area,format=rgb24','-f','rawvideo','pipe:1')
 v=np.frombuffer(v,np.uint8).reshape(N,180,320,3)
 gaps=np.zeros(N)
 for i in range(N):
  gaps[i]=abs(v[i].astype('f')-v[i-1]).mean()
 cuts=sorted(np.argsort(-gaps)[:len(frames)-2].tolist())
 print(path, len(cuts),'cuts',cuts,'cut range',round(min(gaps[frames[1:-1]]),2),round(max(gaps),2),'largest non-cut',round(max(np.delete(gaps,frames[1:-1])),2),'loop',round(gaps[0],2))
 if cuts!=frames[1:-1]:
  print('Check low-contrast boundaries',sorted(set(frames[1:-1])-set(cuts)))
  assert min(gaps[frames[1:-1]])>2.0, 'Repeated frame or missed cut'
 assert not (np.std(v,axis=(1,2,3))<5).any()
 return info,v,gaps
info,v,gaps=video('film.mp4')
clean,raw,change=video('clean.mp4')
from motion import audit
audit(raw)
assert len(clean['streams'])==1 and abs(float(info['streams'][1]['duration'])-N/30)<.025
assert np.quantile(np.mean(abs(v[:,83:,:,:].astype('f')-raw[:,83:,:,:]),axis=(1,2,3)),.99)<3.25
assert np.min(np.mean(abs(v[:,34:67,103:217].astype('f')-raw[:,34:67,103:217]),axis=(1,2,3)))>1.
board=Image.new('RGB',(320*6,180*((len(frames)+4)//6)))
for i,(s,e) in enumerate(zip(frames,frames[1:])):
 board.paste(Image.fromarray(v[(s+e)//2]),(i%6*320,i//6*180))
board.save('review/contact.jpg',quality=94)
def pcm(path):
 r=cmd('ffmpeg','-v','error','-xerror','-i',path,'-vn','-ac','1','-ar','48000','-f','f32le','pipe:1')
 return np.frombuffer(r,np.float32)[:(N*1600)]
a=pcm('film.mp4');d=pcm('audio/Drums.wav');master=pcm('audio/score.wav')
assert np.isfinite(a).all() and len(a)==len(master)==(N*1600)
corr=signal.correlate(a,master,'full',method='fft')
lag=int(corr.argmax()-len(master)+1)
print('Audio to WAV lag',lag,'samples. Similarity',np.corrcoef(a,master)[0,1])
assert abs(lag)<=24
def attack(x):
 filt=signal.sosfilt(signal.butter(2,[1200,15000],btype='bandpass',fs=48000,output='sos'),x)
 return np.sqrt((filt[:len(filt)//48*48].reshape(-1,48)**2).mean(axis=1))
dr=attack(d);out=attack(a)
hits=[]
for i,f in enumerate(frames[:-1]):
 k=round(f*1000/30)
 # Strongest initial high-frequency transient within a frame around the cut.
 def start(b):
  local=b[max(0,k-25):k+26];at=np.argmax(local)+max(0,k-25)
  return round(at+.5-f*1000/30,2)
 pre=dr[max(0,k-24):k-1] if k else [1.e-5]
 increase=20*np.log10(max(dr[k:k+14])/(np.median(pre)+1e-6))
 hits.append([i+1,f,round(f/30,5),round(gaps[f],3) if f else 'intro',start(dr),start(out),round(increase,1)])
print('Max offsets of drum transients and encoded mix (ms)',max(abs(x[4]) for x in hits),max(abs(x[5]) for x in hits))
print('Weakest drum gain in dB',min(x[-1] for x in hits))
with open('review/sync.csv','w',encoding='utf-8-sig',newline='') as o:
 w=csv.writer(o);w.writerow(['镜号','入点帧','入点秒','切口画面平均绝对差','鼓轨起音区峰值相对切口 毫秒','AAC起音区峰值相对切口 毫秒','鼓起音相对前段增幅 dB']);w.writerows(hits)
Path('review/measurements.json').write_text(json.dumps(dict(movie=info,clean=clean,cuts=frames[1:-1],lag=lag,audioSimilarity=float(np.corrcoef(a,master)[0,1]),loopMeanDifference=float(gaps[0]),allHits=hits),ensure_ascii=False,indent=2),encoding='utf8')
assert min(x[-1] for x in hits)>5., 'Weak or missing attack'
assert max(abs(x[4]) for x in hits)<16.67, 'Drum transient outside half a frame'
print('OK')
