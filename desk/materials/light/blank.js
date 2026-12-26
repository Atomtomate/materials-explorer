'use strict';
const vertex=`#version 300 es
precision highp float;
out vec2 uv;
void main(){
  uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
  gl_Position=vec4(uv*2.-1.,0.,1.);
}`;
const lib=`#version 300 es
precision highp float;
precision highp int;
in vec2 uv;
const vec2 SIZE=vec2(900.,600.),CENTER=vec2(450.,269.);
const float PI=3.14159265359,TAU=6.28318530718;
float sat(float t){return clamp(t,0.,1.);}
float sq(float t){return t*t;}
float bell(float x,float w){return exp(-sq(x/w));}
float noise2(vec2 x){
  vec3 p=fract(x.xyx*vec3(.1031,.1030,.0973));
  p+=dot(p,p.yzx+33.33);
  return fract((p.x+p.y)*p.z);
}
uniform sampler2D noiseTiles;
float value(vec2 x){
  vec2 i=floor(x),f=fract(x);
  f=f*f*(3.-2.*f);
  return textureLod(noiseTiles,(i+f+.5)/1024.,0.).r;
}
float fBm(vec2 x){
  return .49*value(x)+.27*value(x*2.15+11.7)+.16*value(x*4.52+76.3)+.08*value(x*9.34);
}
const float WOOD=1.,HIDE=2.,METAL=3.,GLASS=4.,LACQUER=5.,STEEL=6.;
`;
const blank=lib+`
layout(location=0) out vec4 paint;
layout(location=1) out vec4 form;
layout(location=2) out vec4 ageMap;
layout(location=3) out vec4 stockMap;
uniform sampler2D lettering;
uniform sampler2D oak,grip,hide;
vec3 pat;
vec3 rgb;
float h,rough,kind,shade;
vec3 material;
float relief;
float luma(vec3 x){return dot(x,vec3(.29,.57,.14));}
// The difference between the centre and four nearby taps separates shallow
// fibre or pits from the broad light baked into each of the three sheets.
vec3 stock(sampler2D source,vec2 p){
  vec3 c=textureLod(source,p,0.).rgb;
  vec2 step=vec2(2.6,2.6)/vec2(1536.,1024.);
  vec3 mean=.25*(textureLod(source,p+step,0.).rgb+textureLod(source,p-step,0.).rgb+
     textureLod(source,p+vec2(step.x,-step.y),0.).rgb+textureLod(source,p-vec2(step.x,-step.y),0.).rgb);
  relief=luma(c-mean);
  return c;
}
float chamfer(vec2 p,vec2 extent,float rad){
  vec2 d=abs(p)-extent+rad;
  return length(max(d,0.))+min(0.,max(d.x,d.y))-rad;
}
float clipRect(vec2 p,vec2 e,float cut){
  vec2 a=abs(p)-e;
  return max(max(a.x,a.y),(a.x+a.y+cut)*.7071);
}
float bead(float x,float c,float r){
  float t=1.-sq((x-c)/r);
  return sqrt(max(0.,t));
}
float inset(float x,float a,float b,float w){
  return smoothstep(a-w,a+w,x)*(1.-smoothstep(b-w,b+w,x));
}
void brass(vec2 p,float z,float wear,float touch,float brush){
  float l=fBm(p*.18+pat.br);
  float oxid=fBm(p*.059+21.4);
  float spot=value(p*1.1);
  float pits=smoothstep(.77,1.,spot);
  float ditch=clamp(wear*(1.08-touch*.66),0.,1.);
  float dirt=sat(.13+.68*(oxid-.5)+.57*(l-.5)+ditch*.47-touch*.23);
  float emerald=smoothstep(.64,.805,oxid*.56+l*.24+ditch*.49+pits*.19-.04);
  float marks=pat.b*.31+pits*.19;
  h=z+brush*.029-pits*.055+(l-.5)*.07;
  kind=METAL;
  rough=clamp(.24+.27*dirt+.17*ditch-.085*touch+.34*marks+brush*.08+.07*(spot-.5),.136,.92);
  rgb=mix(vec3(.94,.753,.456),vec3(.34,.214,.108),dirt*.97);
  rgb=mix(rgb,vec3(.15,.295,.242),emerald*.21);
  rgb*=1.+brush*.098+(l-.5)*.115+(spot-.5)*.061;
  shade*=1.-.23*ditch-.30*marks;
}
void screw(vec2 q,float r,float a,float base){
  float d=length(q)/r;
  if(d>1.3)return;
  float slot=abs(dot(q,vec2(sin(a),cos(a))));
  float minus=(1.-smoothstep(.085*r,.14*r,slot))*(1.-smoothstep(.77,.94,d));
  if(d>1.){
    h=base-.72+smoothstep(1.,1.3,d)*.78;
    rgb*=.55+.45*smoothstep(1.,1.24,d);return;
  }
  float cap=1.-smoothstep(.81,1.,d);
  brass(q+23.,base+.6+cap*1.3+1.25*(1.-sq(d))-minus*1.5,minus,.4+cap*.4,.04);
  rgb=mix(rgb,vec3(.77,.705,.566),.58);
  kind=STEEL;
  shade*=1.-.84*minus;
}
void timber(vec2 p,float d){
  vec2 ap=abs(p-SIZE*.5);
  bool stile=ap.x-325.>ap.y-247.;
  vec2 grain=stile?vec2(p.y,p.x):p;
  float joint=abs(ap.x-ap.y-78.);
  vec2 map;
  if(stile){
    // The stiles are separate pieces. Keep the knotted part and chipped
    // shoulders of the lower two fronts, avoiding the drawer pulls.
    map=p.x<450.?vec2(.028+p.y*.00108,.636-p.x*.00234):
                vec2(.705-p.y*.00110,.727+(900.-p.x)*.00215);
  }else{
    map=p.y<300.?vec2(.033+p.x*.00073,.127+p.y*.00142):
                vec2(.693-p.x*.00071,.526+(p.y-526.)*.00114);
  }
  vec3 raw=stock(oak,map);
  material=raw*vec3(.92,.93,.95)+vec3(.012,.009,.006);
  float curl=fBm(grain*vec2(.018,.034));
  float pore=value(grain*vec2(.25,1.3)+curl*vec2(.5,2.1));
  float grainStrength=raw.r-.48;
  rgb=mix(vec3(.109,.055,.033),vec3(.51,.246,.096),sat(raw.r*.79+curl*.23));
  rgb*=.91+pore*.17;
  rough=.33+.24*(1.-raw.r)+.1*(pore-.5);
  kind=WOOD;shade=.91;
  float cove=.6+5.25*bead(d,15.,7.)+1.52*bead(d,24.,1.7);
  h=14.+cove+(curl-.5)*.26+pore*.052+grainStrength*.27+relief*.62-pat.b*.07;
  if(d<9.){
    h=8.+7.*smoothstep(0.,9.,d)+2.*bead(d,5.,2.2);
    rgb*=.74;
  }
  if(d>25.)h-=1.3*bell(d-27.5,1.2);
  if(d>37.)h-=smoothstep(37.,53.,d)*.6;
  h+=2.6*bead(d,91.,6.4)-1.4*bell(d-84.,1.);
  float marquetry=1.-smoothstep(.8,2.,abs(d-29.));
  rgb=mix(rgb,vec3(.10,.056,.031),marquetry);
  material*=1.-.56*marquetry;
  if(abs(d-5.8)<1.17||abs(d-30.7)<.64||abs(d-84.)<.6){
    brass(p,h+.62,.3,.38,(pore-.5)*.42);
  }
  h-=(1.-smoothstep(.2,1.4,joint))*1.4;
  shade*=.32+.68*smoothstep(.0,.9,joint);
}
void leather(vec2 p,float d){
  vec2 v=p*vec2(.172,.25);
  v+=vec2(value(p*.10),value(p*.103+26.2))*.61;
  vec2 a=floor(v),b=fract(v);
  float d1=9.,d2=9.;
  for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){
    vec2 k=vec2(float(i),float(j));
    vec2 l=k+vec2(noise2(a+k),noise2(13.-a-k))*.93-b;
    float sqr=dot(l,l);
    d2=min(d2,max(d1,sqr));d1=min(d1,sqr);
  }
  float valley=1.-smoothstep(.005,.175,sqrt(d2)-sqrt(d1));
  float pores=value(p*1.24);
  float stain=fBm(p*.029);
  float flesh=fBm(p*.31);
  float fold=fBm(p*.011);
  float edge=smoothstep(-43.,-8.,d);
  vec2 map=(p-vec2(110.,47.))/vec2(680.,506.);
  vec3 raw=stock(hide,.024+.952*map);
  float fibre=smoothstep(.018,.11,raw.r-raw.g);
  material=mix(raw*vec3(.56,1.29,1.52)+vec3(.009,.042,.054),raw*vec3(1.37,1.12,.93),fibre);
  h=3.1+(1.-d1)*.13+(1.-valley)*.17+(flesh-.48)*.23+pores*.04+fold*.75-1.6*edge+relief*1.74;
  kind=HIDE;
  rgb=mix(vec3(.048,.116,.111),vec3(.082,.325,.31),sat(stain+.26*fold-.02));
  rgb*=.97-.20*valley+.24*(pores-.5)+.24*(flesh-.5);
  rough=.56+valley*.12+(1.-stain)*.19-.11*edge;
  // Embossed frame, burnished stitch wells and gilded corner tooling.
  float rib=bead(d,-21.,2.4)+bead(d,-34.,1.45);
  h+=rib*.56;
  h-=bell(d+26.,1.95)*.75;
  float gold=max(pat.g,max(1.-smoothstep(.42,.91,abs(d+21.)),1.-smoothstep(.27,.75,abs(d+34.))));
  if(gold>.16){
    float open=gold*(.72+.28*pores);
    brass(p,h+.55*open,.27,.25,pores-.5);
    shade*=.59+open*.22;
  }
  bool top=abs(p.y-300.)-250.>abs(p.x-450.)-338.;
  float stitch=fract(dot(p,top?vec2(1.,0.):vec2(0.,1.))/7.4);
  if(abs(d+26.)<2.1&&abs(stitch-.5)<.37){
    float z=bead(d+.52*(stitch-.5),-26.,.88)*(1.-smoothstep(.26,.37,abs(stitch-.5)));
    h+=z*.8;
    rgb=mix(rgb,vec3(.53,.384,.215),z);
  }
  shade*=.72+.28*smoothstep(0.,28.,-d);
}
void ring(vec2 p,float r,float a){
  float v=229.-r;
  float grooves=sin(r*6.28*1.25)+.36*sin(12.37*r);
  float thread=fract(a*184./TAU+r*.035);
  float knurl=smoothstep(.17,.43,thread)*(1.-smoothstep(.69,.86,thread));
  // Radial turned stock. Each nested moulding has a different cut and finish.
  float z=9.+smoothstep(-2.,1.,v)*7.+5.*bead(v,6.,5.6);
  z+=2.*bead(v,13.2,1.55);
  z+=smoothstep(15.,17.8,v)*5.5;
  z+=1.5*bead(v,28.,11.1);
  z+=1.75*bead(v,41.,1.9);
  z-=smoothstep(42.,44.,v)*3.2;
  z+=5.2*bead(v,51.4,4.2);
  z+=smoothstep(54.,55.,v)*-3.;
  float wear=sat(.78*bell(v-11.7,1.9)+.49*bell(v-15.5,1.4)+.48*bell(v-41.7,1.4)+.26*bell(v-53.,2.));
  float milled=inset(v,2.,10.4,.6);
  z+=milled*(1.04*knurl-.49);
  float band=sat(milled*.8+.78*bell(v-36.,4.)+.7*bell(v-52.,2.));
  float polishing=grooves*.37+.5*value(vec2(r*4.,a*12.));
  brass(p,z,wear+.33*milled*(1.-knurl),band,polishing);
  float marks=abs(fract(a*180./TAU+.5)-.5);
  float stop=abs(fract(a*36./TAU+.5)-.5)<.06?27.7:22.1;
  float notch=inset(v,18.,stop,.45)*(1.-smoothstep(.065,.139,marks));
  h-=notch*.53;
  rgb*=1.-notch*.82;
  if(v>42.4&&v<47.8){
    float glyph=max(pat.g,(1.-smoothstep(.073,.155,marks))*smoothstep(44.,47.,v));
    rgb=mix(vec3(.068,.090,.079),vec3(.87,.64,.34),glyph);
    h+=glyph*.27;
    rough=.36;kind=glyph>.48?METAL:LACQUER;
  }
  // 12 countersunk bronze fasteners around the base ring.
  float seg=round((a-.2618)*12./TAU);
  float at=seg*TAU/12.+.2618;
  vec2 q=p-CENTER-vec2(cos(at),sin(at))*198.3;
  float dist=length(q);
  if(dist<8.){
    brass(p,22.7+bead(dist,6.7,1.3)*.65,.3,.5,polishing);
    screw(q,5.1,seg*2.06+.34,22.78);
  }
}
void lens(vec2 p,float r){
  kind=GLASS;rough=.096;
  float e=r/174.;
  h=9.+(1.-sq(e))*27.5-2.2*smoothstep(.95,1.,e);
  rgb=pat;
  shade*=1.-.45*smoothstep(.84,1.,e);
}
void plaque(vec2 p,float d){
  float edge=-d;
  float z=17.+4.8*smoothstep(0.,4.,edge)+1.05*bead(edge,5.6,1.45)-.78*bell(edge-8.,.72);
  float brush=value(p*vec2(.033,2.7))-.5;
  float distress=sat(.35*bell(edge-7.,1.4)+.18*bell(edge-15.,18.));
  brass(p,z,distress,.4,brush);
  rough=max(.37,rough);
  float writing=pat.r;
  h-=writing*1.25;
  shade*=1.-writing*.91;
  rgb=mix(rgb,vec3(.17,.10,.045),writing);
  if(writing>.6)kind=LACQUER;
  vec2 q=p-vec2(450.,513.);
  q.x-=sign(q.x)*111.;
  screw(q,6.8,p.x>450.?1.21:-.49,21.8);
}
void main(){
  vec2 p=uv*SIZE;
  vec2 q=p-CENTER;
  float r=length(q),a=atan(q.y,q.x);
  float d=chamfer(p-SIZE*.5,vec2(340.,253.),49.);
  float label=clipRect(p-vec2(450.,513.),vec2(133.,29.),14.);
  pat=textureLod(lettering,uv,0.).rgb;
  shade=1.;material=vec3(.5);relief=0.;
  // The lens intersects both the supporting flange and the lower plaque.
  if(label<0.)plaque(p,label);
  else if(r<174.)lens(p,r);
  else if(r<=230.)ring(p,r,a);
  else if(d>0.)timber(p,d);
  else {
    leather(p,d);
    float n=round(a*8./TAU);
    float angle=n*TAU/8.;
    vec2 base=CENTER+246.*vec2(cos(angle),sin(angle));
    float l=length(p-base);
    if(l<17.5&&mod(n,2.)==1.){
      float z=9.+2.5*bead(l,12.5,5.);
      brass(p,z,.33,.13,.0);
      screw(p-base,8.5,n*.507,9.3);
    }
    if(d>-7.3){
      brass(p,6.+2.3*bead(d,-3.3,3.8),.28,.45,.0);
      h+=.17*cos((p.x+p.y)*1.98);
    }
  }
  // Metal stock runs in the direction of the cut. Unwrap the ring into
  // three strips, with each join under one of the countersunk screw heads.
  if(kind==METAL||kind==STEEL){
    vec2 map;
    if(label<0.){
      map=vec2(.14+.72*(p.x-317.)/266.,.067+.175*(p.y-484.)/58.);
    }else if(r<231.){
      float panel=mod((a-.2618)*3./TAU,3.);
      map=vec2(.14+.722*fract(panel),(floor(panel)+.48+(r-198.)*.0092)/3.);
    }else{
      map=vec2(.14+.71*fract((p.x+p.y*.2)/454.),.843+.097*sin(p.y*.025));
    }
    vec3 raw=stock(grip,map);
    material=raw*vec3(1.26,1.31,1.28)+vec3(.046,.032,.02);
    material*=max(.15,min(1.,rgb.r*1.41));
    h+=relief*.41;
  }
  stockMap=vec4(clamp(material,vec3(.01),vec3(.995)),sat(.5+relief*1.42));
  float depth=clamp(h/52.,0.,.99);
  vec2 enc=vec2(floor(depth*255.)/255.,fract(depth*255.));
  paint=vec4(rgb,rough);
  form=vec4(enc,kind/8.,shade);
  // An age map, with one channel each for high traffic, pooled oxide,
  // anisotropic surface cuts and low-frequency stains.
  float flakes=fBm(p*.286);
  float stainMap=fBm(p*.033+.62*flakes);
  float fine=noise2(floor(p*1.65));
  float damage=.06;
  float pool=.0;
  float cuts=kind==GLASS?.0:pat.b;
  if(kind==WOOD){
    float ridge=bell(d-15.,3.1)+bell(d-91.,2.7)+bell(d-27.,1.7)+bell(d-53.,2.);
    float rub=bell(p.y-382.,112.)+bell(p.x-238.,110.)+bell(p.x-734.,66.);
    damage=.69*ridge+.28*sat(rub)+.06;
    pool=bell(d-10.,1.6)+bell(d-31.,1.7);
  }else if(kind==HIDE){
    damage=.76*bell(p.x-179.,28.)*bell(p.y-342.,41.)+.68*bell(p.x-690.,54.)*bell(p.y-418.,46.)+.66*bell(d+27.,3.);
    pool=.14;
  }else if(kind==METAL||kind==STEEL){
    float lipstick=bell(r-195.,6.5)+bell(r-223.,5.);
    float wheel=bell(a-.60,.41)+bell(a-2.85,.51);
    vec2 hnd=abs(p-vec2(450.,513.));
    damage=.39*lipstick+lipstick*.58*wheel+.25*bell(r-177.,3.);
    float at=round((a-.2618)*12./TAU)*TAU/12.+.2618;
    float fastener=length(p-CENTER-vec2(cos(at),sin(at))*198.3);
    float lug=length(abs(p-CENTER)-vec2(173.95));
    pool=.72*bell(r-214.,2.8)+.68*bell(r-229.,2.3)+.79*bell(r-187.,1.9)+.93*bell(fastener-6.,2.7)+.96*bell(lug-10.,3.8)+.15;
    if(label<0.){
      damage=.9*bell(label+3.,2.6)+.76*bell(hnd.x-97.,21.)*bell(hnd.y,16.);
      pool=.88*bell(label+7.,1.6)+.36*bell(hnd.x-110.,12.);
    }
    if(d<0.&&r>230.&&label>0.)damage=.43+.19*sat(p.y/500.);
  }
  float s=flakes*.65+fine*.35;
  ageMap=vec4(sat(damage*.65+.61*s+.66*(stainMap-.5)),sat(pool*.56+.73*stainMap+.46*(flakes-.47)+.14*(fine-.5)),cuts,stainMap);
}
`;
const slopes=lib+`
uniform sampler2D formMap;
uniform vec2 res;
out vec4 baked;
float at(vec2 p){
  return dot(textureLod(formMap,p,0.).rg,vec2(52.,52./255.));
}
void main(){
  vec2 dx=vec2(1./res.x,0.),dy=vec2(0.,1./res.y);
  float s=SIZE.x/res.x;
  vec4 f=textureLod(formMap,uv,0.);
  float height=dot(f.rg,vec2(52.,52./255.));
  vec2 diff=vec2(at(uv+dx)-at(uv-dx),at(uv+dy)-at(uv-dy))/(2.*s);
  vec3 n=normalize(vec3(-diff,1.));
  float ao=0.;
  float seed=noise2(floor(uv*res));
  for(int i=0;i<10;i++){
    float a=(float(i)+seed*.65)*TAU/10.;
    vec2 dir=vec2(cos(a),sin(a));
    float horizon=0.;
    for(int j=0;j<6;j++){
      float r=.80*exp2(float(j)*1.21);
      float z=at(uv+dir*r/SIZE)-height;
      float occ=max(0.,z-.12);
      float contribution=occ*inversesqrt(sq(r)+sq(occ));
      horizon=max(horizon,contribution*(1.-smoothstep(15.,61.,r)));
    }
    ao+=horizon;
  }
  float access=pow(1.-.084*ao,1.39)*f.a;
  baked=vec4(n.xy*.5+.5,access,f.b);
}
`;
