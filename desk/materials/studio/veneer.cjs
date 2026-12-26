/* Walnut veneer. A shallow oblique cut through modelled growth layers.
   Deterministic, requires no source images. Run from the studio directory. */
const sharp=require('../../../tools/browser.cjs').dependency('sharp')
const {mkdirSync}=require('node:fs')
const OUT='.work/veneer/'
mkdirSync(OUT,{recursive:true})
const {min,max,round,floor,sqrt,cos,sin,abs,PI}=Math
let seed=191301
const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
const sat=x=>x<=0?0:x>=1?1:x
const byte=x=>round(min(255,max(0,x)))
const mix=(x,y,t)=>x+(y-x)*t
const sm=t=>t*t*(3-2*t)
const field=Float32Array.from({length:1024**2},()=>2*rnd()-1)
function noise(x,y){
  let i=floor(x),j=floor(y),f=sm(x-i),g=sm(y-j)
  const l=i&1023,r=(i+1)&1023,b=(j&1023)<<10,t=((j+1)&1023)<<10
  return mix(mix(field[b+l],field[b+r],f),mix(field[t+l],field[t+r],f),g)
}
// Mild skew suppresses axis-aligned cusps in the slow changes of figure.
const cloud=(u,v)=>noise(u+.32*v,v-.26*u)+.56*noise(13-1.6*v+1.35*u,1.6*u+1.35*v)+.28*noise(3.21*u-2.67*v,2.67*u+3.21*v)
const W=3600,H=2160,S=3,n=W*H
const color=Buffer.alloc(3*n),response=Buffer.alloc(3*n)
const flow=new Float32Array(n),season=new Uint8Array(n)
// The bulges and eyes occur in families on a branch, never as repeated stamps.
let branches=[
 [167,23,22,6,-.19],[210,13,6,2.3,.14],[644,45,13,5.5,.1],[1052,8,35,12,-.16],
 [322,236,48,22,-.16],[343,205,20,7,.14],[258,253,16,6,.22],
 [938,323,25,11,.27],[952,285,14,6,-.03],[69,465,9,6,.24],[587,394,19,7,.19],
 [165,614,23,9,-.08],[142,594,7,3,.04],[384,675,45,22,.20],[961,606,38,12,-.23],
 [1032,587,10,5,.05],[1176,670,8,3,-.03],[677,565,14,7,.0]]
