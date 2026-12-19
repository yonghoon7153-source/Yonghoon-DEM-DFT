// R8. Three registered 1254px plates use a shared material lattice.
// No portrait fade at rest. The same path samples the endpoint and its neighbourhood.
const vert = '#version 300 es\n'+String.raw`
precision highp float;
layout(location=0) in vec4 flow;
uniform vec4 param;  // angle, centre, N, reference width
uniform vec4 torso;
uniform vec4 head;   // pitch, roll radians, body, breath
uniform vec4 tail;   // mid xy, tip xy
uniform vec4 lock;   // curl xy and relative xy
uniform vec4 lead;   // bangs xy, wind, badge
uniform vec4 control;
out vec2 uf;
out vec2 um;
out vec2 us;
float ramp(float a,float b,float x){return smoothstep(0.,1.,clamp((x-a)/(b-a),0.,1.));}
float bump(float x,float a,float b,float c,float d){return ramp(a,b,x)*ramp(d,c,x);}
void main(){
 int N=int(param.z+.5);
 float t=param.x, k=param.y;
 vec2 m=vec2(gl_VertexID%(N+1),gl_VertexID/(N+1))*param.w/float(N);
 vec2 f=m+flow.xy/256., s=m+flow.zw/256.;
 
 vec2 v=mix(f,s,t);
 vec2 residual=m-mix(f,s,k);
 float x=(m.x-627.)/.954+644.,y=(m.y-1254.)/.954+1254.;
 float term=min(t/k,(1.-t)/(1.-k));
 float r=control.x;
 if(r>0.){
    float l=k-r, h=k+r,factor=clamp((t-l)/(2.*r),0.,1.);
    term=t/k-r*factor*factor*(1./k+1./(1.-k));
    if(t>h)term=(1.-t)/(1.-k);
 }
 
 // Only the cranium follows the central drawing at full weight. A shoulder
 // shift or vertical change between sheets is distributed over the entire turn.
 float ponyArc=ramp(476.,347.,x)*ramp(91.,358.,y);
 float bodyArc=ramp(520.,857.,y);
 float facing=bump(x,408.,497.,859.,965.)*ramp(805.,613.,y);
 float rollArc=ramp(325.,749.,y)*(1.-facing);
 vec2 guide=vec2(1.);
 guide.x=mix(1.,.28,max(ponyArc,bodyArc));
 guide.y=mix(.91,.074,max(ponyArc,max(bodyArc,rollArc)));
 float stage=control.z;
 vec2 baseCoefficient = term * mix(vec2(1.),guide,stage);
 // Keep all the painted facial features on the exact middle pose, with a
 // common tangent on either side. The ponytail, clothes and loose ends have
 // a different arc; forcing all three to follow this path causes a recoil.
 float u=t<k?t/k:(t-k)/(1.-k);
 float h=1.93;
 float shape=t<k ? u+(1.+h*k)*u*u*(1.-u) : (1.-u)+(1.-h*(1.-k))*u*(1.-u)*(1.-u);
 float cranium=bump(x,332.,419.,925.,991.)*ramp(771.,641.,y)*ramp(51.,205.,y);
 v+=residual*mix(baseCoefficient,vec2(shape),cranium);


 float shoulder=ramp(590.,817.,y);
 float L=1.-shoulder;
 float xh=x-650.;
 float bodyX=head.z*2.25*L, up=head.w*11.;
 float lift=head.x/16.;
 float cheek=bump(x,385.,483.,815.,933.)*ramp(780.,611.,y);
 float pony=ramp(451.,327.,x)*ramp(140.,377.,y)*(1.-ramp(749.,857.,y)*ramp(197.,276.,x));
 float loose=bump(x,421.,491.,537.,603.)+bump(x,740.,803.,865.,930.);
 float fringe=bump(x,420.,580.,784.,924.)*bump(y,94.,358.,420.,550.);
 float arm=ramp(430.,765.,y)*loose*ramp(844.,747.,y);
 float lower=ramp(403.,879.,y);
 float wt=ramp(150.,617.,y);
 float side=1.-2.*ramp(568.,744.,x);
 vec2 offset=vec2(0.);
 offset+=pony*(tail.xy*wt*(1.-lower)+tail.zw*lower+vec2(0.,wt*lead.z));
 offset+=arm*(lock.xy+side*lock.zw+side*vec2(lead.z*1.35,0.));
 offset+=fringe*lead.xy;
 float z=mix(.7,1.,cheek)-.54*pony;
 offset.y-=lift*(3.+z*ramp(134.,440.,y)*(17.-7.*ramp(520.,668.,y)))*L;
 float sa=sin(head.y),ca=cos(head.y);
 vec2 delta=(v-vec2(632.,592.))/.954;
 offset+=L*vec2((ca-1.)*delta.x-sa*delta.y+sa*34.,sa*delta.x+(ca-1.)*delta.y);
 offset.x+=sa*(164.*pony*wt+arm*80.);
 float chestWeight=ramp(630.,810.,y)*ramp(1254.,850.,y);
 offset.x+=head.z*2.25*(L+chestWeight)+xh*head.w*.012*chestWeight;
 offset.y-=up*(.91*L+chestWeight)+2.9*head.w*chestWeight*ramp(173.,356.,abs(xh));
 offset.y+=xh*head.z*.0023*chestWeight;
 offset.x+=lead.w*bump(x,540.,612.,730.,820.)*bump(y,947.,1110.,1190.,1265.);
 v+=offset*.954;
 // One continuous upper-body transform. Never articulate sleeves separately.
 v.x+=torso.x*clamp((1254.-v.y)/510.,0.,1.);
 v.y+=torso.y*min(1.,(1254.-v.y)/434.);
 uf=f-v;um=m-v;us=s-v;
 gl_Position=vec4(v.x/627.-1.,1.-v.y/627.,0.,1.);
}
`;
const frag='#version 300 es\n'+String.raw`
precision highp float;
precision highp sampler2D;
uniform sampler2D frontPlate;
uniform float scale;
uniform sampler2D keyPlate;
uniform sampler2D sidePlate;
uniform vec4 param;
uniform vec4 control;
uniform vec4 eyelid; // gaze and aperture
uniform vec4 face;
uniform vec4 expression; // left/right brow, concern, blush
uniform vec4 articulation; // lip gathering
in vec2 uf;
in vec2 um;
in vec2 us;
out vec4 color;
float ramp(float a,float b,float x){return smoothstep(0.,1.,clamp((x-a)/(b-a),0.,1.));}
vec4 tex(sampler2D page,vec2 p){
 if(scale==1. && all(lessThan(abs(fract(p)-.5),vec2(.00072))))return texelFetch(page,ivec2(floor(p)),0);
 return textureLod(page,p/param.w,max(log2(1./scale),0.));
}


float lens(vec2 p,vec2 o,vec2 size){
 return 1.-smoothstep(.64,1.0,length((p-o)/size));
}
vec4 mixInk(vec4 a,vec4 b,float w,vec2 uv,float first){
 if(w<=0.)return a;
 if(w>=1.)return b;
 float k=smoothstep(0.,1.,w);
 // Hide the far ear as its matching lock moves in front of it.
 vec2 pt=(uv-vec2(627.,1254.))/.954+vec2(644.,1254.);
 float farEar=lens(pt,vec2(881.,506.),vec2(49.,87.))*first;
 float row=pt.y-494.;
 float arc=pt.x-(878.-.351*row-.00185*row*row);
 float meet=clamp(.39+arc*.016-.000048*row*row,.115,.74);
 float rim=smoothstep(meet-.112,meet+.112,w);
 // Loosely matching flyaways belong to one sheet; use a moving transition,
 // not two half-transparent ink lines washed over the paper.
 vec3 ink=vec3(.30,.55,.15);
 float y0=(1.-dot(a.rgb,ink))*a.a,y1=(1.-dot(b.rgb,ink))*b.a;
 float difference=max(abs(y0-y1),abs(a.a-b.a));
 float edge=smoothstep(.115,.52,difference);
 float lower=lens(pt,vec2(532.,682.),vec2(100.,165.))+lens(pt,vec2(816.,704.),vec2(89.,169.));
 float accent=clamp((pt.y-652.)*.0017,-.21,.20);
 float center=.485+accent*lower+.045*(y1-y0);
 float cover=smoothstep(center-.178,center+.178,w);
 k=mix(k,cover,edge*.94);
 k=mix(k,rim,farEar*min(1.,max(.75,edge)));
 float alpha=mix(a.a,b.a,k);
 return vec4(mix(a.rgb*a.a,b.rgb*b.a,k)/max(alpha,.00001),alpha);
}


uniform highp sampler2D lidsTex;
const vec2 pupil[6]=vec2[6](vec2(545.5,501.),vec2(724.5,501.),vec2(581.7,497.8),vec2(755.8,506.9),vec2(590.6,488.8),vec2(761.6,505.2));
const vec2 endpt[6]=vec2[6](vec2(495.,490.),vec2(495.,489.),vec2(489.,487.),vec2(504.,502.),vec2(481.,481.),vec2(503.,493.));
float bell(float x,float c,float w){float t=(x-c)/w;return exp(-t*t);}
float line(float x,float thickness,float unit){return 1.-smoothstep(max(-.5,thickness-unit*.74),thickness+unit*.74,abs(x));}
vec4 moveEye(sampler2D page,vec2 p,vec4 col,int which){
 bool far=p.x>673.;
 int eye=which*2+(far?1:0);
 vec2 rel=p-pupil[eye];
 if(abs(rel.x)>80. || rel.y< -73. || rel.y>49.)return col;
 float going=clamp(1.-(far?eyelid.w:eyelid.z),0.,1.);
 
 float liftFade=ramp(0.025,.206,going);
 // The drawn inner tip and the sideburn sometimes cross the baseline by a pixel.
 // Use the blank of the lid under those accents, not a rectangular eye sticker.
 vec3 filler=vec3(1.,.886,.851)-vec3(.0,.046,.034)*ramp(-9.,39.,rel.y);
 if(far){
   float outerX=which==0?798.5:which==1?828.:832.;
   float innerX=which==0?686.:which==1?721.:734.;
   float d=outerX-p.x;
   float h=which==0?475.:485.;
   float streak=(1.-smoothstep(2.,4.,abs(p.y-h)))*ramp(which==0?4.8:2.,which==0?8.4:4.8,d)*ramp(17.,10.,d);
   if(which==2)streak=max(streak,bell(p.x,823.,5.6)*(1.-smoothstep(1.7,3.2,abs(p.y-473.))));
   vec3 shade=mix(filler,vec3(.925,.687,.635),ramp(14.,2.,d));
   col.rgb=mix(col.rgb,shade,liftFade*streak*.94);
   float inner=ramp(innerX-4.,innerX-2.,p.x)*ramp(innerX+8.,innerX+1.,p.x);
   float vert=ramp(which==2?483.:477.,which==2?487.:481.,p.y)*ramp(544.,531.,p.y);
   col.rgb=mix(col.rgb,filler,liftFade*inner*vert);
 }


 float blink=clamp((going-.014)/.986,0.,1.);
 int px=int(floor(p.x-.5));vec4 map=mix(texelFetch(lidsTex,ivec2(px,eye),0),texelFetch(lidsTex,ivec2(px+1,eye),0),fract(p.x-.5));
 float u=map.r;
 if(u<=.001 || u>=.999)return col;
 float y=p.y,top=map.g,base=map.b,ceiling=map.a;
 float thin=clamp(1./scale,1.,2.5);
 float sq=sin(3.14159265*u),weight=sqrt(max(0.,sq));
 float lash=(10.9+12.3*bell(u,.193,.129)-3.4*ramp(.72,.995,u))*weight;
 float above=min(top+lash,base-.05);
 float gazelim=ramp(above+1.2,above+9.5,y)*ramp(base-1.6,base-9.,y)*ramp(.17,.305,u)*ramp(.997,.94,u);
 if(gazelim>0. && dot(eyelid.xy,eyelid.xy)>0.00000001){
   vec2 delta=vec2(eyelid.x*(15.2-(far?float(which)*.88:0.)),eyelid.y*(-10.));
   vec4 moved=tex(page,p-delta);
   col.rgb=mix(col.rgb,moved.rgb,gazelim);
 }
 if(blink<.00005)return col;
 float travel=clamp(blink*1.051,0.,1.);
 float baseLine=mix(endpt[eye].x,endpt[eye].y,u);
 float delight=clamp(face.x,0.,1.);
 float shut=baseLine+(16.8-34.*delight)*sq+weight*(4.5+2.0*bell(u,.45,.25));
 float lid=mix(above,shut,travel);
 float cheek=mix(base,shut,travel);
 float width=mix(lash,(5.8+3.*bell(u,.28,.17)-ramp(.65,.98,u)*2.9)*weight,travel);
 float cap=lid-width;
 // Keep the tips of the bangs visibly above the lid, including the far eye.
 float span=ramp(.0,.021,u)*ramp(1.,.99,u);
 ceiling-= (far?3.2:6.7)*bell(u,.79,.158);
 float safe=ramp(ceiling-4.,ceiling+.95,y)*ramp(base+11.,base+3.,y);
 float blend=span*safe;
 if(blend<=.0)return col;
 vec3 pink=mix(vec3(1.,.886,.846),vec3(1.,.806,.781),ramp(-24.,42.,rel.y)*(.4+.7*sq));
 pink-=vec3(.014,.031,.035)*ramp(.81,.06,u);
 pink+=vec3(.001,.013,.011)*ramp(.7,.96,u);
 vec3 skin=mix(pink,col.rgb,.08*clamp((col.r-.73)*3.7,0.,1.));
 float creaseY=mix(top-8.-weight*3.,lid-10.-18.*sq,travel);
 float creaseMask=bell(u,.568,.303);
 float trace=line(y-creaseY,.92*sq,thin);
 vec3 warm=vec3(.57,.245,.182);
 vec3 folded=mix(skin,warm,(.55*trace+.065*bell(y,creaseY,5.))*creaseMask*(1.-.6*travel));
 folded=mix(folded,warm,.135*bell(y,cap,5.3)*weight);
 vec3 below=mix(pink,vec3(1.,.765,.721),.105);
 float cover=ramp(lid+thin*.63,lid-thin*.6,y);
 float emerge=ramp(cheek-thin,cheek+thin*.32,y);
 vec3 v=mix(col.rgb,below,emerge);
 v=mix(v,folded,cover);
 float glint=(y-cap)/max(.2,width);
 vec3 brown=mix(vec3(.088,.027,.039),vec3(.335,.119,.103),.16+.46*bell(u,.16,.21)+.22*bell(u,.887,.19));
 brown+=vec3(.095,.051,.043)*bell(glint,.25,.17)*bell(u,.44,.36);
 float edge=ramp(cap-thin*.56,cap+thin*.65,y)*ramp(lid+thin*.65,lid-thin*.64,y);
 // Give both fine lashes a root on the line and a narrow swept tip.
 float vv=u+.018*travel;
 float b0=clamp((vv-.061)/.177,.0,1.),b1=clamp((vv-.231)/.144,.0,1.);
 float pr=1.-travel;
 float arm0=mix(1.7,12.5,pr),arm1=mix(1.2,8.8,pr);
 float tip0=cap-arm0*pow(1.-b0,2.)-1.4*sin(b0*3.14159)+1.7*b0;
 float tip1=cap-arm1*pow(1.-b1,2.)+1.5*b1;
 float lash0=line(y-tip0,(.94+pr*1.9)*sqrt(b0),thin)*ramp(.0,.17,b0)*ramp(1.,.93,b0);
 float lash1=line(y-tip1,(.72+pr*.9)*sqrt(b1),thin)*ramp(.0,.17,b1)*ramp(1.,.94,b1);
 edge=max(edge,max(lash0,lash1));
 float water=line(y-cheek,.73*sq,thin)*ramp(.09,.35,u)*(1.-ramp(.68,.97,u))*(1.-travel)*.72;
 v=mix(v,vec3(.4,.166,.129),water);
 v=mix(v,brown,edge);
 float opacity=ramp(0.,.118,blink);
 // Move the crease as the upper lid descends, preserving source highlights at rest.
 
 // Restore the drawn side of each narrow forelock crossing a moving lid.
 // Only extend the obscured tip into the newly exposed strip of skin.
 const vec4 edgeKey[6]=vec4[6](
   vec4(523.,442.,510.,464.), vec4(752.6,442.,745.,478.),
   vec4(561.,441.,544.,465.), vec4(794.,442.,784.,478.),
   vec4(583.4,432.,560.,456.), vec4(810.,442.,798.,478.));
 vec4 path=edgeKey[eye];
 float L=clamp((p.y-path.y)/(path.w-path.y),-.38,1.5);
 float arc=far?L*L*L:L*(.64+.36*L);
 float centre=mix(path.x,path.z,arc);
 float radius=max(0.,(far?5.1:4.7)*(1.-(far?L*(.36+.64*L):L)));
 float amount=(1.-smoothstep(max(0.,radius-.43),radius+.65,abs(p.x-centre)))*ramp(1.02,.94,L);
 float lead=ramp(-.17,.28,L);
 vec3 shaft=mix(vec3(.146,.11,.132),vec3(.313,.257,.286),ramp(radius-.67,radius-2.8,abs(p.x-centre)));
 v=mix(v,mix(col.rgb,shaft,lead),amount);
 col.rgb=mix(col.rgb,v,blend*opacity);

 return col;
}
const vec2 lip[3]=vec2[3](vec2(636.4,619.6),vec2(675.3,618.6),vec2(674.4,614.2));
vec4 moveMouth(sampler2D page,vec2 p,vec4 col,int which){
 vec2 l=p-lip[which];l.y-=l.x*(which==0?0.:which==1?.048:.081);
 if(abs(l.x)>50. || l.y< -34. || l.y>54.)return col;
 float say=clamp(face.y,0.,1.),joy=face.x,rounder=clamp(face.w,0.,1.);
 float gather=articulation.x;
 float power=max(ramp(.002,.09,say),max(ramp(.02,.17,abs(face.z-.2)),max(ramp(.03,.24,joy),gather)));
 if(power<=0.)return col;
 float roundness=max(gather,rounder*say);
 float halfWidth=mix(31.+joy*7.+face.z*5.,16.,roundness);
 float u=l.x/halfWidth;
 float a=1.-u*u;
 float h=(45.+6.*roundness)*say*sqrt(max(.0,a))*(1.+.18*roundness);
 float bend=clamp(face.z*13.+joy*4.5-expression.z*3.,-9.,16.);
 float z=-bend*(1.-.48*say)*(1.-.65*gather)*min(u*u,1.)-2.4*expression.z;
 float top=z-h*.32,bot=top+h;
 float thin=clamp(1./scale,1.,2.3);
 float outline=(1.-smoothstep(1.,1.+thin*.05,abs(u)));
 float mask=power*ramp(49.,40.,abs(l.x))*ramp(29.,18.,abs(l.y)-h);
 vec3 skin=vec3(1.,.889,.852)+vec3(0.,.003,-.001)*l.y*.09;
 vec3 mouth=mix(vec3(.339,.094,.15),vec3(.755,.27,.30),ramp(top-1.,bot+1.,l.y));
 mouth=mix(mouth,vec3(.998,.571,.527),ramp(bot-h*.46+u*u*5.,bot-h*.46+u*u*5.+thin*1.3,l.y));
 mouth=mix(mouth,vec3(1.,.949,.912),ramp(top+3.+.074*h,top+1.8+.074*h,l.y)*ramp(7.,14.,h)*(1.-rounder));
 vec3 v=mix(skin,mouth,outline*ramp(top-thin*.5,top+thin*.6,l.y)*ramp(bot+thin*.5,bot-thin*.5,l.y));
 float ink=max(line(l.y-top,1.65,thin),line(l.y-bot,1.46,thin))*outline;
 v=mix(v,vec3(.399,.136,.129),ink);
 v=mix(v,vec3(.968,.563,.505),bell(l.y,bot+3.,3.)*bell(l.x,0.,15.)*.45*outline);
 col.rgb=mix(col.rgb,v,mask);return col;
}
vec4 detail(sampler2D page,vec2 p,int which) {
 // Keep the cheek deformation below the eyes and outside the mouth.
 if(articulation.y>0. && p.y>545. && p.y<661.){
   float side=p.x>673.?1.:-1.;
   vec2 cheek=pupil[which*2+(side>0.?1:0)]+vec2(side*49.,95.);
   float puff=bell(p.x,cheek.x,41.)*bell(p.y,cheek.y,34.);
   p.x-=side*8.*articulation.y*puff*ramp(545.,566.,p.y)*ramp(661.,639.,p.y);
 }
 vec4 col=tex(page,p);
 // Shape the existing brow ink in plate space, fading out before the lash and hairline.
 bool right=p.x>673.;
 int idx=which*2+(right?1:0);
 vec2 v=p-pupil[idx];
 float inward=v.x*(right?-1.:1.);
 if(v.y< -52. && v.y> -144. && abs(v.x)<80.){
   float arch=right?expression.y:expression.x;
   float slope=expression.z*16.+min(arch,0.)*24.;
   float height=arch*21.+clamp(inward/44.,-1.,1.)*slope;
   float region=ramp(-144.,-118.,v.y)*ramp(-52.,-73.,v.y)*ramp(80.,48.,abs(v.x));
   col=tex(page,p+vec2(0.,height*region));
 }
 if(v.y>32.&&v.y<100.&&abs(v.x)<76.){
   float m=bell(v.y,62.,20.)*bell(inward,-4.,36.)*ramp(.68,.91,col.r);
   col.rgb=mix(col.rgb,vec3(1.,.32,.35),expression.w*m*.41);
   col.rgb+=vec3(.04,.065,.045)*m*face.x;
 }
 if(p.x>460.&&p.x<852.&&p.y>420.&&p.y<560.)col=moveEye(page,p,col,which);
 if(p.x>580.&&p.x<735.&&p.y>570.&&p.y<673.)col=moveMouth(page,p,col,which);
 return col;
}


// A material-space grade, after the original ink decisions. m is the same point
// on the middle sheet at every yaw. The transfer never changes edge coverage,
// registration, the eye layer, or the response of the physics solver.
vec3 hairTone(vec4 ink,vec2 m,float t,float k){
 if(t<=0. || ink.a<.95 || m.y>852. || ink.r>.64)return ink.rgb;
 // Follow the round fringe and lock boundaries in registration space.
 float arch=min(1.,abs(m.x-658.)/218.);
 float crown=ramp(394.,345.,m.y-13.*arch*arch);
 float nearHair=ramp(481.,445.,m.x)*ramp(558.,427.,m.y+.48*(m.x-430.));
 float tie=ramp(425.,344.,m.x+.043*(m.y-417.))*ramp(851.,667.,m.y);
 float farHair=ramp(841.,857.,m.x)*ramp(572.,433.,m.y);
 float area=1.-(1.-crown)*(1.-nearHair)*(1.-tie)*(1.-farHair);
 // Exclude line ink, skin and bright rim light from the midtone compensation.
 float density=area*ramp(.95,1.,ink.a)*ramp(.043,.132,ink.g)*ramp(.64,.384,ink.r)
              *ramp(-.015,.021,ink.b-ink.g);
 float high=lens(m,vec2(635.,210.),vec2(165.,104.));
 float rim=ramp(795.,861.,m.x)*ramp(213.,304.,m.y);
 float shadow=max(ramp(584.,462.,m.x)*ramp(172.,324.,m.y)*ramp(600.,456.,m.y),ramp(465.,617.,m.y));
 vec3 mid=vec3(-4.22,-3.26,-3.4)-rim*vec3(2.57,2.,1.9)-shadow*vec3(.54,.43,.44);
 vec3 side=mix(vec3(4.85,3.33,4.02)+shadow*vec3(1.12,.83,.99),vec3(7.,5.12,5.48),high);
 side=mix(side,vec3(-3.83,-3.3,-2.02),rim);
 float amount=t<k?smoothstep(0.,k,t):smoothstep(k,1.,t);
 vec3 gain=t<k?mid*amount:mix(mid,side,amount);
 return ink.rgb+gain*(density/255.);
}

// The registered face remains a single draw. Only the y>=614 facing on
// the torso has new coordinates. A trim atlas supplies the original ringlets
// crossing the old coat, never a second pair of eyes.
uniform vec4 torso;
uniform vec4 head;
uniform vec4 wear; // blouse, cardigan, jacket, bolero. Remainder = lab coat.
uniform float drape;
uniform sampler2D ends;
uniform sampler2D blouse;
uniform sampler2D cardigan;
uniform sampler2D jacket;
uniform sampler2D bolero;
vec4 premul(vec4 q){return vec4(q.rgb*q.a,q.a);}
vec4 straight(vec4 q){return vec4(q.rgb/max(q.a,1.e-6),q.a);}
vec4 lockAt(vec2 uv,float row){
 vec2 s=uv-vec2(0.,632.);
 if(s.x<0.||s.x>=1024.||s.y<0.||s.y>337.)return vec4(0.);
 vec2 pos=s+vec2(0.,352.*row);
 if(scale==1. && all(lessThan(abs(fract(pos)-.5),vec2(.00072))))return texelFetch(ends,ivec2(floor(pos)),0);
 return textureLod(ends,pos/vec2(1024.,1056.),max(log2(1./scale),0.));
}
// Neck pivot, placket and armholes. Fabric below the armholes has a small
// trailing spring. Neither ponytail deformation nor hair velocity is sampled.
vec2 torsoRest(vec2 screen,float t){
 // Invert the same warp before sampling the garment and the placket.
 screen.y-=torso.y*min(1.,(1254.-screen.y)*torso.z);
 screen.x-=torso.x*clamp((1254.-screen.y)/510.,0.,1.);
 float dx=screen.x-634.,y=screen.y;
 float chest=ramp(704.,891.,y);
 float neck=1.-ramp(695.,801.,y);
 float hem=ramp(835.,1176.,y);
 float side=ramp(93.,312.,abs(dx));
 float seat=1.-ramp(855.,1274.,y);
 float xTurn=t*mix(-.85,12.8-6.*side,chest);
 float yTurn=t*(-7.6+1.9*side)*seat;
 float z=head.y;
 float arm=side*ramp(748.,910.,y);
 vec2 away=vec2(xTurn,yTurn);
 away.x+=2.15*head.z*seat+.012*dx*head.w*seat;
 away.x+=neck*sin(z)*(34.-(y-592.));
 away.y+=neck*(sin(z)*dx-head.x*.37);
 away.y+=(-10.52*head.w-2.44*head.w*side+dx*.0023*head.z)*seat;
 away.x+=drape*hem*(.75+.44*side);
 away.y+=drape*.17*arm*sign(dx)*seat;
 return screen-away;
}
vec4 dye(sampler2D layer,vec2 uv){
 // Uploaded in premultiplied alpha to keep the sleeve clean after downsampling.
 if(scale==1.&&all(lessThan(abs(fract(uv)-.5),vec2(.00072))))return texelFetch(layer,ivec2(floor(uv)),0);
 return textureLod(layer,uv/vec2(1024.,640.),max(log2(1./scale),0.));
}
float hemWeight(float edge,float y){
 if(edge<=0. || edge>=1.)return clamp(edge,0.,1.);
 return smoothstep(-.155,.155,edge*1.31-.155-y);
}
vec4 dressed(vec4 coat,vec2 base,vec2 a,vec2 b,vec2 c,float t,float k){
 float nonCoat=dot(wear,vec4(1.));
 if(nonCoat<1.e-5||b.y<650.)return coat;
 // Follow the active plate to the jaw. The middle sheet alone is a poor
 // coverage test where the side-view ponytail has swung above the trim.
 vec2 locus=t<k?mix(a,b,t/k):mix(b,c,(t-k)/(1.-k));
 float chin=t<k?mix(636.,664.,t/k):mix(664.,666.,(t-k)/(1.-k));
 float core=ramp(566.,580.,locus.x)*ramp(709.,695.,locus.x);
 float edge=max(665.,max(665.+core*(38.-.43*abs(locus.x-chin)),
        665.+42.*ramp(430.,397.,locus.x)+91.*ramp(372.,287.,locus.x)));
 if(locus.y<=edge)return coat;
 vec4 hair;
 if(t<k)hair=mixInk(lockAt(a,0.),lockAt(b,1.),t/k,b,1.);
 else hair=mixInk(lockAt(b,1.),lockAt(c,2.),(t-k)/(1.-k),b,0.);
 hair.rgb=hairTone(hair,b,t,k);
 vec2 sheet=torsoRest(base,t)-vec2(120.,614.);
 float y=clamp((sheet.y-32.)/632.,0.,1.);
 y=clamp(y+.047*ramp(96.,366.,abs(sheet.x-514.))*(1.-y),0.,1.);
 // A single continuous partition, not four independently eased fades.
 vec4 z;
 z.w=hemWeight(wear.w,y);
 z.z=hemWeight(wear.z+wear.w,y);
 z.y=hemWeight(wear.y+wear.z+wear.w,y);
 z.x=hemWeight(nonCoat,y);
 float amount=z.x;
 if(amount<1.e-5)return coat;
 vec4 w=max(z-vec4(z.yzw,0.),vec4(0.))/amount;
 vec4 cloth=vec4(0.);
 if(sheet.x>=0.&&sheet.x<1024.&&sheet.y>=0.){
  sheet.y=min(639.4,sheet.y);
  if(w.x>0.)cloth+=w.x*dye(blouse,sheet);
  if(w.y>0.)cloth+=w.y*dye(cardigan,sheet);
  if(w.z>0.){
    // Conference blazer only. Keep the painted neck on the jaw pivot.
    // Ease out into the shoulder seam without moving the head or hair.
    vec2 cut=sheet-vec2(4.+t*3.,0.);
    // Ease width in above the seam and let the sleeve hang below it.
    float span=abs(cut.x-512.);
    float shoulder=ramp(93.,204.,cut.y);
    cut.y-=11.*ramp(126.,326.,span)*ramp(90.,168.,cut.y)*ramp(395.,218.,cut.y);
    cut.x+=sign(cut.x-512.)*9.*bell(span,104.,93.)*ramp(224.,458.,cut.y)*ramp(632.,505.,cut.y);
    cut.x=512.+(cut.x-512.)*mix(1.,.875,shoulder);
    vec4 fabric=dye(jacket,cut);
    // Sharpen the illustrated seams locally, preserving the transparent contour.
    vec3 meanInk=(dye(jacket,cut+vec2(3.,0.)).rgb+dye(jacket,cut-vec2(3.,0.)).rgb+
                  dye(jacket,cut+vec2(0.,3.)).rgb+dye(jacket,cut-vec2(0.,3.)).rgb)*.25;
    float tailoring=ramp(119.,202.,cut.y)*ramp(319.,220.,abs(cut.x-512.));
    fabric.rgb=clamp(fabric.rgb+.6*tailoring*(fabric.rgb-meanInk),vec3(0.),vec3(fabric.a));
    float placket=abs(cut.x-509.)-mix(83.,63.,ramp(185.,413.,cut.y))-11.*ramp(484.,634.,cut.y);
    float seam=bell(placket,-7.,9.)*ramp(166.,226.,cut.y);
    float collar=bell(abs(cut.x-512.),81.,19.)*ramp(203.,119.,cut.y);
    fabric.rgb*=1.-vec3(.12,.15,.14)*(seam+collar);
    float jawX=locus.x-chin;
    float depth=locus.y-703.+.43*abs(jawX);
    float under=bell(jawX,0.,87.)*ramp(80.,5.,depth)*ramp(160.,90.,cut.y);
    float lockShade=bell(abs(locus.x-636.)-123.,0.,14.)*ramp(854.,761.,locus.y);
    fabric.rgb*=1.-vec3(.13,.235,.21)*under-vec3(.09,.12,.1)*lockShade;
    cloth+=w.z*fabric;
  }
  if(w.w>0.)cloth+=w.w*dye(bolero,sheet);
 }
 vec4 fore=premul(hair);
 // Tail behind the upper arm. Both temple strands over the neckline.
 vec4 dressedPx=(b.x<393. && b.y>722.) ?
     (cloth+fore*(1.-cloth.a)):(fore+cloth*(1.-fore.a));
 return straight(mix(premul(coat),dressedPx,amount*ramp(edge,edge+9.,locus.y)));
}

void main(){
 float t=param.x,k=param.y;
 vec2 base=vec2(gl_FragCoord.x/scale,param.w-gl_FragCoord.y/scale);
 vec2 a=base+uf,b=base+um,c=base+us;
 vec4 outp;
 if(t<k)outp=mixInk(detail(frontPlate,a,0),detail(keyPlate,b,1),t/k,b,1.);
 else outp=mixInk(detail(keyPlate,b,1),detail(sidePlate,c,2),(t-k)/(1.-k),b,0.);
 outp.rgb=hairTone(outp,b,t,k);
 if(control.w==1.)outp=tex(frontPlate,a);
 if(control.w==2.)outp=tex(keyPlate,b);
 if(control.w==3.)outp=tex(sidePlate,c);
 color=dressed(outp,base,a,b,c,t,k);
}
`;
function eq(p,d){
 if(!d)return {}
 // Only reuse non-equilibrium swish. The resting displacement is in the registered art.
 const drive=3.8*(p.z||0)+2.5*p.x+2.65*(p.body||0),h=p.hair??1
 return {...d,mid:d.mid-.296*drive*h,tip:d.tip-(.296*1.36+.108)*drive*h,lock:d.lock-.237*drive*h,fringe:d.fringe-.035*drive*h}
}
// Decode only the three known RGBA8 noninterlaced plates to avoid
// premultiplication and colour conversion on WebKit's image upload path.
async function plate(blob,width=1254,height=1254){
 const a=new Uint8Array(await blob.arrayBuffer()),v=new DataView(a.buffer)
 const w=v.getUint32(16),h=v.getUint32(20)
 if(v.getUint32(0)!==0x89504e47||w!==width||h!==height||a[24]!==8||a[25]!==6||a[28]!==0)throw Error('Unexpected RGBA8 plate dimensions')
 let chunks=[]
 for(let i=8;i<a.length;){
  const l=v.getUint32(i),type=v.getUint32(i+4)
  if(type===0x49444154)chunks.push(a.subarray(i+8,i+8+l))
  i+=l+12
 }
 const q=new Uint8Array(await new Response(new Blob(chunks).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer())
 const stride=4*w,p=new Uint8Array(h*stride)
 if(q.length!==p.length+h)throw Error('Truncated source plate')
 const paeth=(a,b,c)=>{const d=a+b-c,x=Math.abs(d-a),y=Math.abs(d-b),z=Math.abs(d-c);return x<=y&&x<=z?a:y<=z?b:c}
 let i=0,off=0
 for(let y=0;y<h;y++){
  const f=q[i++];if(f>4)throw Error('Unknown PNG filter')
  for(let x=0;x<stride;x++,off++){
   const l=x>=4?p[off-4]:0,t=y?p[off-stride]:0,c=y&&x>=4?p[off-stride-4]:0
   p[off]=q[i++]+(f===0?0:f===1?l:f===2?t:f===3?((l+t)>>1):paeth(l,t,c))
  }
 }
 return p
}

// Coordinates on registered plates. Each eye keeps its own curvature and
// forelock occlusion ceiling. Four floating channels, not a baked second face.
const lids=[
 [472,590,495,490,545.5,501,
  [494,489,478,471,465,461,458,456,456,455,456,458,460,464,469,478,490],
  [495,501,508,515,521,526,530,532,534,535,535,534,533,529,522,511,490],
  [489,468,463,457,449,441,444,448,440,439,439,440,442,446,451,464,485]],
 [799,686,495,489,724.5,501,
  [494,489,480,473,468,463,460,457,455,456,456,457,459,462,466,475,489],
  [495,500,506,514,520,525,529,532,534,535,535,535,534,531,524,511,489],
  [487,474,466,456,449,444,448,456,441,439,439,439,442,444,448,459,483]],
 [509,629,489,487,581.7,498,
  [488,483,475,467,462,459,456,453,452,452,453,454,456,458,464,473,487],
  [490,497,505,513,518,522,526,528,529,530,531,531,529,525,518,505,487],
  [481,460,458,454,445,440,445,449,437,434,434,435,438,440,446,457,476]],
 [828,719,504,502,755.8,507,
  [503,497,485,480,474,470,466,464,463,463,464,466,468,473,482,493,502],
  [504,509,514,520,525,529,532,535,538,539,540,540,539,535,529,519,502],
  [485,478,473,462,457,464,451,447,445,445,446,447,450,452,469,467,485]],
 [518,647,481,481,590.5,489,
  [480,476,469,460,455,450,447,444,443,442,443,444,446,449,456,466,481],
  [481,486,493,502,508,513,516,519,522,523,523,522,519,513,504,496,481],
  [477,455,453,445,440,435,428,435,439,429,426,426,427,433,436,448,471]],
 [832,734,503,493,761.6,505,
  [502,498,488,477,470,464,462,461,460,460,461,463,466,470,477,486,493],
  [504,510,513,517,523,526,529,532,534,537,539,539,538,536,533,523,493],
  [486,476,465,458,466,450,445,443,443,444,444,446,450,452,460,467,480]]
]
function lidData(){
 const data=new Float32Array(6*1254*4)
 function cubic(a,v){
  const i=Math.floor(v),f=v-i,q=j=>a[Math.max(0,Math.min(a.length-1,j))],p=q(i),s=q(i+1)
  return p+(s-p)*f*f*(3-2*f)+.5*f*(1-f)*((s-q(i-1))*(1-f)-(q(i+2)-p)*f)
 }
 for(let j=0;j<6;j++){
  const [x0,x1,outer,inner,cx,cy,upper,lower,guard]=lids[j]
  for(let x=0;x<1254;x++){
   let u=(x+.5-x0)/(x1-x0),t=16*u
   if(u<=0||u>=1)continue
   let top=cubic(upper,t),bottom=cubic(lower,t),ceiling=cubic(guard,t)
   for(let [k,y] of [u,top,bottom,ceiling].entries())data[(1254*j+x)*4+k]=y
  }
 }
 return data
}

async function makeRig(canvas,images,field,mode={},materials=null){
 const gl=canvas.getContext('webgl2',{antialias:false, alpha:true,premultipliedAlpha:false,preserveDrawingBuffer:true,depth:false,stencil:false})
 if(!gl)throw Error('WebGL 2 required')
 // Avoid running the facial shader once per sub-pixel triangle on small canvases.
 // Record exactly the same rasterized offsets in RGBA32F, never a resampled UV map.
 // With no float target the original single pass is the fallback.
 const deferred=!!gl.getExtension('EXT_color_buffer_float') && !mode.opt
 const storeFrag='#version 300 es\n'+String.raw`
 precision highp float;
 in vec2 uf;
 in vec2 um;
 in vec2 us;
 layout(location=0) out vec4 xy;
 uniform vec4 param;
 void main(){xy=vec4(param.x<param.y?uf:us, um);}
 `
 const fullVert='#version 300 es\n'+String.raw`
 void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}
 `
 // Both active drawings use the same middle coordinates. Carry the other
 // two components from the selected endpoint. Outside the mesh use clear alpha.
 const shader=materials ? frag : frag.replace('color=dressed(outp,base,a,b,c,t,k);','color=outp;')
 const resolveFrag=shader.replace('in vec2 uf;\nin vec2 um;\nin vec2 us;',
 'uniform sampler2D coord0;')
 .replace('vec2 a=base+uf',String.raw`
  ivec2 sampleAt=ivec2(gl_FragCoord.xy);
  vec4 first=texelFetch(coord0,sampleAt,0);
  if(first.w > 1e4){color=vec4(0.);return;}
  vec2 uf=first.xy,um=first.zw,us=first.xy;
  vec2 a=base+uf`)
 function link(v,f){
  const program=gl.createProgram()
  for(let [src,type] of [[v,gl.VERTEX_SHADER],[f,gl.FRAGMENT_SHADER]]){
  const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s)
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s))
  gl.attachShader(program,s);gl.deleteShader(s)
 }
 gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program)); return program
 }
 const base=link(vert,deferred?storeFrag:shader)
 const program=deferred?link(fullVert,resolveFrag):base
 gl.useProgram(program)
 const names=['torso','wear','drape','param','head','tail','lock','lead','eyelid','face','expression','articulation','control','scale']
 const lookup=prog=>Object.fromEntries(names.map(k=>[k,gl.getUniformLocation(prog,k)]))
 const baseU=lookup(base),shadeU=lookup(program)
 let offsets=null
 let fb=null,side=0
 if(deferred){
  fb=gl.createFramebuffer()
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb)
  offsets=gl.createTexture()
  gl.activeTexture(gl.TEXTURE4)
  gl.bindTexture(gl.TEXTURE_2D,offsets)
  gl.uniform1i(gl.getUniformLocation(program,'coord0'),4)
  for(let k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.NEAREST)
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,offsets,0)
  gl.bindFramebuffer(gl.FRAMEBUFFER,null)
 }

 // Native decoders run concurrently. Keep source pixels unpremultiplied
 // except for the fabric sheets, which are filtered in premultiplied space.
 const bitmaps=await Promise.all([...images,...(materials||[])].map(async (blob,i)=>{
  if(!(blob instanceof Blob) || blob.type!=='image/webp')return null
  return createImageBitmap(blob,{premultiplyAlpha:i>3?'premultiply':'none',colorSpaceConversion:'none'})
 }))
 const textures=[]
 for(let [j,url] of images.entries()){
  const t=gl.createTexture(),idx=['frontPlate','keyPlate','sidePlate'][j]
  gl.uniform1i(gl.getUniformLocation(program,idx),j)
  gl.activeTexture(gl.TEXTURE0+j);gl.bindTexture(gl.TEXTURE_2D,t)
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE)
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false)
  const blob=url instanceof Blob?url:new Blob([bytes(url)],{type:'image/png'})
  if(bitmaps[j]){
   gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bitmaps[j])
   bitmaps[j].close()
  }else if(typeof DecompressionStream!=='undefined'){
   gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1254,1254,0,gl.RGBA,gl.UNSIGNED_BYTE,await plate(blob))
  }else{
   let image=await createImageBitmap(blob,{premultiplyAlpha:'none',colorSpaceConversion:'none'})
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image)
  image.close()
  }
  for(let axis of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,axis,gl.CLAMP_TO_EDGE)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.generateMipmap(gl.TEXTURE_2D)
  textures.push(t)
 }
 // Slots 5..9 are optional. No head texture is duplicated while dressing.
 if(materials){
  const uniforms=['ends','blouse','cardigan','jacket','bolero']
  if(materials.length!==uniforms.length)throw Error('Incomplete wardrobe')
  for(let [i,blob] of materials.entries()){
   const h=i?640:1056
   const bitmap=bitmaps[3+i],buf=bitmap?null:await plate(blob,1024,h)
   if(i&&buf)for(let k=0;k<buf.length;k+=4)if(buf[k+3]<255){
    const alpha=buf[k+3]/255
    buf[k]=Math.round(alpha*buf[k]);buf[k+1]=Math.round(alpha*buf[k+1]);buf[k+2]=Math.round(alpha*buf[k+2])
   }
   const tex=gl.createTexture(),unit=5+i
   gl.uniform1i(gl.getUniformLocation(program,uniforms[i]),unit)
   gl.activeTexture(gl.TEXTURE0+unit)
   gl.bindTexture(gl.TEXTURE_2D,tex)
   if(bitmap){
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bitmap)
    bitmap.close()
   }else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1024,h,0,gl.RGBA,gl.UNSIGNED_BYTE,buf)
   for(let axis of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,axis,gl.CLAMP_TO_EDGE)
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR)
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR)
   gl.generateMipmap(gl.TEXTURE_2D);textures.push(tex)
  }
 }
 // An incomplete sampler may yield a black rectangle without throwing.
 if(gl.getError()!==gl.NO_ERROR)throw Error('Wardrobe upload failed')
 const lt=gl.createTexture();gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,lt)
 gl.uniform1i(gl.getUniformLocation(program,'lidsTex'),3)
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,1254,6,0,gl.RGBA,gl.FLOAT,lidData())
 for(let k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.NEAREST)
 textures.push(lt)
 const n=Math.round(Math.sqrt(field.length/4))-1
 const vb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,field,gl.STATIC_DRAW)
 gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.SHORT,false,0,0)
 // Keep the full-resolution texture and vertex field. On slow devices
 // change only the index stride, with the last row and column always present.
 const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib)
 let stride=0,count=0
 function grid(step){
  const cells=Math.ceil(n/step)
  const tri=new Uint32Array(cells*((cells+1)*2+1))
  let i=0
  for(let y=0;y<n;y+=step){
   const bottom=Math.min(y+step,n)*(n+1)
   for(let col=0;col<=cells;col++){
    const x=Math.min(col*step,n)
    tri[i++]=y*(n+1)+x
    tri[i++]=bottom+x
   }
   tri[i++]=0xffffffff
  }
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,tri,gl.STATIC_DRAW)
  count=i;stride=step
 }
 gl.disable(gl.BLEND);gl.disable(gl.DITHER);gl.clearColor(0,0,0,0)
 function render(state={},d=null,cfg=mode,weights=null){
  const p={x:0,y:0,z:0,body:0,breath:.5,eyeX:0,eyeY:0,eyeL:1,eyeR:1,smile:0,mouth:0,form:.2,...state}
  const a=eq(p,d),q=Math.max(0,Math.min(1,p.x/10))
  function uniformsOf(prog,uniforms){
   gl.useProgram(prog)
   const u=(k,...v)=>{if(uniforms[k])gl.uniform4f(uniforms[k],...v.map(a=>a||0))}
   u('param',q,.64,n,1254);u('control',cfg.soft||0,cfg.bias,cfg.style,cfg.opt)
   const lift=p.torso?.[1]||0
   u('torso',p.torso?.[0]||0,lift,1/(434-lift),0)
   u('head',p.y,(p.z*.63+p.body*.115)*Math.PI/180,p.body,p.breath-.5)
   if(materials&&weights)u('wear',weights[1],weights[2],weights[3],weights[4])
   else u('wear',0,0,0,0)
   if(uniforms.drape)gl.uniform1f(uniforms.drape,d?.drape||0)
   u('tail',a.mid,a.midY,a.tip,a.tipY)
   u('lock',a.lock,a.lockY,a.sideX,a.sideY)
   u('lead',a.fringe,a.fringeY,a.wind,a.pin)
   u('eyelid',p.eyeX,p.eyeY,p.eyeL,p.eyeR);u('face',p.smile,p.mouth,p.form,p.round);u('expression',p.browL,p.browR,p.sad,p.blush);u('articulation',p.pout,p.cheekPuff??0,0,0)
   if(uniforms.scale)gl.uniform1f(uniforms.scale,canvas.width/1254)
  }
  uniformsOf(base,baseU)
  if(deferred){
   gl.bindFramebuffer(gl.FRAMEBUFFER,fb)
   if(side!==canvas.width){
    side=canvas.width
    gl.activeTexture(gl.TEXTURE4)
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,side,side,0,gl.RGBA,gl.FLOAT,null)
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)
      throw Error('Float coordinate target unavailable')
   }
  }
  gl.viewport(0,0,canvas.width,canvas.height)
  if(deferred)gl.clearBufferfv(gl.COLOR,0,[0,0,0,65535])
  else gl.clear(gl.COLOR_BUFFER_BIT)
  const step=p.sparse ? (canvas.width<=300 ? 6 : canvas.width<=449 ? 3 : 2) : 1
  if(step!==stride)grid(step)
  gl.drawElements(gl.TRIANGLE_STRIP,count,gl.UNSIGNED_INT,0)
  if(deferred){
   gl.bindFramebuffer(gl.FRAMEBUFFER,null)
   uniformsOf(program,shadeU)
   gl.drawArrays(gl.TRIANGLES,0,3)
  }
  return canvas
 }
 function dispose(){if(deferred){gl.deleteProgram(base);gl.deleteFramebuffer(fb);gl.deleteTexture(offsets)}gl.deleteProgram(program);gl.deleteBuffer(ib);gl.deleteBuffer(vb);textures.forEach(t=>gl.deleteTexture(t))}
 return {render,dispose,gl,canvas}
}
function bytes(a){return Uint8Array.from(atob(a.includes(',')?a.slice(a.indexOf(',')+1):a),c=>c.charCodeAt(0))}
export { makeRig }

