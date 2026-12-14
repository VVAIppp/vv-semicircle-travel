#version 330
in vec2 screen;
out vec4 outColor;
uniform sampler2D art;
uniform sampler2D label;
uniform float clockT, phase, apex, height, zoom, side;
uniform int motif;
const vec2 aspect = vec2(1.77777778,1.);
const vec3 gold=vec3(1.,.727,.343);
float hash(vec2 p) {
 vec3 h=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 h+=dot(h,h.yzx+33.33);
 return fract((h.x+h.y)*h.z);
}
float noise(vec2 p) {
 vec2 id=floor(p), f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(hash(id),hash(id+vec2(1,0)),f.x),mix(hash(id+vec2(0,1)),hash(id+vec2(1)),f.x),f.y);
}
float fog(vec2 uv) {
 float v=0.;float a=.52;
 for(int i=0;i<5;i++){ v+=a*noise(uv);uv=mat2(1.68,-1.22,1.22,1.68)*uv+43.76;a*=.5; }
 return v;
}
float sq(float x){return x*x;}
float particles(vec2 xy,vec2 wind,float density,float size,float speed) {
 vec2 u=xy*density+wind*clockT;
 vec2 id=floor(u);vec2 v=fract(u);
 float h=hash(id+71.);
 vec2 c=vec2(.2+.6*hash(id+31.),.46+.24*sin(h*531.+speed*clockT));
 float r=length((c-v)*vec2(1.,1.22))/(size*(.4+1.1*h));
 return smoothstep(.75,1.,h)*exp(-r*r)*(.55+.45*sin(clockT*3.+hash(id)*13.));
}
// Directional gravity waves. Evaluate surface slopes over a projected horizontal plane.
vec2 slopes(vec2 p,float t) {
 vec2 g=vec2(0.);
 float k=2.9;
 for(int i=0;i<15;i++){
  float a=1.53+.61*sin(float(i)*13.203+23.8);
  vec2 d=vec2(cos(a),sin(a));
  float q=k*dot(d,p)-sqrt(9.81*k)*t+float(i)*19.32;
  float softness=1.-smoothstep(35.,141.,k);
  g+=.033*d*(cos(q)+.15*cos(q*2.))*softness;
  k*=1.37;
 }
 return g;
}
vec3 harbour(vec2 uv,vec3 col,float t){
 // Dock reflections follow the lake only. Keep gold tiles, trees and eaves unaffected.
 float chroma=smoothstep(.021,.10,min(col.g,col.b)-col.r);
 float limit=smoothstep(.07,.28,abs(uv.x-.5));
 float ocean=max(1.-smoothstep(.29,.32,uv.y),chroma*(1.-smoothstep(.54,.70,uv.y)));
 ocean=max(ocean,limit*(1.-smoothstep(.62,.72,uv.y)));
 ocean=max(ocean,smoothstep(.35,.43,abs(uv.x-.5))*(1.-smoothstep(.70,.76,uv.y)));
 if(ocean<.002)return col;
 vec3 ray=normalize(vec3((uv.x-.5)*1.35,-.65-uv.y*.67,1.35-.45*uv.y));
 vec2 pos=-ray.xz*28./ray.y;
 vec2 slope=slopes(pos,t*.73);
 vec3 n=normalize(vec3(-slope.x,1.,-slope.y));
 vec3 sky=reflect(ray,n);
 float sunX=.97-.055*uv.y;
 float glint=sq((uv.x-sunX)*9.4+slope.x*8.1)+sq((slope.y-.022)*17.);
 vec3 oceanTint=vec3(.055,.244,.261);
 float wake=pow(max(.14,.5+.5*sky.y),2.5);
 vec3 facet=oceanTint*(.09+.44*wake+.43*slope.x);
 vec3 base=col*vec3(.87,1.09,1.12)*clamp(.85+1.42*slope.y+.6*slope.x,.43,1.32)+facet*.76;
 float gleam=1.3*exp(-glint*8.)+.27*exp(-glint*1.47)+.055*exp(-glint*.37);
 base+=vec3(1.,.616,.236)*gleam;
 if(col.r>.56&&uv.x>.865)base*=.75+.36*cos(12.*slope.x+11.*slope.y);
 return mix(col,base,clamp(ocean,0.,1.)*.68);
}
float caustics(vec2 xy,float t) {
 vec2 p=xy*vec2(19.,24.);
 p+=vec2(sin(p.y*.47-t),cos(p.x*.33+t))*.83;
 vec2 a=vec2(sin(p.x+.8*t+sin(p.y*1.8+t)),sin(p.y-.6*t+cos(p.x*2.1-t)));
 return exp(-abs(dot(a,a)-.56)*8.)*.58+exp(-abs(a.x+a.y)*16.)*.45;
}
vec3 expose(vec3 col,vec2 uv,float t){
 vec2 a=uv*aspect;
 float x=uv.x,y=uv.y;
 float arc=y-apex-.92*sq(x-.5);
 float below=smoothstep(-.06,.09,arc);
 float haze,ang,s;
 if(motif==0)col=harbour(uv,col,t);
 if(motif==1){
  float m=particles(a,vec2(2.7,1.45),24.,.035,2.)+.6*particles(a,vec2(1.58,.42),11.,.055,2.6);
  col+=gold*m*(.53-.32*below);
  col*=1.+.044*(noise(a*4.+vec2(-t,.3))-.5)*2.;
 }
 if(motif==2){
  float line=exp(-abs(length((uv-vec2(.500,1.94))*aspect)-1.465)*11.);
  col+=vec3(.054,.022,0.)*line*(.26+.7*phase);
  float ridge=smoothstep(.71,.95,y)*(1.-smoothstep(.951,.97,y));
  col+=vec3(.6,.3,.02)*ridge*max(0.,fog(a*vec2(7.,45.)-vec2(1.2*t,0))-.51)*smoothstep(.2,.6,col.r);
 }
 if(motif==3||motif==15){
  float inSea=motif==3?1.:smoothstep(.033,.21,col.g-col.r);
  float c=caustics(a,t*2.1);
  col+=vec3(.72,1.,1.)*c*(motif==3?.086*(.2+below):.048)*inSea;
  col*=(1.+(motif==3?.091:.032)*(sin(32.*x-11.*y-3.*t)+.5*sin(76.*x-27.*y+5.*t))*inSea*(1.-below*.52));
  col+=particles(a,vec2(-.26,3.45),25.,.036,1.25)*.48;
 }
 if(motif==4||motif==13||motif==8){
  vec3 hue=motif==4?vec3(1.,.52,.21):vec3(.94,.97,1.);
  float m=particles(a,vec2(-6.5,2.7),37.,.069,4.6)+particles(a,vec2(-9.3,3.6),48.,.07,3.2);
  haze=fog(a*vec2(9.,57.)-vec2(4.2*t,1.65*t));
  float band=exp(-abs(arc+.036+.034*sin(10.*x-2.*t))*11.);
  col+=hue*(smoothstep(.39,.85,haze)*.22+m*.79)*(band+(motif==13?.25:0.));
  if(motif==8)col+=(caustics(a,t*1.9)*.067+.021*sin(127.*y+18.*t+12.*x))*below*smoothstep(.02,.225,col.b-col.r);
 }
 if(motif==5){
  float lamp=sq((y-.716)*212.);
  for(int i=0;i<12;i++){
   float v=fract(hash(vec2(i,45.8))+t*(i%2==0?.094:-.078));
   col+=1.22*vec3(1.,.6,.27)*exp(-lamp-sq((x-v)*90.));
  }
  if(y>.89)col*=1.+.35*sin(y*318.+2.8*t+9.*noise(a*19.+t));
 }
 if(motif==6||motif==17||motif==10){
  float f=fog(a*vec2(4.,14.)+vec2(t*.55,t*.15));
  col+=vec3(1.,.77,.44)*(f-.27)*exp(-abs(y-.48)*9.)*.16*(1.-below);
  if(motif==17){
   float sky=smoothstep(.06,.24,col.b-col.r);
   float cloud=smoothstep(.533,.87,fog(a*vec2(3.,16.)+vec2(t*.73,0.)))*exp(-abs(y-.52)*8.4);
   col=mix(col,col*vec3(.40,.50,.79)+vec3(.042,.01,.005),sky*phase*.94);
   col+=vec3(1.,.57,.34)*cloud*sky*.58;
   float rock=smoothstep(.15,.57,col.r-col.b);
   float light=smoothstep(-.3,.18,.69+(.38-phase)*.49-y+.09*sin(6.*x)+.118*f);
   col=mix(col,col*vec3(.72+.47*light,.66+.57*light,.86+.29*light),rock);
   col+=vec3(1.,.24,.09)*.21*exp(-14.*abs(y-.57))*rock*(1.-phase);
   col+=.36*sky*phase*phase*particles(a,vec2(0),43.,.056,.0)*(1.-smoothstep(.07,.50,y));
  }
  if(motif==10)col+=vec3(.05,.031,.01)*below*sin(7.*x-4.*t);
 }
 if(motif==7){
  float q=fog(a*vec2(8,4)+vec2(0,2.7*t));
  float thread=sin(y*22.+q*6.+2.*t)*.022;
  col+=vec3(.96,.92,.90)*smoothstep(.35,.82,q)*exp(-sq((x-.61+thread)/.041))*.117*exp(-sq((y-.38)/.23));
 }
 if(motif==9)col+=.058*vec3(1.,.75,.73)*caustics(a,t*1.8)*exp(-abs(arc)*17.);
 if(motif==11){
  float shine=exp(-sq((x-.51-.81*(phase-.5)+.22*(y-.52))/.133));
  col+=vec3(.15,.14,.11)*shine*below*(.29+1.25*max(col.g,col.b));
 }
 if(motif==12){
  float foam=smoothstep(.63,.9,col.b)*smoothstep(.667,.85,y);
  col+=caustics(a,2.3*t)*.26*foam;
 }
 if(motif==14){
  float f=exp(-sq((y-.37)/.32))*smoothstep(.038,.23,col.r+col.g);
  col+=vec3(.155,.10,.032)*f*sin(x*24.+4.*t+3.*noise(a*6.+t));
 }
 if(motif==16){
  vec2 p=(uv-vec2(.502,.97))*aspect;
  float r=length(p);
  float theta=atan(p.y,p.x);
  float pulse=exp(-sq((r-.25-.35*phase)/.160));
  col*=.86+.28*phase+.21*sin(theta*89.+t*20.)*smoothstep(.41,.84,y);
  float embers=particles(a,vec2(0.,-3.),34.,.074,3.8);
  col+=gold*(.57*pulse*col.r+1.7*embers)*smoothstep(.35,.55,y);
 }
 if(motif==19){ // Rain above the Tuo
  for(int i=0;i<2;i++){
   float layer=float(i);
   vec2 grid=vec2((x-.09*y)*(136.+37.*layer),y*(14.+6.*layer)-t*(22.+11.*layer));
   float j=hash(floor(grid)+370.*layer);
   vec2 f=fract(grid)-vec2(.17+.64*fract(j*89.),.5);
   col+=vec3(.77,.84,1.)*exp(-sq(f.x/.039)-sq(f.y/.19))*smoothstep(.71,.99,j)*.36;
  }
 }
 if(motif==20){ // River below the net
  float water=smoothstep(.811,.889,y);
  float shimmer=sin(653.*y+3.*t+5.*noise(a*vec2(14.,54.)+t*.5));
  col+=vec3(.71,.89,1.)*shimmer*water*.041;
  float mist=fog(a*vec2(3.5,17.)+vec2(-.69*t,.1*t));
  col=mix(col,vec3(.83,.90,.98),.21*smoothstep(.27,.85,mist)*exp(-sq((y-.64)/.157)));
 }
 if(motif==21){
  vec2 rel=(uv-vec2(.5,1.79))*aspect;
  float al=atan(rel.y,rel.x);
  float lights=smoothstep(.34,.74,max(col.b,col.r))*smoothstep(apex-.045,apex+.04,y);
  col+=lights*vec3(.23,.17,.15)*(.45+.55*cos(19.*al-14.*t));
 }
 if(motif==22){ // Layered sunset orographic mist
  float lit=smoothstep(.19,.60,dot(col,vec3(.28,.50,.22)));
  float band=exp(-sq((y-.793)/.24));
  float v=fog(a*vec2(4.4,14.)+vec2(.54*t,-.27*t));
  float w=fog(a*vec2(6.,31.)+vec2(-.38*t,.11*t));
  col=mix(col,vec3(.97,.853,.90),(.24+.19*lit)*smoothstep(.36,.77,.74*v+.26*w)*band);
  col+=vec3(.082,.034,.002)*smoothstep(.055,.29,col.r-col.b)*sin(2.7*phase+.13)*smoothstep(.38,.63,y);
 }
 return col;
}
void main(){
 vec2 s=screen;
 vec2 uv=(s-vec2(.5,height))/zoom+vec2(.5+side,apex);
 // Reframe negative space with a smooth falloff confined to the distant background.
 float pad=max(0.,height/zoom-apex);
 float u=clamp(s.y/.325,0.,1.);
 uv.y+=pad*(1.-u)*(1.-u);

 vec3 c=texture(art,uv).rgb;
 if(uv.y<0.&&motif==3)c=texture(art,vec2(uv.x-uv.y*.6,.0001)).rgb;
 c=expose(c,uv,clockT);
 if(motif==22) c*=1.-.22*(1.-smoothstep(.324,.473,s.y))*exp(-sq((s.x-.5)/.46));
 if(motif==6 && apex>.48 && apex<.49) c+=vec3(.066,.072,.075)*exp(-sq((s.y-.32)/.104)-sq((s.x-.5)/.24));

 float l=dot(c,vec3(.2126,.7152,.0722));
 c=mix(vec3(l),c,.986);
 c*=1.019-.09*dot(s-.5,s-.5);
 c+=vec3(.006,.008,.012)*max(0.,1.-l*2.);
 c+=.011*(hash(floor(gl_FragCoord.xy)+floor(clockT*30.))-.5);
 vec4 ink=texture(label,screen);
 outColor=vec4(mix(clamp(c,0.,1.),ink.rgb,ink.a),1.);
}