for(let [x0,y0,r,g,t] of [[782,174,124,23,.32],[373,413,73,14,.48],[818,710,77,11,-.38],[76,78,43,9,-.6]]){
 for(let i=0;i<g;i++){
  const f=r*(rnd()-.5),h=r*(rnd()-.5)*.57,s=1+9*rnd()**2
  branches.push([x0+f,y0+h+t*f,s,s*(.42+.45*rnd()),t+(.5-rnd())])
 }
}
function timber(){
 for(let j=0,k=0;j<H;j++){
  const y=j/S
  const nearby=branches.filter(([cx,cy,a,b,t])=>abs(y-cy)<b*7+a*abs(t)*7+15)
  for(let i=0;i<W;i++,k++){
   const x=i/S
   // Bend the fibres longitudinally. x-dependent distortion softens the transition
   // from relatively straight grain to figure around a former lateral branch.
   let curls=.43+.5*cloud(34+x/149,y/112)
   curls=sat(curls+.27)
   const broad=cloud(x/352+87,y/238+91)
   const m=cloud(x/101,y/75+3)
   const ripple=cloud(x/37,y/46)
   const fret=cloud(x/12,y/21)
   const fuzz=field[k%1048573]
   let u=x+5.1*m+1.65*fret
   let f=y+.032*x+19*broad+4.4*m+(1.03*ripple+.45*fret)*(.33+curls)
   let stain=0,knot=0,change=0,gleam=0
   for(const b of nearby){
    const dx=x-b[0],rx=b[2]
    if(abs(dx)>rx*7+4)continue
    let ry=b[3],dy=y-b[1]-dx*b[4],tx=dx/rx,ty=dy/ry
    let r2=tx*tx+ty*ty
    if(r2>42)continue
    let d=sqrt(r2)
    const s=sm(sat((6.4-d)/3.35))
    // Diverge and reunite across the branch. A transverse slice through
    // the base of each shoot reveals a dark pith and irregular growth arcs.
    let curl=(.22*ripple+.13*fret)
    const a=tx+.13*m+.088*fret,bp=ty+curl
    const radius=sqrt(a*a+bp*bp)
    const q=s/(.72+radius*radius)
    f-=ry*bp*1.67*q
    u+=rx*a*.59*q
    change+=q*ry*2.35
    gleam+=s*(bp*a*4*q*q+q*fret*.39)
    const soft=noise(x*.55,y*.74)
    if(radius<2.1){
     let rim=radius+.08*curl+.028*soft+.024*fuzz
     let t=sat(2.4-1.46*rim)
     let bands=noise(117+rim*7,ty*.64+soft*.11)
     let heart=sat((.78-rim)*4.5)
     let crack=sat((.12-abs(bp-.19*a+soft*.058))*16)*heart
     knot=max(knot,t)
     stain+=t*(-20+18*bands-30*heart-36*crack-24*sat(1-abs(rim-.87)*15)+17*sat(1-abs(rim-.98)*9))
    }
   }
   f+=.18*noise(x/7.6,y/12)+.043*noise(.54*x,.94*y)
   flow[k]=f
   // The pith lies well behind the planed face. Grain contours open up
   // where this cut grazes a ring. Fibres continue through the arch.
   let off=f-(550+.137*x+17*noise( x/270,71.5 ))
   let depth=182+.048*x+5.7*noise(x/283,5.77)+3.3*noise(x/277,y/109+14)+.41*ripple
   let R=sqrt(off*off+depth*depth)+change+1.43*m+.21*fret
   let radius=R+1.53*noise(R/24,33)+.64*noise(R/8,5.6)+.188*noise(x/16,R*.32)
   let year=radius/6.81,period=floor(year)
   let growth=year-period
   let early=1-sm(growth)
   season[k]=byte(247*early)
   let late=sat(1-abs(growth-.837)*7)
   let cut=sat(1-abs(growth-.936)*25)
   let strength=.61+.47*noise(.007*x,period+.4)+.17*noise(x/17,R/9)
   let tone=5.1*noise(period+.11,74+x/470)+strength*(-27*late+15*cut+11*early-4)
   let run=noise(x/324,R/11)+.59*noise(x/135,R/3.6)+.33*noise(x/83,R*1.16)
   let honey=noise(u/198,f/31+71)
   let dark=noise(u/182,f/8)+.47*noise(u/42,f/3)+.2*noise(u/9,f/1.49)
   let flare=sat((.26-dark)*.97)
   let mineral=sat((.78+noise(u/330,f/3)+.45*noise(u/63,f*.61))*4)
   let wood=22*run+14*honey+10.9*dark-15*flare**3-17*(1-mineral)+9*broad+3.8*m+1.54*ripple
   // Ray fleck and small local turns in the fibrous tissue.
   let streak=noise(u/65,f*.88+19)
   let fine=noise(u/24,f*2.23)+.54*noise(u/11,f*4.4+83)
   let ray=sat((noise(u/5.6+f*.42,f*.81)-.61)*3.3)*sat(.46+noise(u/38,f/18))
   let fibre=8.7*streak+8.5*fine+8.3*noise(u/8,f*2.96)+5.7*noise(u/3,f*2.71)+16*ray
   let wave=noise(u/27,f/72+.28*m)+.57*noise(u/11,f/29+.26*fret)
   let warmth=cloud(u/73+76,f/17)-.41*streak
   let dust=noise(x*1.48,y*1.88)
   let grind=4.2*dust+4.4*fuzz+2.65*noise(x*.51,y*.48)
   let toneShift=(1-.64*knot)*(wood+tone)+stain+22*gleam+fibre+grind+12*wave*curls
   let value=max(20,min(193,114+toneShift))
   let dilute=sat((value-118)/54)
   color[k*3]=byte(value+2.3*warmth)
   color[k*3+1]=byte(.516*value-1.4+3.1*warmth+9.1*dilute)
   color[k*3+2]=byte(.306*value+.14+2.67*run-2.1*warmth+12*dilute)
   let peel=noise(x/39+12,y/26)+.48*noise(x/12,y/7)+.33*noise(x/3,y/2)
   let dull=sat((peel-.29)*1.8)
   response[k*3]=byte(128+.18*fibre+.18*grind+.05*tone+1.6*ripple-1.8*dull)
   response[k*3+1]=byte(76+42*dull-11*honey+6*fine+6*m+5*fuzz+2*grind+9*knot)
   response[k*3+2]=byte(187-111*dull-11*streak-17*wave+15*honey+21*broad+4*grind)
  }
 }
}
// A rasteriser for irregular, tapered pores, scrapes, knife cuts and bruises.
// One channel is incised. The low ridge along the lip catches raking light.
function mark(x,y,s,c,length,width,rise,kind,tint){
 const count=max(1,round(length))
 const bend=length*(rnd()-.5)*.042
 let phase=rnd()*200
 for(let p=0;p<=count;p++){
  let t=p/count
  let l=length*(t-.5)
  let a=bend*t*(1-t)*4+width*.28*noise(l*.33,phase)+.23*fuzzier()
  let u=x+c*l-s*a,v=y+s*l+c*a
  let radius=(.12+.88*sqrt(max(0,1-(2*t-1)**2)))*width*(.92+.19*noise(l*.71,phase+7))
  let weight=rise*(.83+.25*noise(l*.4,phase+5))*(kind?.86+.26*noise(l*.122,phase+11):1)
  for(let j=max(0,floor(v-radius-1));j<=min(H-1,v+radius+1);j++)for(let i=max(0,floor(u-radius-1));i<=min(W-1,u+radius+1);i++){
   const k=i+j*W
   let d=sqrt((i-u)**2+(j-v)**2)
   let h=weight*sat(radius+.46-d)
   let lip=weight*sat(1-abs(d-radius-.45))
   let q=k*3
   // Depth acts as a running maximum so coverage is independent of stroke length.
   let deep=kind?81:53
   let w=sat(h-max(0,128-response[q])/deep)
   if(w>0){
    let t0=color[q],t1=color[q+1],t2=color[q+2]
    color[q]=byte(mix(t0,kind?tint:26,w))
    color[q+1]=byte(mix(t1,kind?tint*.694:10,w))
    color[q+2]=byte(mix(t2,kind?tint*.432:5,w))
    response[q]=byte(response[q]-w*deep)
    response[q+1]=byte(mix(response[q+1],kind?175:145,w))
    response[q+2]=byte(mix(response[q+2],16,w))
   }else if(response[q]>=126&&lip>.125){
    response[q]=max(response[q],byte(128+lip*(kind?18:7)))
    color[q]=byte(color[q]+lip*(kind?8:3));color[q+1]=byte(color[q+1]+lip*2)
   }
  }
 }
}
const fuzzier=()=>rnd()-.5
function structure(){
 for(let i=0;i<114000;i++){
  const x=round(4+rnd()*(W-8)),y=round(4+rnd()*(H-8)),k=x+y*W
  const early=season[k]/255
  if(rnd()>.44+.53*early)continue
  let dx=flow[k+3]-flow[k-3],dy=flow[k+3*W]-flow[k-3*W]
  let a=Math.atan2(-dx,dy)+.084*fuzzier()
  let length=2+(1.6+rnd()**2*11)*(.67+.66*early)
  let width=(.38+.48*rnd()**2)*(.72+.56*early)
  mark(x,y,sin(a),cos(a),length,width,.44+.5*rnd(),0)
 }
 for(let i=0;i<940;i++){
  let x=rnd()*W,y=rnd()*H,a=i%6===0?PI*rnd():.79*fuzzier()-.15
  const impulse=rnd()**5
  const length=(4+67*impulse)*(1+2.3*rnd()),w=.42+.31*impulse+.86*rnd()**4
  const tint=rnd()<.22?37:161+67*rnd()
  for(let j=0,n=1+floor(3*rnd()**6);j<n;j++){
   mark(x,y,sin(a),cos(a),length*(.31+.8*rnd()),w,.13+.84*rnd(),1,tint)
   x+=18*fuzzier();y+=16*fuzzier();a+=.11*fuzzier()
  }
 }
 for(let i=0;i<75;i++){
  let x=rnd()*W,y=i%3?rnd()*H:H-460*rnd(),a=fuzzier()*.56
  let length=12+94*rnd()**2,w=.85+2.37*rnd()**2
  for(let j=0;j<4;j++){
   mark(x,y,sin(a),cos(a),length*(.5+.57*rnd()),w*(.65+.6*rnd()),.56+.42*rnd(),1,174+61*rnd())
   w*=.52;x+=fuzzier()*35;y+=fuzzier()*8;a+=.08*fuzzier()
  }
 }
 // A scarf through old shellac leaves a ragged exposed shoulder.
 for(let i=0;i<24;i++){
  let x=rnd()*W,y=rnd()*H,a=rnd()*.88-.62
  if(i<5)[x,y,a]=[[298,1962,-.44],[1104,46,.23],[2556,1764,-.36],[3103,1900,-.52],[1140,1890,-.23]][i]
  const c=cos(a),s=sin(a)
  let l=88+250*rnd(),w=1.2+1.1*rnd()
  mark(x,y,s,c,l,w,.96,1,206)
  for(let j=0;j<20;j++){
   let u=fuzzier()*l,v=fuzzier()*8,a1=a+fuzzier()*.27
   mark(x+c*u-s*v,y+s*u+c*v,sin(a1),cos(a1),5+rnd()**3*44,.45+1.68*rnd(),rnd()*.68+.27,1,rnd()<.29?41:207)
  }
 }
 // Short seasoning checks follow local grain. The dark core thins to a
 // hairline, and a few splinters catch the cut lip on one side.
 for(let i=0;i<44;i++){
  let x=rnd()*W,y=rnd()*H,len=45+328*rnd()**2,wide=.7+1.8*rnd()**2
  for(let p=0;p<len;p+=3){
   if(x<8||x>=W-8||y<8||y>=H-8)break
   let k=round(x)+W*round(y)
   let dx=flow[k+4]-flow[k-4],dy=flow[k+W*4]-flow[k-W*4]
   let a=Math.atan2(-dx,max(1.7,dy))+.25*fuzzier()
   let c=cos(a),s=sin(a),amp=sin(PI*p/len)**.65
   mark(x,y,s,c,6,wide*amp*(.74+.34*rnd()),.93,1,16)
   if(rnd()<.38)mark(x,y+wide*amp+.7,s,c,5,.88,.59*amp,1,173)
   x+=3*c;y+=3*s
  }
 }
}
async function bake(){
 console.time('veneer')
 timber()
 structure()
 const tex=pixels=>sharp(pixels,{raw:{width:W,height:H,channels:3}})
 await Promise.all([
  tex(color).png({compressionLevel:3}).toFile(OUT+'color.png'),
  tex(response).png({compressionLevel:3}).toFile(OUT+'response.png'),
  tex(color).resize(1440).png().toFile(OUT+'preview.png'),
  tex(color).extract({left:140,top:1630,width:1160,height:500}).png().toFile(OUT+'cut.png'),
  tex(color).extract({left:2170,top:100,width:900,height:640}).png().toFile(OUT+'burl.png')
 ])
 console.timeEnd('veneer')
}
bake().catch(e=>{console.error(e);process.exitCode=1})
