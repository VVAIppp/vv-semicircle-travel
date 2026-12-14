"""A flock above the harbour. Body coordinates in metres, camera y pointing up."""
import numpy as np
from math import sin,cos,pi
import moderngl as mgl
def rot(ax,ang):
 s=sin(ang);c=cos(ang)
 if ax=='y':return np.array([[c,0,s],[0,1,0],[-s,0,c]])
 if ax=='x':return np.array([[1,0,0],[0,c,-s],[0,s,c]])
 return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def gull(t,index):
 points=[]
 def tri(a,b,c,hue):points.extend([(*a,*hue),(*b,*hue),(*c,*hue)])
 white=(.99,.96,.92);blue=(.72,.786,.87);tips=(.09,.105,.15)
 # Body, tail and bill
 shell=[(-.231,.014,.012,.002),(-.181,.031,.039,.026),(-.137,.031,.035,.028),(-.068,.009,.055,.052),(.022,0.,.068,.06),(.122,.006,.039,.035),(.191,.014,.008,.021)]
 for i in range(len(shell)-1):
  def around(k,j):
   x,y,a,b=shell[k];r=pi*j/5
   return x,y+a*sin(r),b*cos(r)
  for j in range(10):
   col=(1.,.39,.12) if i==0 else white
   tri(around(i,j),around(i+1,j),around(i+1,j+1),col)
   tri(around(i+1,j+1),around(i,j+1),around(i,j),col)
 tri((.075,.01,0),(.26,.021,.059),(.26,.021,-.059),white)
 # Wrist and elbow have different phase offsets. Extend the outer wing on downstroke.
 phase=t*(14.1+.91*cos(index*37.))+index*16.5
 amp=.24+.76*(.50+.5*sin(t*3.1+index*1.82))
 alpha=.2+.6*sin(phase)*amp
 beta=-.14+.85*sin(phase-.82)*amp
 for sign in [-1,1]:
  old=None
  for st,sweep,chord,flex in [(0.,-.065,.144,0),(.126,-.087,.167,.01),(.248,-.114,.162,.011),(.313,-.085,.134,.008),(.407,.012,.095,0),(.456,.073,.066,-.008),(.522,.174,0,-.014)]:
   a=min(st,.248);b=st-a
   y=.027+a*sin(alpha)+b*sin(beta)+flex
   z=sign*(a*cos(alpha)+b*cos(beta))
   row=[(sweep,y,z),(sweep+chord*.46,y+.012,z),(sweep+chord,y-.012,z)]
   if old:
    for j in range(2):
     col=tips if st>.45 else white if j==1 else blue
     tri(old[j],old[j+1],row[j+1],col)
     tri(old[j],row[j],row[j+1],col)
   old=row
 return np.array(points,dtype='f4').reshape(-1,3,6)
# Flight paths at a range of distances, close enough to resolve dark primary tips.
def flock(t):
 allbirds=[]
 for i,(dx,dy,depth) in enumerate([(-.165,.03,60),(-.093,-.015,50),(-.064,.052,45),(.011,.006,58),(.045,.09,38),(.081,.033,42),(.118,-.009,51),(.147,.069,59),(.218,.019,55)]):
  a=t+3.1*i; x=.978-.198*t+dx+.008*sin(a)
  y=.51+dy+.017*sin(1.9*t+i*1.78)-.018*t+.013*cos(2.5*t+i*.78)
  if x>1.04 or x<-.04:continue
  mesh=gull(t,i)
  bank=.19*sin(t*2+i*4)+.09*cos(a*2)
  orientation=rot('y',.36+.26*sin(i+1.8*t))@rot('x',bank-.62)@rot('z',.037*cos(4*t+i))
  pos=mesh[:,:,:3]@orientation.T
  n=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0])
  n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-6)
  n*=np.where(n[:,2:3]>.0,-1.,1.)
  dots=np.maximum(0,n@np.array([.77,.49,-.41]))
  colour=mesh[:,:,3:]*(np.array([.47,.52,.64])+dots[:,None,None]*np.array([.72,.565,.353]))
  z=depth-2.*t+pos[:,:,2]
  p=np.stack([2*x-1+2.2*pos[:,:,0]/z,2*y-1-3.9111*pos[:,:,1]/z,z*.025-1.],axis=-1)
  allbirds.append(np.concatenate((p,colour),axis=-1).reshape(-1,6))
 return np.vstack(allbirds).astype('f4')
class Birds:
 def __init__(self,ctx):
  self.ctx=ctx
  program=ctx.program(vertex_shader='''#version 330
in vec3 vertices;
in vec3 shade;
out vec3 lit;
void main(){gl_Position=vec4(vertices,1.);lit=shade;}''',fragment_shader='''#version 330
in vec3 lit;
out vec4 color;
void main(){color=vec4(lit,1.);}''')
  self.vb=ctx.buffer(reserve=900000,dynamic=True)
  self.obj=ctx.vertex_array(program,[(self.vb,'3f 3f','vertices','shade')])
 def draw(self,t):
  self.ctx.enable(mgl.DEPTH_TEST)
  verts=flock(t)
  self.vb.write(verts)
  self.obj.render(mgl.TRIANGLES,vertices=len(verts))
  self.ctx.disable(mgl.DEPTH_TEST)
