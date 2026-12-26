'use strict';
const lamps=lib+`
uniform sampler2D formMap,paintMap,normalMap;
uniform vec2 lamp;
uniform sampler2D ageMap,stockMap;
uniform vec2 patina;
out vec4 finalColor;
float height(vec2 p){
  return dot(textureLod(formMap,p,0.).rg,vec2(52.,52./255.));
}
// Soft shadows from a finite source. Near blockers keep their sharp contact edge.
float visibility(vec2 here,float z,vec3 L){
  float horizon=0.;
  float slope=L.z/max(length(L.xy),.0001);
  vec2 stepuv=normalize(L.xy+vec2(.0001))/SIZE;
  for(int i=1;i<=29;i++){
    float s=float(i),dist=s*(.57+.119*s);
    float h=height(here+stepuv*dist)-z-.73;
    float angle=h/dist-slope;
    horizon=max(horizon,smoothstep(-.30,.16,angle)*smoothstep(0.,2.8,h));
  }
  return 1.-.94*horizon;
}
vec3 fresnel(vec3 base,float c){
  float u=1.-clamp(c,.0,1.);
  return mix(base,vec3(1.),u*u*u*u*u);
}
// Tangent and bitangent roughness diverge on turned metal.
vec3 directGGX(vec3 N,vec3 T,vec3 L,vec3 V,vec3 F,float rough,float stretch){
  float NoL=sat(dot(N,L)),NoV=max(dot(N,V),.035);
  vec3 H=normalize(V+L);
  vec3 B=normalize(cross(N,T));
  float a=rough*rough;
  float ax=max(.025,a*(1.+stretch)),ay=max(.035,a*(1.-stretch));
  float D=1./(PI*ax*ay*sq(sq(dot(T,H)/ax)+sq(dot(B,H)/ay)+sq(sat(dot(N,H))))+.00008);
  float mask=.5/max(.03,NoL*mix(NoV,1.,a)+NoV*mix(NoL,1.,a));
  return fresnel(F,dot(V,H))*min(18.,D)*mask*NoL;
}
vec3 lighting(vec3 R,vec3 L,float rough){
  vec3 side=normalize(cross(L,vec3(0.,1.,.04)));
  vec3 up=normalize(cross(L,side));
  float h=dot(R,up),w=dot(R,side);
  float hot=smoothstep(.22,.96,dot(R,L));
  float lampA=bell(h,.32+rough*.58)*bell(w,.099+rough*.62)*hot;
  float lampB=bell(h,.18+rough*.40)*bell(w-.23,.044+rough*.32)*hot;
  float ceiling=bell(R.y+.49,.18+rough*.2)*(.24+.67*smoothstep(-.5,.87,R.z));
  float floorLight=bell(R.y-.62,.14+rough*.32);
  float blue=bell(R.x-.77,.14+rough*.2)*bell(R.z-.41,.27+rough*.23);
  float key=bell(R.y+.9,.29)*bell(R.x+.27,.14);
  vec3 env=vec3(.058,.046,.039)+vec3(.16,.16,.17)*max(R.z,0.);
  env+=vec3(.77,.68,.49)*ceiling+vec3(.43,.29,.22)*floorLight;
  env+=vec3(.54,.91,1.22)*blue+vec3(1.7,1.45,.95)*key;
  env+=vec3(1.,.78,.42)*(lampA*3.4+lampB*1.6)/(rough*2.+.45);
  return env;
}
vec3 film(vec3 light){
  vec3 x=max(vec3(.0),light);
  x=x*(2.34*x+.075)/(x*(2.1*x+.78)+.17);
  return pow(clamp(x,vec3(0.),vec3(1.)),vec3(.455));
}
void main(){
  vec2 st=vec2(uv.x,1.-uv.y);
  vec2 p=st*SIZE;
  vec4 c=texture(paintMap,st),geo=texture(normalMap,st);
  float kind=round(textureLod(formMap,st,0.).b*8.);
  float z=height(st);
  float access=geo.z;
  vec2 xy=geo.xy*2.-1.;
  vec4 scar=texture(ageMap,st);
  vec4 stock=texture(stockMap,st);
  float w=patina.x;
  float sampleWeight=.25+.75*smoothstep(-.14,.91,w);
  float relief=stock.a-.5;
  float wear=smoothstep(.90,1.12,scar.r+.45*w)*w;
  float oxide=smoothstep(.63,1.0,scar.g+.27*w)*w;
  float cutmark=smoothstep(.06,.68,scar.b+.06*w)*sqrt(w);
  float tear=smoothstep(.66,.93,scar.b)*sqrt(w);
  float depth=.47*wear+1.24*cutmark+1.25*tear+.28*oxide-relief*w*.43;
  vec2 slope=vec2(dFdx(depth),-dFdy(depth));
  if(kind!=GLASS){
    xy+=slope*.72;
    c.a=clamp(c.a+.27*oxide+.24*cutmark-(relief*.41-.05)*sampleWeight,.16,.91);
    access*=1.-tear*.53;
    if(kind==WOOD){
      c.rgb=mix(c.rgb,stock.rgb,sampleWeight);
      c.rgb=mix(c.rgb,vec3(.82,.59,.31)*(1.+relief),sat(.57*wear+.98*cutmark-.83*tear));
      c.a+=.12*wear;
    }else if(kind==HIDE){
      c.rgb=mix(c.rgb,stock.rgb,sampleWeight);
      c.rgb=mix(c.rgb,vec3(.61,.43,.22)*(1.+relief*.91),sat(.63*wear+cutmark*.88-.66*tear));
      c.a-=.16*wear;
    }else if(kind==METAL||kind==STEEL){
      c.rgb=mix(c.rgb,stock.rgb,sampleWeight);
      c.rgb*=1.-w*(.014+scar.a*.13);
      c.rgb=mix(c.rgb,vec3(.124,.382,.312)*(1.+relief),oxide*.94);
      c.rgb=mix(c.rgb,vec3(.985,.842,.61),sat(.6*wear+.99*cutmark-.81*tear));
      c.rgb*=1.-tear*.42;
      c.a-=.12*wear;
    }
    c.a=clamp(c.a,.135,.98);
  }
  vec3 N=normalize(vec3(xy,sqrt(max(.002,1.-dot(xy,xy)))));
  vec3 V=normalize(vec3((SIZE*.5-p)/3000.,1.));
  vec3 ray=vec3((lamp-.5)*vec2(1.9,1.65)-.64*(st-.5),.64-z/430.);
  vec3 L=normalize(ray);
  float dist=length((st-lamp)*vec2(1.15,.88));
  float flux=2.22/(.70+dist*dist*2.61);
  float shadow=visibility(st,z,L);
  float nl=max(dot(N,L),0.);
  float nv=max(dot(N,V),.0);
  vec3 R=reflect(-V,N);
  vec3 tint=vec3(1.0,.811,.604);
  float rough=c.a;
  vec3 albedo=pow(c.rgb,vec3(2.2));
  vec3 color=vec3(.0);
  if(kind==GLASS){
    vec2 a=(p-CENTER)/174.;
    float r=length(a);
    vec3 mirrored=normalize(vec3(R.xy*1.45,R.z));
    vec3 image=normalize(vec3((lamp-.5)*1.48,.9));
    vec2 delta=mirrored.xy-image.xy;
    vec2 axis=normalize(vec2(.95,.31));
    vec2 field=vec2(dot(delta,axis),dot(delta,vec2(-axis.y,axis.x)));
    float spread=exp(-dot(field,field)*5.5);
    float reflection=(1.-smoothstep(.052,.073,abs(field.x)))*(1.-smoothstep(.25,.28,abs(field.y)));
    float window=reflection+bell(field.x+.176,.029)*bell(field.y,.3);
    float ghost=bell(field.x+.18,.18)*bell(field.y+.005,.41);
    float glow=smoothstep(.5,.98,r);
    float away=sat(dot(a,normalize(-L.xy+vec2(.001))));
    float rim=(.4+away)*bell(r-.951,.011);
    color=albedo*(.84+.37*shadow)*(.68+.74*access);
    color+=vec3(.012,.024,.036)*glow;
    color+=tint*(rim*.08+window*.09+pow(spread,14.)*.58+spread*.021)*(.12+1.08*glow);
    color+=vec3(.28,.53,.80)*ghost*(glow*.17+.014);
    color+=vec3(.53,.30,.12)*bell(r-.993,.006)*sq(away)*shadow;
    color+=vec3(.11,.125,.16)*bell(r-.918,.004)*sq(away);
  }else{
    bool conductor=kind==METAL||kind==STEEL;
    vec3 F=conductor?albedo:vec3(.038);
    vec2 tg=kind==METAL&&p.y<485.?normalize(vec2(-(p.y-CENTER.y),p.x-CENTER.x)):vec2(1.,.0);
    vec3 T=normalize(vec3(tg,-dot(tg,N.xy)/max(N.z,.025)));
    float stretch=kind==METAL?.61:kind==WOOD?.25:0.;
    vec3 ambient=vec3(.205,.203,.226)*(.72+.28*N.z);
    ambient+=max(.0,dot(N,normalize(vec3(.6,.4,.7))))*vec3(.039,.062,.083);
    float S=shadow*(.69+.31*access);
    if(conductor){
      vec3 env=lighting(R,L,rough);
      color=env*fresnel(F,nv)*access*(.44+.56*shadow);
      color+=tint*flux*nl*F*(.135+rough*.19)*S;
      float facing=sat(dot(normalize(p-CENTER),normalize(L.xy+vec2(.0001))));
      float stripe=pow(facing,46.)*.82+pow(facing,440.)*1.72;
      float rim=length(p-CENTER);
      float cut=smoothstep(173.,180.,rim)*(1.-smoothstep(225.,230.,rim));
      color+=F*tint*stripe*cut*S*flux*max(.0,.65-rough)*2.;
    }else{
      color=albedo*(ambient*access+tint*flux*nl*S);
      float dielectric=kind==HIDE?.34:.53;
      color+=fresnel(F,nv)*lighting(R,L,rough)*access*dielectric*(.12+.34*shadow);
    }
    vec3 spec=directGGX(N,T,L,V,F,rough,stretch);
    color+=spec*tint*flux*S*(conductor?.48:kind==HIDE?.26:.29);
    if(kind==WOOD){
      vec3 Nc=normalize(mix(N,vec3(0.,0.,1.),.085));
      vec3 lacquer=directGGX(Nc,T,L,V,vec3(.044),.27,.0);
      color+=lacquer*flux*S*tint*.33*(1.-.86*wear-.13*tear)+vec3(.007,.005,.002)*sat(N.y)*access;
    }
    color+=vec3(.067,.029,.008)*max(.0,dot(N,-L))*(.21+access*.79);
  }
  vec2 e=(st-.5)*1.32;
  color*=1.-.45*dot(e,e);
  vec3 outColor=film(color);
  float grain=(noise2(gl_FragCoord.xy)-.5)*.009;
  finalColor=vec4(outColor+grain,1.);
}
`;
