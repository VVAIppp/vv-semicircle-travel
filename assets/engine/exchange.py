"""Regenerate absolute media paths after copying this folder."""
from pathlib import Path
import csv,os
from xml.etree import ElementTree as ET
from plan import meta,N
def tag(p,k,text=None,**kw):
 x=ET.SubElement(p,k,**kw)
 if text is not None:x.text=str(text)
 return x
def attrs(p,**kw):
 for k,v in kw.items():tag(p,k,v)
def rate(p):attrs(tag(p,'rate'),timebase=30,ntsc='FALSE')
def video(p):
 a=tag(p,'samplecharacteristics');rate(a);attrs(a,width=1920,height=1080,anamorphic='FALSE',pixelaspectratio='square',fielddominance='none')
def sound(p):attrs(tag(p,'samplecharacteristics'),depth=24,samplerate=48000)
def clip(track,sid,title,start,end,src,offset=0,channel=None):
 p=Path(src).resolve()
 assert p.is_file()
 still=p.suffix=='.png'
 length=end-start if still else N
 ci=tag(track,'clipitem',id='clip-'+sid)
 attrs(ci,name=title,enabled='TRUE',duration=length)
 rate(ci)
 attrs(ci,start=start,end=end)
 tag(ci,'in',offset);tag(ci,'out',offset+end-start)
 if channel is None:attrs(ci,alphatype='straight' if still else 'none',anamorphic='FALSE',pixelaspectratio='square')
 code='file-'+p.name.replace('.','-')
 f=tag(ci,'file',id=code)
 if code not in files:
  files.add(code)
  attrs(f,name=p.name,pathurl=p.as_uri().replace('file:///','file://localhost/'));rate(f);tag(f,'duration',length)
  if still:tag(f,'stillframe','TRUE')
  mm=tag(f,'media')
  if channel is None:video(tag(mm,'video'))
  else:
   a=tag(mm,'audio');sound(a);tag(a,'channelcount',2)
 if channel is not None:
  attrs(tag(ci,'sourcetrack'),mediatype='audio',trackindex=channel)
  for j in (1,2):attrs(tag(ci,'link'),linkclipref='clip-a'+str(j),mediatype='audio',trackindex=j,clipindex=1,groupindex=1)
def complete(tr):attrs(tr,enabled='TRUE',locked='FALSE')
files=set()
root=ET.Element('xmeml',version='5')
seq=tag(root,'sequence',id='seq-1');attrs(seq,name=meta['title']+' | '+meta['english'],duration=N);rate(seq)
tc=tag(seq,'timecode');rate(tc);attrs(tc,string='00:00:00:00',frame=0,displayformat='NDF')
media=tag(seq,'media');v=tag(media,'video');video(tag(v,'format'))
v1=tag(v,'track');v2=tag(v,'track')
for i,r in enumerate(csv.DictReader(Path('edit/beat-map.csv').open(encoding='utf-8-sig'))):
 a=int(r['入点帧']);b=int(r['出点帧（不含）'])
 clip(v1,'v%d'%i,'%02d  %s'%(i+1,r['中文']),a,b,'clean.mp4',a)
 clip(v2,'s%d'%i,r['中文']+' | '+r['English'],a,b,'labels/%02d.png'%i)
for t in (v1,v2):complete(t)
au=tag(media,'audio');tag(au,'numOutputChannels',2);sound(tag(au,'format'))
for n in (1,2):
 tr=tag(au,'track',premiereTrackType='Stereo')
 clip(tr,'a'+str(n),meta['title']+' · 配乐',0,N,'audio/score.wav',channel=n)
 complete(tr);tag(tr,'outputchannelindex',n)
ET.indent(root)
Path('timeline.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n'+ET.tostring(root,encoding='unicode'),'utf8')
for track in ET.parse('timeline.xml').findall('.//track'):
 items=track.findall('clipitem')
 assert int(items[0].findtext('start'))==0 and int(items[-1].findtext('end'))==N
 assert all(x.findtext('end')==y.findtext('start') for x,y in zip(items,items[1:]))
 assert all(int(x.findtext('out'))-int(x.findtext('in'))==int(x.findtext('end'))-int(x.findtext('start')) for x in items)
 print(len(items),'clips /',N,'frames')
