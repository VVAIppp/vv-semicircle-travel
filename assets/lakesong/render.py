"""Run with --proof for a contact sheet, or without options for both H.264 masters."""
import os,csv,subprocess,sys,json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import moderngl as gl
from flight import Birds
from media import sources
from plan import frames,shots,meta,root,N
w,h=1920,1080
modes='harbour motes sunset diving wind bridge mist steam spray salt glow shine coast flurry aurora shallows burst rock still rain river wheel clouds'.split()
def stamp(f):
 ms=round(f*1000/30)
 return f"00:{ms//60000:02d}:{ms//1000%60:02d},{ms%1000:03d}"
def timeline():
 with open('edit/titles.srt','w',encoding='utf-8-sig') as out,open('edit/beat-map.csv','w',encoding='utf-8-sig',newline='') as b:
  tab=csv.writer(b);tab.writerow(['镜号','入点帧','出点帧（不含）','入点秒','鼓声音频采样点','时长帧','中文','English','文件','动效','源入点帧'])
  for i,(s,e,r) in enumerate(zip(frames,frames[1:],shots)):
   out.write(f"{i+1}\n{stamp(s)} --> {stamp(e)}\n{r['zh']}\n{r['en']}\n\n")
   tab.writerow([i+1,s,e,f'{s/30:.6f}',s*1600,e-s,r['zh'],r['en'],sources[i].path.as_posix(),'source' if sources[i].dynamic else r['effect'],sources[i].start])
def face(n,sz,axes):
 font=meta.get('cn_font' if n.startswith('Noto') else 'en_font') or str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/n)
 a=ImageFont.truetype(font,sz)
 try:a.set_variation_by_axes(axes)
 except (OSError,ValueError):pass
 return a
def words(r):
 main=r['role']=='hero';ending=r['role']=='hold';dark=r['ink']=='d'
 # Layout against the same optical centres for each cut.
 sz=min(148 if main else 79 if ending else 70, int(1440/max(1,len(r['zh']))))
 if not r['zh'].strip() or not r['en'].strip():raise ValueError('Complete both titles for '+r['id'])
 scale=2
 cn=face('NotoSerifSC-VF.ttf',sz*scale,[610 if main else 565])
 en=face('bahnschrift.ttf',min(39 if main else 35,int(1940/max(1,len(r['en']))))*scale,[530,77])
 mask=Image.new('L',(w*scale,480*scale))
 dr=ImageDraw.Draw(mask)
 def line(f,text,mid,track,cn):
  dist=track*scale
  advances=[f.getlength(c) if not (cn and c=='·') else 71*scale for c in text]
  x=(w*scale-sum(advances)-dist*(len(text)-1))/2
  if x<.04*w*scale:raise ValueError("Shorten title: "+text)
  ref=f.getbbox('山水' if cn else 'M')
  y=mid*scale-(ref[1]+ref[3])/2
  for c,u in zip(text,advances):
   if c=='·':
    b=x+u/2;v=mid*scale+.7*scale;radius=(4.4 if cn else 2.65)*scale
    dr.ellipse((b-radius,v-radius,b+radius,v+radius),fill=255)
   else:dr.text((round(x),round(y)),c,font=f,fill=255)
   x+=u+dist
 line(cn,r['zh'].replace(' ',''),267 if main else 287,19 if main else 6 if ending else 2.5,True)
 line(en,r['en'],373 if main else 375,5 if main else 2.65,False)
 mask=mask.resize((w,480),Image.Resampling.LANCZOS)
 sh=mask.filter(ImageFilter.GaussianBlur(5.0)).point(lambda u:round(u*(.26 if dark else .6)))
 result=Image.new('RGBA',(w,h));result.paste((255,251,240,255) if dark else (6,12,15,255),(0,3,w,483),sh)
 overlay=Image.new('RGBA',(w,h))
 overlay.paste((17,31,38,255) if dark else (255,253,244,255),(0,0,w,480),mask)
 return Image.alpha_composite(result,overlay)
