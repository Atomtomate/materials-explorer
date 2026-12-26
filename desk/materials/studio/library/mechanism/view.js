/* WebGL 2 inspection renderer for GaugePreview.state(). The assembly, finish
 * IDs, camera and pose are supplied by the scene. Nothing here edits them. */
(function(root,factory){
  if (typeof module==='object' && module.exports) module.exports=factory(require('../scenes/engine.js'));
  else root.MechanismView=factory(root.Instrument);
})(globalThis, I=>{
  'use strict';
  const shadowSize=1536;
  const radians=d=>d*Math.PI/180;
  const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const unit=v=>v.map(x=>x/Math.hypot(...v));
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  function ray(azimuth,elevation) {
    const a=radians(azimuth),e=radians(elevation);
    return [Math.cos(a)*Math.cos(e),Math.sin(a)*Math.cos(e),Math.sin(e)];
  }
  // Sampled from Blender 5.2.6 AreaLight.temperature_color, linear RGB.
  const blackbody=[
    [2.5201,.6469,.0204],[2.0676,.7693,.1394],[1.7708,.8443,.2722],
    [1.5639,.8925,.4056],[1.4141,.9236,.5337],[1.3008,.9455,.6526],
    [1.2131,.9608,.7622],[1.1439,.9713,.8624],[1.0887,.9783,.9531],
    [1.0426,.9841,1.0353],[1.0056,.9873,1.109],[.9742,.9897,1.1761],
    [.9473,.9916,1.2371],[.9242,.993,1.2926],[.9041,.994,1.343]
  ];
  function kelvin(k) {
    const x=(k-2000)/500, i=Math.min(13,Math.floor(x));
    return blackbody[i].map((v,n)=>v+(blackbody[i+1][n]-v)*(x-i));
  }
  function lights(values,stage) {
    const rig=I.catalog.environments.find(r=>r.id===values['environment.id']);
    const span=stage?.spanMm??I.catalog.hosts.find(h=>h.id===values['scene.host']).full.spanMm;
    const center=stage?.centerMm??[0,0,6];
    const axis=ray(values['light.azimuthDeg'],values['light.elevationDeg']);
    const fill=values['light.fill'], size=values['light.sizeMm'];
    const boxes=[],energy=[];
    function panel(d,radius,width,height,intensity,color) {
      boxes.push(d[0]*radius+center[0],d[1]*radius+center[1],d[2]*radius+center[2],width*.5);
      energy.push(color[0]*intensity,color[1]*intensity,color[2]*intensity,height*.5);
    }
    const key=rig.key;
    panel(axis,span*key.radiusSpans,size,size*key.heightRatio,
          key.wattsPerRadiusMmSquared*values['light.power'],kelvin(values['light.kelvin']));
    for(const light of rig.fillLights) {
      panel(ray(light.azimuthDeg,light.elevationDeg),span*light.radiusSpans,
            light.widthSpans*span,light.heightSpans*span,
            light.wattsPerRadiusMmSquared*fill,light.linearRGB);
    }
    return {axis,boxes,energy,ambient:rig.ambientLinearRGB.map(v=>v*fill)};
  }
  // Keep the key's shadow frustum stable across full and detail camera views.
  function shadowMatrix(axis,origin,radius) {
    const up=Math.abs(axis[1])>.999?[0,0,1]:[0,1,0];
    const x=unit(cross(up,axis)),y=cross(axis,x),z=axis.map(v=>-v);
    const k=1/radius;
    return new Float32Array([
      k*x[0], k*y[0], k*z[0], 0,
      k*x[1], k*y[1], k*z[1], 0,
      k*x[2], k*y[2], k*z[2], 0,
      -k*dot(x,origin),-k*dot(y,origin),-k*dot(z,origin),1
    ]);
  }

  const vs=`#version 300 es
    precision highp float;
    layout(location=0) in vec3 position;
    layout(location=1) in vec3 normal;
    uniform mat4 model,view,projection,lightMatrix;
    out vec3 localPos,worldPos,worldNormal;
    out vec4 lightSpace;
    void main() {
      localPos=position;
      vec4 p=model*vec4(position,1.);
      worldPos=p.xyz;
      worldNormal=mat3(model)*normal;
      lightSpace=lightMatrix*p;
      gl_Position=projection*view*p;
    }`;
  const depthVS=`#version 300 es
    layout(location=0) in vec3 position;
    uniform mat4 model,projection,view;
    void main() { gl_Position=projection*view*model*vec4(position,1.); }`;
  const depthFS=`#version 300 es
    precision highp float;
    void main() {}`;
  const screenVS=`#version 300 es
    out vec2 uv;
    void main() {
      uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
      gl_Position=vec4(uv*2.-1.,0.,1.);
    }`;
  const screenFS=`#version 300 es
    precision highp float;
    in vec2 uv;
    out vec4 pixel;
    uniform highp sampler2D cameraDepth;
    uniform sampler2D grain;
    uniform vec2 offset;
    uniform vec3 light;
    uniform float mist;
    void main() {
      vec2 p=uv-.5;
      float halo=1.-smoothstep(.0,.84,length(p*vec2(1.06,.92)));
      vec3 base=vec3(.039,.058,.052)+vec3(.052,.073,.064)*halo;
      float shadow=0.;
      for (int i=0;i<8;i++) {
        float a=float(i)*2.39996;
        vec2 d=vec2(cos(a),sin(a))*(.2+.11*float(i));
        shadow+=1.-step(.999,texture(cameraDepth,uv+offset+d*.023).r);
      }
      vec2 q=gl_FragCoord.xy/256.;
      float dust=texture(grain,q).r-.5;
      float vapor=texture(grain,uv*vec2(.024,.066)+.42).g;
      float beam=max(0.,dot(p*2.,offset*30.));
      base+=mist*light*(.018+.12*vapor*beam);
      pixel=vec4(base*(1.-shadow*.067)+dust*.014,1.);
    }`;

  const fs=`#version 300 es
    precision highp float;
    in vec3 localPos,worldPos,worldNormal;
    in vec4 lightSpace;
    out vec4 pixel;
    uniform mat4 view,projection,model,lightMatrix;
    uniform vec4 boxes[4],energy[4];
    uniform vec3 ambient,base,oxide;
    uniform vec3 nap;
    uniform vec4 stageFrame;
    uniform vec4 signalFrame;
    uniform vec3 signalFilter,signalSource,signalSpill;
    uniform int stageKind;
    uniform float steam,shadowSpan;
    uniform vec2 size;
    uniform float roughness,metallic,wear,selected;
    uniform int role;
    uniform bool printStyle;
    uniform highp sampler2D cameraDepth;
    uniform highp sampler2DShadow lampDepth;
    uniform highp sampler2D blockers;
    uniform sampler2D grain,tooling,reflector;
    const int FACE=1, HAND=2, IVORY=3, RUBY=4, GLASS=5, SHADOW=6, STEEL=7;
    const int LEATHER=8, EDGE=9, THREAD=10, WOOD=11, GROUND=12;
    const int PETROL=13, BURNER=14, OPTIC=15;
    const int CUFF=2, CABINET=3, STATION=4;
    float sat(float x){return clamp(x,0.,1.);}
    float pow5(float t){float q=t*t;return q*q*t;}
    vec3 displayRGB(vec3 x){
      x=max(x,vec3(0.));
      vec3 film=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);
      return pow(clamp(film,0.,1.),vec3(.454545));
    }
    // Undo the view curve on the resolved reflector image before tinting it.
    vec3 surfaceRGB(vec3 displayColor){
      vec3 y=pow(displayColor,vec3(2.2));
      vec3 a=2.51-2.43*y,b=.03-.59*y;
      return (sqrt(b*b+.56*a*y)-b)/(2.54*a);
    }
    // Orthographic depth differences are linear. Sample the neighbouring
    // surface in millimetres and integrate its obstruction of the hemisphere.
    float contact(vec3 n){
      vec2 uv=gl_FragCoord.xy/size;
      vec3 viewNormal=mat3(view)*n;
      float mmPerPixel=2./(projection[0][0]*size.x);
      float occlusion=0.;
      vec2 ray=vec2(1.,0.);
      const mat2 rotor=mat2(-.73737,.67549,-.67549,-.73737);
      for(int i=0;i<14;i++){
        float r=.15+.16*float(i);
        vec2 shift=ray*(r/mmPerPixel+.7);
        float z=texture(cameraDepth,uv+shift/size).r;
        vec3 delta=vec3(shift*mmPerPixel,(z-gl_FragCoord.z)*2./projection[2][2]);
        float dist=length(delta);
        float blocked=max(0.,dot(delta,viewNormal)/max(.001,dist)-.12);
        occlusion+=blocked/(1.+.21*dist*dist);
        ray=rotor*ray;
      }
      return 1.-min(.73,occlusion*.142);
    }
    float visibility(float facing){
      vec3 q=lightSpace.xyz*.5+.5;
      q.z-=(.00023+.00085*(1.-facing));
      float stepPx=1./float(textureSize(lampDepth,0).x);
      float spread=clamp(boxes[0].w*.041,.65,3.8)*stepPx;
      float light=0.;
      for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++)
        light+=texture(lampDepth,q+vec3(float(i)*spread,float(j)*spread,0.));
      return light/9.;
    }
    // Depth samples share the key's compare texture through a nearest sampler.
    // The blocker distance and the physical lamp width determine the penumbra.
    float softShadow(vec3 normal,float keyDistance) {
      vec3 q=lightSpace.xyz*.5+.5;
      if(any(lessThan(q,vec3(.001)))||any(greaterThan(q,vec3(.999))))return 1.;
      vec3 plane=normalize(mat3(lightMatrix)*normal);
      vec2 slope=-plane.xy*sign(plane.z)/max(.18,abs(plane.z));
      float pixelWidth=1./float(textureSize(blockers,0).x);
      float aperture=boxes[0].w/keyDistance*(stageKind==CABINET?2.5:1.55);
      float radius=(role==GROUND&&stageKind==CUFF?19.:5.)*aperture/shadowSpan;
      float bias=max(.00013,pixelWidth*(.47+length(slope)*.9));
      float sum=0.,count=0.;
      vec2 dir=vec2(1.,0.);
      const mat2 rotor=mat2(-.73737,.67549,-.67549,-.73737);
      for(int i=0;i<7;i++){
        vec2 shift=dir*radius*sqrt(float(i)/6.);
        float dz=q.z+dot(shift,slope)-texture(blockers,q.xy+shift).r;
        if(dz>bias*1.35){sum+=dz;count+=1.;}
        dir=rotor*dir;
      }
      // A subpixel contact edge still benefits from one bilinear comparison.
      q.z-=bias;
      if(count<.5)return texture(lampDepth,q);
      float penumbra=clamp(sum*aperture/count,pixelWidth,12./shadowSpan);
      float phase=texture(grain,gl_FragCoord.xy/256.).b*6.2831853;
      dir=vec2(cos(phase),sin(phase));
      float vis=0.;
      for(int i=0;i<18;i++){
        vec2 shift=dir*penumbra*sqrt((float(i)+.5)/18.);
        vis+=texture(lampDepth,q+vec3(shift,dot(shift,slope)));
        dir=rotor*dir;
      }
      return vis/18.;
    }
    // Cubically interpolated local fields with a one-millimetre lattice.
    vec3 field(vec2 p){
      vec2 t=fract(p);
      return texture(grain,(floor(p)+t*t*(3.-2.*t)+.5)/256.).rgb;
    }
    vec3 emboss(vec3 n,float height){
      vec3 u=dFdx(worldPos),v=dFdy(worldPos);
      vec3 a=cross(v,n),b=cross(n,u);
      float det=dot(a,u);
      vec3 gradient=dFdx(height)*a+dFdy(height)*b;
      float relief=printStyle?.15:1.;
      return normalize(max(abs(det),.0000001)*n-relief*sign(det)*gradient);
    }
    float leatherGrain(vec2 p) {
      vec2 cell=floor(p),f=fract(p);
      float first=10.,second=10.;
      for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
        vec2 neighbour=vec2(i,j);
        vec2 seed=textureLod(grain,(cell+neighbour+.5)/256.,0.).rg;
        vec2 delta=neighbour+.12+.76*seed-f;
        float d=dot(delta,delta);
        second=min(second,max(first,d));
        first=min(first,d);
      }
      float pebble=smoothstep(.02,.38,sqrt(second)-sqrt(first));
      return mix(pebble,.59,smoothstep(.28,1.,length(fwidth(p))));
    }
    void hostSurface(inout vec3 n,inout vec3 color,inout float rough,inout float metal){
      vec2 p=worldPos.xy+vec2(.12,.21)*worldPos.z;
      if(role==LEATHER){
        vec3 fold=field(p/8.9);
        vec3 wrinkle=field(p/1.23+fold.rg);
        vec2 warp=mat2(.912,.410,-.410,.912)*(p+(wrinkle.rg-.5)*vec2(.67,-.81));
        float pebble=leatherGrain(warp/.67);
        vec4 scuff=texture(grain,warp/44.);
        float pores=pebble*.29+wrinkle.r*.51+scuff.b*.2;
        float stain=sat(.5+(fold.g-.5)*.41+(pores-.5)*.81);
        float rub=smoothstep(.68,.99,wrinkle.b)*.31+scuff.a*.55+(.91-abs(n.z))*.74+
                  .39*max(0.,scuff.r-.51);
        color=mix(base*vec3(.96,1.16,1.35)*(.44+stain*1.12),nap,sat(wear*max(rub,0.)));
        float leaf=0.;
        if(stageKind==CABINET){
          vec2 uv=abs(worldPos.xy+vec2(.14,.21)*(worldPos.z+1.66667))/vec2(91.,38.6);
          leaf=texture(tooling,uv).r*(1.-.39*wear);
          color=mix(color,vec3(.81,.421,.117),leaf);
          metal=leaf;
        }
        rough=clamp(rough+(wrinkle.g-.5)*.13-pebble*.095+.04-.138*leaf,.045,.98);
        n=emboss(n,.046*pores-.033*leaf);
        n=normalize(n+vec3(scuff.rg-.5,0.)*.174);
      }else if(role==EDGE){
        vec3 fiber=field((worldPos.xy+vec2(.6,1.9)*worldPos.z)*vec2(1.37,3.54));
        color=mix(base*.58,nap*.87,fiber.g);
        n=emboss(n,.105*fiber.r);
      }else if(role==THREAD){
        float wax=field(p*6.).r;
        color*=.81+.38*wax;
        n=emboss(n,.024*wax);
      }else if(role==WOOD){
        // The tall side rails follow the grain, the drawer and lintel cross it.
        vec2 uv=worldPos.xy+vec2(.26,.47)*worldPos.z;
        if(abs(worldPos.x)>91.&&abs(worldPos.y)<43.)uv=uv.yx;
        vec3 knot=field(uv*vec2(.026,.11));
        float bend=(knot.r-.5)*1.35+.24*sin(.126*uv.x+.31*uv.y)+
                   .41*(field(uv*vec2(.17,.61)).b-.5);
        vec2 plank=vec2(uv.x,uv.y+bend);
        vec3 broad=field(plank*vec2(.098,.98));
        vec3 fine=field(plank*vec2(.38,5.1));
        float line=sin(plank.y*5.31+2.9*broad.r);
        float score=texture(grain,plank/66.).a;
        float variation=.42*(knot.b-.5)+.46*(broad.g-.5)+.53*(fine.r-.5)+
                        .084*line+.38*(field(uv*vec2(1.7,2.1)).b-.5);
        color=base*vec3(.77,.85,1.17)*max(.18,1.+variation)*
              mix(vec3(1.,.73,.7),vec3(1.,1.16,1.24),broad.r);
        color=mix(color,vec3(.34,.14,.037),score*.48);
        n=emboss(n,.066*variation-.039*score);
        rough=clamp(.44+.25*fine.b-.083*score,.19,.87);
      }else if(role==PETROL){
        vec3 peel=field(p/.42);
        float stain=field(p/6.2).b;
        color*=.85+.30*stain;
        float exposed=smoothstep(.22,.96,1.-abs(n.z));
        color=mix(color,vec3(.134,.079,.032),exposed*wear*peel.r*.55);
        rough=clamp(rough+.137*(peel.g-.5),.05,.96);
        n=emboss(n,.008*peel.b);
      }else if(role==GROUND){
        if(stageKind==CUFF){
          vec3 cloud=field(p/31.);
          vec3 medium=field(p/7.9+cloud.rg);
          vec3 freckle=field(p/2.42+medium.rg);
          vec4 scratch=texture(grain,p/89.);
          float stain=sat(.41+.74*(cloud.g-.5)+.74*(medium.b-.5)+.47*(freckle.g-.5)+.12*(scratch.r-.5));
          color=mix(vec3(.004,.005,.007),vec3(.036,.028,.023),stain);
          color=mix(color,vec3(.063,.045,.027),.24*scratch.a);
          n=emboss(n,.104*freckle.b+.025*scratch.r-.033*scratch.a);
          rough=.94-.22*stain;
        }else color*=.59+.30*field(p/17.).b;
      }
    }
    vec3 steamLayer(vec3 V,vec3 linear){
      vec3 local=(worldPos-stageFrame.xyz)/stageFrame.w;
      vec2 p=local.xy+V.xy*(.078-local.z)/max(.32,V.z);
      float edge=smoothstep(.60,1.13,length(p*vec2(3.45,4.5)));
      vec2 q=p*vec2(4.8,20.7);
      float fold=field(q*.7).r;
      q+=.41*field(q*1.37).rg+.115*field(q*3.23).gr;
      float puff=field(q+.92*fold).b*.49+field(q*2.5).g*.25+
                 field(q*5.8).b*.16+field(q*11.4).r*.10;
      vec3 L=normalize(boxes[0].xyz-stageFrame.xyz);
      float beam=sat(.51+dot(L.xy,p)*1.31);
      float amount=steam*edge*sat(1.09-local.z*4.)*(.029+.19*smoothstep(.26,.82,puff));
      vec3 haze=ambient*.86+energy[0].rgb*(.010+.043*beam*beam);
      return mix(linear,haze,amount);
    }
    void addSignalSpill(vec3 n,vec3 R,float rough,inout vec3 diffuse,inout vec3 spec){
      // Approximate the outward-facing light ring by the nearest arc.
      vec3 p=worldPos-signalFrame.xyz;
      float r=length(p.xy);
      vec2 axis=p.xy/max(.001,r);
      vec3 d=vec3(axis*signalSpill.x,signalSpill.y)-p;
      float dist=max(.01,length(d));
      vec3 L=d/dist;
      float falloff=signalSpill.z/(dist*dist+112.)*.075;
      float facing=sat(dot(-L,vec3(.865*axis,-.50))+.25);
      float arc=smoothstep(11.,16.8,r);
      vec3 power=signalFilter*signalSource*signalFrame.w*falloff*arc*facing;
      diffuse+=power*sat(dot(n,L));
      float lobe=pow(sat(dot(R,L)),mix(6.,1.,rough));
      spec+=power*(.036+.54*lobe)*smoothstep(-.4,.15,dot(n,L));
    }
    vec3 signalGlass(vec3 n,float nv,vec3 spec,vec3 diffuse){
      // The stepped normals refract the actual steel bowl and opal burner.
      // Avoid drawing foreground guards into the lens at a grazing angle.
      vec2 uv=gl_FragCoord.xy/size;
      float radius=length(localPos.xy)/12.35;
      float distanceMm=1.35*(1.-smoothstep(.76,1.,radius));
      vec2 offset=(mat3(view)*n).xy*vec2(projection[0][0],projection[1][1])*.5*distanceMm;
      vec2 bent=uv-offset;
      if(texture(cameraDepth,bent).r<gl_FragCoord.z)bent=uv;
      vec3 direct=texture(reflector,uv).rgb;
      vec3 refracted=texture(reflector,bent).rgb;
      vec3 body=surfaceRGB(mix(direct,refracted,.30));
      float power=signalFrame.w;
      float profile=max(0.,1.-radius);
      float scatter=(.072+.96*profile*profile)*(.24+.93*nv)*1.27;
      float edge=.061+.89*pow5(1.-nv);
      vec3 transmitted=signalFilter*(body*.49/(1.+body*.41)+power*scatter);
      // The captured image has already clipped the burning centre. Project
      // the emitter into this camera to restore its small white-hot centre.
      vec3 projected=mat3(view)*(worldPos-signalFrame.xyz-vec3(0.,0.,9.));
      float center=exp(-dot(projected.xy,projected.xy)*.103);
      transmitted+=center*power*(1.07+1.91*signalFilter)*(.70+.30*nv);
      vec3 inside=.28*base*diffuse+transmitted;
      return mix(inside,spec,edge);
    }
    vec3 sky(vec3 r,float rough) {
      // Finite linen panels and dark framing. Include the ray origin so
      // a flat plate reflects a gradient even in the orthographic camera.
      vec3 q=normalize(r+vec3(worldPos.xy*.019,(worldPos.z-6.)*.012));
      float u=q.x+.54*q.y, v=q.y-.33*q.x;
      float blur=.015+rough*rough*.65;
      float top=smoothstep(-.20,.7,q.z);
      float north=1.-smoothstep(.056,.16+blur,abs(u+.214));
      float slit=1.-smoothstep(.026,.078+blur,abs(v-.382));
      float left=1.-smoothstep(.015,.14+blur,abs(q.x+.86));
      float right=1.-smoothstep(.04,.21+blur,abs(u-.76));
      float linen=1.-smoothstep(.062,.13+blur,abs(q.x+.34*q.y-.14));
      linen*=smoothstep(.1,.48,q.y)*(1.-smoothstep(.68,.87,q.y));
      float frame=smoothstep(-.4,.15,q.z-.42*u);
      vec3 panel=mix(vec3(.38,.34,.29),vec3(1.67,1.66,1.59),frame);
      panel+=top*(north*vec3(4.5,4.,3.45)+slit*vec3(2.6,2.7,3.3));
      panel+=(1.-top)*vec3(1.13,1.31,1.42)*(.55+north*(.8+.6*v)+slit);
      panel+=top*linen*vec3(19.2,17.1,14.8);
      panel+=left*vec3(3.43,2.13,1.51)+right*vec3(1.4,1.9,3.4);
      vec3 tint=mix(vec3(dot(ambient,vec3(.25,.55,.2))),ambient,.62);
      return tint*mix(panel,vec3(2.1),rough*.82);
    }
    void main() {
      vec3 V=vec3(view[0][2],view[1][2],view[2][2]);
      vec3 n=normalize(worldNormal);
      if(dot(n,V)<0.)n=-n;
      vec2 p=localPos.xy+vec2(.39,.58)*localPos.z;
      vec4 micro=texture(grain,p/26.);
      vec4 large=texture(grain,p/218.);
      vec4 cloud=texture(grain,p/836.);
      float abrasion=texture(grain,p*vec2(.0023,.026)).g-.5;
      float speck=clamp((large.r*.34+micro.g*.38+cloud.r*.28-.605)*5.5,0.,1.);
      float worn=wear*(.69+.67*cloud.b);
      float pits=sat(speck*worn*(.88+.52*wear)+.30*wear*wear+.17*worn*micro.a);
      vec3 color=base;
      float rough=roughness;
      float metal=metallic;
      if(role>=LEATHER)hostSurface(n,color,rough,metal);
      if(metallic>.8){
        rough=clamp(rough+worn*(.18*(micro.r-.5)+.1*abrasion+.37*pits-.12*micro.a),.045,.95);
        vec3 film=(role==STEEL||abs(base.r-base.b)<.22)?vec3(.90,.91,.93):vec3(.81,.57,.30);
        color*=mix(vec3(1.),film,clamp(worn*.86,0.,1.));
        float verdigris=smoothstep(.47,.94,micro.b)*pits*smoothstep(.21,.32,base.r-base.b);
        vec3 tarnish=mix(oxide,vec3(.009,.079,.064),verdigris);
        color=mix(color,tarnish,pits);
        metal*=1.-.86*pits;
        vec3 scratch=vec3(micro.g-.5,abrasion+micro.r-.5,0.);
        n=normalize(n+mat3(model)*scratch*(.095+micro.a*.2)*wear);
      }
      float nv=sat(dot(n,V));
      vec3 R=reflect(-V,n);
      vec3 F0=mix(vec3(.036),color,metal);
      if(role==FACE)F0=vec3(.012);
      if(role==SHADOW)F0=vec3(.006);
      if(role==RUBY)F0=vec3(.076);
      if(role==GROUND)F0=vec3(stageKind==CUFF?.004:.003);
      if(role==LEATHER)F0=mix(vec3(.021),color,metal);
      if(role==EDGE||role==THREAD)F0=vec3(.009);
      if(role==WOOD)F0=vec3(.021);
      if(role==PETROL)F0=vec3(.015);
      vec3 fresnel=F0+(1.-F0)*pow5(1.-nv);
      float ao=role==GLASS||role==OPTIC?1.:contact(n);
      vec3 diffuse=ambient*1.28;
      vec3 spec=sky(R,rough);
      float keyShadow=1.;
      for(int i=0;i<4;i++){
        vec3 d=boxes[i].xyz-worldPos;
        float len=max(length(d),.1);
        vec3 L=d/len;
        float nl=sat(dot(n,L));
        if(i==0 && role!=GLASS){
          if(role==LEATHER||role==WOOD||role==GROUND||role==PETROL)
            keyShadow=softShadow(normalize(worldNormal),len);
          else keyShadow=visibility(nl);
        }
        float vis=i==0?keyShadow:ao;
        if(i==0 && (role==LEATHER||role==WOOD))vis=mix(vis,ao,sat(ambient.g*3.42));
        vec3 power=energy[i].rgb*vis;
        if(stageKind!=0){
          // Partial falloff at the ends of the cuff and along the far rail.
          vec3 lightOrigin=boxes[i].xyz-stageFrame.xyz;
          power*=max(0.,dot(lightOrigin,L))*length(lightOrigin)/(len*len);
        }
        vec2 aperture=vec2(boxes[i].w,energy[i].w)/len;
        diffuse+=power*(.153*nl/(1.+dot(aperture,aperture)*.13));
        // Project the reflected ray into a finite rectangular softbox.
        vec3 T=normalize(cross(abs(L.y)<.999?vec3(0,1,0):vec3(0,0,1),L));
        vec3 B=cross(L,T);
        float align=dot(R,L);
        vec2 offset=abs(vec2(dot(T,R),dot(B,R)))/max(.01,align);
        float blur=.014+rough*rough*1.15;
        if(role==LEATHER||role==WOOD)blur+=.089;
        vec2 coverage=1.-smoothstep(aperture-vec2(blur),aperture+vec2(blur),offset);
        float spot=coverage.x*coverage.y*smoothstep(0.,.36,align);
        float area=4.*aperture.x*aperture.y;
        float peak=spot*.23/(area+blur*1.52+.031);
        float shoulder=.165*pow(max(align,.0),mix(29.,2.,rough));
        spec+=power*(peak+shoulder)*smoothstep(.0,.13,nl);
      }
      if(stageKind==STATION&&signalFrame.w>0.&&role!=OPTIC&&role!=BURNER)
        addSignalSpill(n,R,rough,diffuse,spec);
      if(role==GLASS){
        float edge=pow(1.-nv,1.6);
        float arc=pow(sat(dot(R,normalize(vec3(-.32,.19,1.)))),48.);
        float glare=sat(dot(spec,vec3(.25,.55,.2))*.29);
        float band=1.-smoothstep(.04,.065,abs(R.x+.44*R.y+.16));
        float alpha=.005+.060*arc+.137*glare+.29*edge+.059*band*smoothstep(-.2,.7,R.y);
        vec3 tint=vec3(.67,.84,.93)+.045*spec;
        if(selected>.5){alpha+=.16;tint=vec3(.99,.78,.42);}
        pixel=vec4(tint,alpha);
        return;
      }
      vec3 linear=color*(1.-metal)*diffuse+spec*fresnel*(1.-.36*rough)*(stageKind==0?1.:1.+.21*metal);
      if(role==RUBY){
        // Approximate red light returning from the facets opposite the key.
        // Keep the reflection at the polished top surface colourless.
        vec3 lamp=normalize(boxes[0].xyz-worldPos);
        vec3 returnRay=vec3(-lamp.xy,abs(lamp.z));
        float bounce=pow(sat(dot(R,returnRay)),9.);
        float key=sat(.2*energy[0].r);
        float transmission=key*(.103+1.03*bounce+.28*pow(1.-nv,1.3));
        float highlight=smoothstep(.24,1.02,dot(spec,vec3(.28,.62,.10)));
        linear=base*(transmission+.15*diffuse.r)+spec*fresnel*(.14+2.6*highlight);
      }
      if(role==SHADOW && n.z<-.5){
        // The underside pads catch only the room's soft return.
        linear+=ambient*vec3(.084,.092,.102)*(.56+.36*micro.r+.43*large.g);
      }
      if(role==HAND || role==IVORY)linear+=base*.17;
      linear*=ao;
      if(printStyle&&role!=GROUND){
        vec3 pig=role>=LEATHER?color:mix(color,base,.43);
        if(metallic>.8) pig*=abs(base.r-base.b)<.22?vec3(.77,.94,1.):vec3(.91,.70,.37);
        float shade=.35+.44*smoothstep(.05,.13,diffuse.g)+.24*smoothstep(.38,.47,diffuse.g);
        float lines=0.;
        if(metallic>.8||role==WOOD||role==LEATHER||role==EDGE){
          float phase=dot(p,vec2(5.55,-8.24));
          lines=.35*smoothstep(.58,.93,sin(phase))*(1.-smoothstep(1.7,3.14,fwidth(phase)));
        }
        vec3 ink=vec3(.006,.009,.015);
        linear=mix(ink,pig*shade*ao*(1.-lines),smoothstep(.27,.58,nv));
      }
      if(role==BURNER){
        float focus=1.-sat(length(localPos.xy)/4.45);
        linear+=signalSource*signalFrame.w*(.38+7.*focus*focus);
      }
      if(role==OPTIC)linear=signalGlass(n,nv,spec,diffuse);
      if(stageKind!=0&&steam>0.)linear=steamLayer(V,linear);
      linear+=vec3(.44,.195,.037)*selected*(.32+.81*pow(1.-nv,2.));
      pixel=vec4(displayRGB(linear*1.27),1.);
    }`;

  function compile(gl,type,source) {
    const shader=gl.createShader(type);
    gl.shaderSource(shader,source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) {
      const why=gl.getShaderInfoLog(shader);
      gl.deleteShader(shader);
      throw new Error('Inspection shader failed to compile. '+why);
    }
    return shader;
  }
  function program(gl,vertex,fragment) {
    const program=gl.createProgram();
    const shaders=[];
    try {
      shaders.push(compile(gl,gl.VERTEX_SHADER,vertex));
      shaders.push(compile(gl,gl.FRAGMENT_SHADER,fragment));
      for(const shader of shaders)gl.attachShader(program,shader);
      gl.linkProgram(program);
      if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(program));
      const locations={};
      const count=gl.getProgramParameter(program,gl.ACTIVE_UNIFORMS);
      for(let i=0;i<count;i++){
        const {name}=gl.getActiveUniform(program,i);
        locations[name.split('[')[0]]=gl.getUniformLocation(program,name);
      }
      return {id:program,u:locations};
    } catch (e) {
      gl.deleteProgram(program);
      throw e;
    } finally {
      shaders.forEach(shader=>gl.deleteShader(shader));
    }
  }

  function grainMap(gl) {
    // Mipmapped, deterministic machining grain. Alpha carries fine abrasion
    // strokes. A local texture keeps both fields attached to turning wheels.
    const texture=gl.createTexture(), width=256, data=new Uint8Array(width*width*4);
    let seed=23;
    const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
    for(let i=0;i<data.length;i+=4) {
      data[i]=random()*256;
      data[i+1]=random()*256;
      data[i+2]=random()*256;
    }
    for(let i=0;i<220;i++){
      const x=random()*width,y=random()*width;
      const length=3+Math.pow(random(),3)*52;
      const angle=i%7===0?random()*Math.PI:random()*.72-.5;
      const dx=Math.cos(angle),dy=Math.sin(angle);
      const power=60+random()*190;
      for(let j=0;j<length;j++){
        const u=(x+j*dx)&255,v=(y+j*dy)&255;
        data[(v*width+u)*4+3]=power*Math.sin(Math.PI*j/length)**.6;
      }
    }
    gl.bindTexture(gl.TEXTURE_2D,texture);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,width,width,0,gl.RGBA,gl.UNSIGNED_BYTE,data);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
    gl.generateMipmap(gl.TEXTURE_2D);
    return texture;
  }
  function depthTarget(gl,shadow) {
    const buffer=gl.createFramebuffer(), texture=gl.createTexture();
    let w=0,h=0;
    function resize(width,height) {
      if(w===width && h===height)return;
      gl.bindTexture(gl.TEXTURE_2D,texture);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,width,height,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,shadow?gl.LINEAR:gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,shadow?gl.LINEAR:gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
      if(shadow)gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
      gl.bindFramebuffer(gl.FRAMEBUFFER,buffer);
      gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,texture,0);
      gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
      if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)
        throw new Error('This browser could not allocate the inspection depth buffers.');
      w=width;h=height;
    }
    function dispose(){
      gl.deleteFramebuffer(buffer);
      gl.deleteTexture(texture);
    }
    return {buffer,texture,resize,dispose};
  }
  function upload(gl,piece) {
    const vao=gl.createVertexArray(), buffers=[];
    function buffer(target,contents){
      const b=gl.createBuffer();
      buffers.push(b);
      gl.bindBuffer(target,b);
      gl.bufferData(target,contents,gl.STATIC_DRAW);
    }
    gl.bindVertexArray(vao);
    [piece.positions,piece.normals].forEach((contents,i)=>{
      buffer(gl.ARRAY_BUFFER,contents);
      gl.enableVertexAttribArray(i);
      gl.vertexAttribPointer(i,3,gl.FLOAT,false,0,0);
    });
    buffer(gl.ELEMENT_ARRAY_BUFFER,piece.indices);
    gl.bindVertexArray(null);
    return {
      draw() {
        gl.bindVertexArray(vao);
        gl.drawElements(gl.TRIANGLES,piece.indices.length,gl.UNSIGNED_SHORT,0);
      },
      dispose() {
        gl.deleteVertexArray(vao);
        for(const buffer of buffers)gl.deleteBuffer(buffer);
      }
    };
  }

  const identity=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
  const roles={face:1,pointer:2,ivory:3,jewel:4,'decor.ruby':4,cover:5,shadow:6,steel:7,
    leather:8,leatherEdge:9,thread:10,wood:11,ground:12,petrol:13,lampCore:14,lampLens:15};
  const stages={control:1,cuff:2,cabinet:3,station:4};
  const oxideColors=new Map(I.catalog.materials.map(m=>[m.id,m.oxideRGB]));
  function create(canvas) {
    const gl=canvas.getContext('webgl2',{alpha:false,antialias:true,depth:true,stencil:false});
    if(!gl)throw new Error('WebGL 2 is unavailable. Use the rendered instrument preview.');
    const cache=new Map(), programs=[], depths=[];
    let disposed=false,grain,beauty,depth,background,shadow,screen,depthReader,panel;
    let reflector,reflectorWidth=0,reflectorHeight=0;
    function dispose(){
      if(disposed)return;
      for(const value of cache.values())value.dispose();
      cache.clear();
      for(const p of programs)gl.deleteProgram(p.id);
      for(const d of depths)d.dispose();
      if(grain)gl.deleteTexture(grain);
      if(panel)gl.deleteTexture(panel);
      if(reflector)gl.deleteTexture(reflector);
      if(depthReader)gl.deleteSampler(depthReader);
      disposed=true;
    }
    try {
      programs.push(beauty=program(gl,vs,fs));
      programs.push(depth=program(gl,depthVS,depthFS));
      programs.push(background=program(gl,screenVS,screenFS));
      grain=grainMap(gl);
      depths.push(shadow=depthTarget(gl,true));
      depths.push(screen=depthTarget(gl,false));
      shadow.resize(shadowSize,shadowSize);
      // Read the same depth map in millimetres for penumbra width and with
      // bilinear depth comparison for the final key shadow.
      depthReader=gl.createSampler();
      gl.samplerParameteri(depthReader,gl.TEXTURE_COMPARE_MODE,gl.NONE);
      gl.samplerParameteri(depthReader,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
      gl.samplerParameteri(depthReader,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
      gl.samplerParameteri(depthReader,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
      gl.samplerParameteri(depthReader,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    } catch (e) { dispose();throw e; }

    function bind(unit,texture,uniform) {
      gl.activeTexture(gl.TEXTURE0+unit);
      gl.bindTexture(gl.TEXTURE_2D,texture);
      gl.uniform1i(uniform,unit);
    }
    function panelTexture(mask){
      if(!mask)return grain;
      if(panel)return panel;
      panel=gl.createTexture();
      gl.activeTexture(gl.TEXTURE4);
      gl.bindTexture(gl.TEXTURE_2D,panel);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,mask.width,mask.height,0,gl.RED,gl.UNSIGNED_BYTE,mask.pixels);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
      gl.generateMipmap(gl.TEXTURE_2D);
      return panel;
    }
    // Keep the refraction pass GPU-local. A texture is allocated only for
    // the station view and reused between frames until its size changes.
    function captureReflector(w,h){
      gl.activeTexture(gl.TEXTURE5);
      if(!reflector){
        reflector=gl.createTexture();
        gl.bindTexture(gl.TEXTURE_2D,reflector);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
      }else gl.bindTexture(gl.TEXTURE_2D,reflector);
      if(reflectorWidth!==w||reflectorHeight!==h){
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB8,w,h,0,gl.RGB,gl.UNSIGNED_BYTE,null);
        reflectorWidth=w;
        reflectorHeight=h;
      }
      gl.copyTexSubImage2D(gl.TEXTURE_2D,0,0,0,0,0,w,h);
      gl.uniform1i(beauty.u.reflector,5);
    }
    function zPass(rows,target,w,h,view,projection) {
      gl.bindFramebuffer(gl.FRAMEBUFFER,target.buffer);
      gl.viewport(0,0,w,h);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      gl.useProgram(depth.id);
      gl.uniformMatrix4fv(depth.u.view,false,view);
      gl.uniformMatrix4fv(depth.u.projection,false,projection);
      for(const row of rows) {
        gl.uniformMatrix4fv(depth.u.model,false,row.part.model);
        row.buffer.draw();
      }
    }
    let lastShadow='';
    function draw(state){
      if(disposed)throw new Error('This inspection renderer has been closed.');
      if(gl.isContextLost())throw new Error('WebGL context lost. Reopen the live view.');
      const w=gl.drawingBufferWidth, h=gl.drawingBufferHeight;
      if(!w||!h)return;
      const {parts,view,projection,materials,selected,values,stage}=state;
      const rig=lights(values,stage);
      const center=stage?.centerMm??[0,0,9];
      const radius=stage?stage.spanMm*(stage.id==='cuff'?.86:.64):47;
      const light=shadowMatrix(rig.axis,center,radius);
      const opaque=[],glass=[],lenses=[],live=new Set();
      for(const part of parts)for(const piece of part.pieces){
        if(!piece.indices.length)continue;
        if(!cache.has(piece)){
          cache.set(piece,upload(gl,piece));
          lastShadow='';
        }
        live.add(piece);
        const batch=piece.slot==='cover'?glass:piece.slot==='lampLens'?lenses:opaque;
        batch.push({part,slot:piece.slot,buffer:cache.get(piece)});
      }
      for(const [piece,buffer] of cache)if(!live.has(piece)){
        buffer.dispose();cache.delete(piece);lastShadow='';
      }

      gl.enable(gl.DEPTH_TEST);
      gl.depthFunc(gl.LEQUAL);
      gl.depthMask(true);
      gl.disable(gl.BLEND);
      gl.disable(gl.CULL_FACE);
      gl.clearDepth(1);
      gl.activeTexture(gl.TEXTURE0);
      screen.resize(w,h);
      const key=[light,...parts.map(p=>p.model)].join('|');
      if(lastShadow!==key){
        gl.enable(gl.POLYGON_OFFSET_FILL);
        gl.polygonOffset(1.2,2);
        zPass(opaque.filter(r=>r.slot!=='ground'),shadow,shadowSize,shadowSize,identity,light);
        gl.disable(gl.POLYGON_OFFSET_FILL);
        lastShadow=key;
      }
      zPass(opaque,screen,w,h,view,projection);

      gl.bindFramebuffer(gl.FRAMEBUFFER,null);
      gl.viewport(0,0,w,h);
      gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
      if(!stage){
        gl.disable(gl.DEPTH_TEST);
        gl.useProgram(background.id);
        gl.bindVertexArray(null);
        bind(0,screen.texture,background.u.cameraDepth);
        bind(1,grain,background.u.grain);
        const right=[view[0],view[4],view[8]],up=[view[1],view[5],view[9]];
        gl.uniform2f(background.u.offset,dot(right,rig.axis)*.032*h/w,dot(up,rig.axis)*.032);
        gl.uniform3fv(background.u.light,kelvin(values['light.kelvin']));
        gl.uniform1f(background.u.mist,values['medium.density']);
        gl.drawArrays(gl.TRIANGLES,0,3);
      }

      const u=beauty.u;
      gl.enable(gl.DEPTH_TEST);
      gl.useProgram(beauty.id);
      bind(0,screen.texture,u.cameraDepth);
      bind(1,grain,u.grain);
      bind(2,shadow.texture,u.lampDepth);
      bind(3,shadow.texture,u.blockers);
      gl.bindSampler(3,depthReader);
      bind(4,panelTexture(stage?.tooling),u.tooling);
      gl.uniform1i(u.stageKind,stages[stage?.id]??0);
      gl.uniform1i(u.reflector,1);
      if(stage?.signal){
        const signal=stage.signal;
        gl.uniform4f(u.signalFrame,...signal.originMm,signal.power);
        gl.uniform3fv(u.signalFilter,signal.transmittedRGB);
        gl.uniform3fv(u.signalSource,signal.emissionRGB);
        gl.uniform3f(u.signalSpill,signal.spillRadiusMm,signal.spillHeightMm,signal.spillWatts);
      }
      gl.uniform4f(u.stageFrame,...center,stage?.spanMm??1);
      gl.uniform1f(u.steam,values['medium.density']);
      gl.uniform1f(u.shadowSpan,2*radius);
      gl.uniformMatrix4fv(u.view,false,view);
      gl.uniformMatrix4fv(u.projection,false,projection);
      gl.uniformMatrix4fv(u.lightMatrix,false,light);
      gl.uniform2f(u.size,w,h);
      gl.uniform4fv(u.boxes,rig.boxes);
      gl.uniform4fv(u.energy,rig.energy);
      gl.uniform3fv(u.ambient,rig.ambient);
      gl.uniform1i(u.printStyle,values['presentation.style']==='print'?1:0);
      function shade(row){
        const m=materials[row.slot];
        gl.uniformMatrix4fv(u.model,false,row.part.model);
        gl.uniform3fv(u.base,m.linearRGB);
        gl.uniform3fv(u.nap,m.napRGB||m.linearRGB);
        gl.uniform3fv(u.oxide,oxideColors.get(m.id)||m.linearRGB);
        gl.uniform1f(u.roughness,m.roughness);
        gl.uniform1f(u.metallic,m.metallic);
        gl.uniform1f(u.wear,m.wear);
        gl.uniform1f(u.selected,row.part.id===selected?1:0);
        gl.uniform1i(u.role,roles[row.slot] || 0);
        row.buffer.draw();
      }
      opaque.forEach(shade);
      if(lenses.length){
        captureReflector(w,h);
        gl.enable(gl.CULL_FACE);
        gl.cullFace(gl.BACK);
        lenses.forEach(shade);
      }
      // The crystal reflects softly over the hand without obscuring it or
      // contributing a false opaque silhouette to either depth pass.
      gl.depthMask(false);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
      gl.enable(gl.CULL_FACE);
      gl.cullFace(gl.BACK);
      glass.forEach(shade);
      gl.disable(gl.CULL_FACE);
      gl.disable(gl.BLEND);
      gl.depthMask(true);
      gl.bindVertexArray(null);
      gl.activeTexture(gl.TEXTURE0);
    }
    return Object.freeze({draw,dispose});
  }
  return Object.freeze({create});
});