class Film:
 def __init__(self):
  ctx=self.ctx=gl.create_standalone_context(require=330)
  print('Renderer',ctx.info['GL_RENDERER'],flush=True)
  self.ms=ctx.framebuffer(ctx.renderbuffer((w,h),4,samples=4),ctx.depth_renderbuffer((w,h),samples=4))
  self.fbo=ctx.simple_framebuffer((w,h),4)
  self.prog=ctx.program(vertex_shader='''#version 330
out vec2 screen;
void main(){
 screen=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 gl_Position=vec4(screen*2.-1.,0.,1.);}''',fragment_shader=Path('edit/scenes.frag').read_text(encoding='utf8'))
  self.quad=ctx.vertex_array(self.prog,[])
  self.birds=Birds(ctx)
  self.prog['art']=0;self.prog['label']=1
  self.blank=ctx.texture((1,1),4,bytes(4))
  self.images=[]
  self.reader=None
 def close_reader(self):
  if self.reader is not None:self.reader.close()
  self.reader=None
 def set(self,i,pilot=False):
  self.close_reader()
  for o in self.images:o.release()
  r=self.r=shots[i]
  self.i=i
  src=sources[i]
  if src.dynamic:
   self.reader=src.decode()
   self.loaded=-1
   texture=self.ctx.texture((w,h),3)
  else:
   im=Image.open(src.path).convert('RGB')
   if abs(im.width/im.height-16/9)>.045:raise ValueError('Reframe source as 16:9: '+r['id'])
   texture=self.ctx.texture(im.size,3,im.tobytes())
  lab=Image.new('RGBA',(w,h)) if pilot else words(r)
  if not pilot:
   Path('labels').mkdir(exist_ok=True)
   lab.save(f'labels/{i:02d}.png',compress_level=3)
  self.images=[texture,self.ctx.texture((w,h),4,lab.tobytes())]
  for obj in self.images:
   obj.repeat_x=False;obj.repeat_y=False;obj.filter=(gl.LINEAR,gl.LINEAR)
  self.images[0].use(0)
  self.prog['apex']=float(r['y0']);self.prog['motif']=modes.index('still' if src.dynamic else r['effect'])
 def draw(self,k,clean=False):
  r=self.r;i=self.i
  n=frames[i+1]-frames[i]
  p=k/n;t=k/30
  z=float(r['zoom']);height=float(r['y1'])
  drift=.011*(p-.5)*(-1 if i%2 else 1)
  if self.reader is not None:
   # Fixed framing for moving sources. Never advance twice for clean and titled outputs.
   drift=0.
   while self.loaded<k:
    self.images[0].write(next(self.reader))
    self.loaded+=1
  elif r['role']=='hero':
   tail=N-frames[-2]
   k=tail+k if i==0 else k
   p=k/(tail+frames[1]);t=p*(tail+frames[1])/30.
   z+=.049*p;drift=.009*(p-.4);height+=.002*math.sin(math.pi*p)
  elif r['role']=='hold':
   z+=.061*(.42*p+.58*(1.-(1.-p)**2));height-=.013*p;drift=.013*(p-.5)
  elif r['effect']=='sunset':
   z+=.016*p;drift=.001;height+=.010*p
  elif i==1:
   z+=.043*p; height+=.008*(1.-p)**2
  else:
   a=(1-p) if i in [4,7,9,13,15,17,21,25,30] else p
   z+=.034*(n/16)**.8*(.71*a+.29*(1.-(1.-a)**3))
   height+=.011*(.5-p)
  z=max(z,(1.-height)/(1.-float(r["y0"])),1.+2.*abs(drift))
  for loc,val in [('zoom',z),('side',drift),('height',height),('clockT',t),('phase',p)]:
   self.prog[loc]=float(val)
  (self.blank if clean else self.images[1]).use(1)
  multi=self.reader is None and r['role']=='hero' and r['birds']=='1'
  target=self.ms if multi else self.fbo
  target.use();target.clear()
  self.quad.render(mode=gl.TRIANGLES,vertices=3)
  if multi:
   self.birds.draw(t)
   self.ctx.copy_framebuffer(self.fbo,self.ms)
  return self.fbo.read(components=3,alignment=1)
def proof(film):
 proof=Image.new('RGB',(384*min(6,len(shots)),216*math.ceil(len(shots)/6)))
 for i,r in enumerate(shots):
  film.set(i)
  px=film.draw((frames[i+1]-frames[i])//2)
  pic=Image.frombytes('RGB',(w,h),px)
  pic.save(f'review/proof{i:02d}.jpg',quality=93)
  proof.paste(pic.resize((384,216),Image.Resampling.LANCZOS),(384*(i%6),216*(i//6)))
  if i==0:
   pic.resize((2048,1152),Image.Resampling.LANCZOS).save('review/cover.png')
 proof.save('review/proof.jpg',quality=95)
def encoder(clean,dest=None):
 if dest is None:dest='clean.mp4' if clean else 'film.mp4'
 args=['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate','30','-i','pipe:0']
 if not clean:args+=['-i','audio/score.wav','-map','0:v','-map','1:a','-c:a','aac','-b:a','320k','-ar','48000']
 args+=['-vf','scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-c:v','libx264','-preset','fast','-threads','8','-crf','14' if clean else '15','-force_key_frames',','.join('%.7f'%(f/30) for f in frames[:-1]),'-movflags','+faststart','-metadata','title='+meta['title']+' | '+meta['english'],dest]
 return subprocess.Popen(args,stdin=subprocess.PIPE)
def pilot(film,ids):
 if len(set(ids))!=2:raise ValueError('Choose two distinct IDs')
 indices=[]
 for key in ids:
  src=next((s for s in sources if s.dynamic and s.key==key),None)
  if src is None:raise ValueError('Missing motion source for '+key)
  src.validate()
  indices.append(src.index)
 enc=encoder(True,'review/pilot.mp4')
 try:
  for i in indices:
   film.set(i,pilot=True)
   for k in range(sources[i].count):enc.stdin.write(film.draw(k,True))
 finally:
  enc.stdin.close()
  code=enc.wait()
 if code:raise RuntimeError(code)
 print('Inspect review/pilot.mp4 at normal speed')
def movie(film):
 exports=[encoder(False),encoder(True)]
 try:
  for i,r in enumerate(shots):
   film.set(i)
   for k in range(frames[i+1]-frames[i]):
    for idx,enc in enumerate(exports):enc.stdin.write(film.draw(k,bool(idx)))
   print(i,r['id'],frames[i+1],flush=True)
 finally:
  for enc in exports:enc.stdin.close()
  codes=[x.wait() for x in exports]
  if any(codes):raise RuntimeError(codes)
if __name__=='__main__':
 f=Film()
 try:
  if '--pilot' in sys.argv:pilot(f,sys.argv[2:])
  else:
   timeline()
   if '--proof' in sys.argv:proof(f)
   else:movie(f)
 finally:f.close_reader()
