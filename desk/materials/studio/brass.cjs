// Antique brass stock. All marks are drawn in texel space at 2.5 texels per
// cabinet unit. Periodic fields and wrapped brush paths meet at all four edges.
'use strict'
const {dependency}=require('../../../tools/browser.cjs')
const sharp=dependency('sharp'), path=require('node:path')
const output=path.join(__dirname,'.work','brass')
const {min,max,abs,cos,sin,floor,sqrt,PI,round}=Math
const TAU=2*PI,W=3200,H=1920,N=W*H
let seed=0x5ca11e
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const signed=()=>rand()*2-1, unit=t=>min(1,max(0,t)), clamp=x=>round(min(255,max(0,x)))
const mix=(a,b,t)=>a+(b-a)*t, smooth=t=>t*t*(3-2*t)
const edge=(a,b,x)=>smooth(unit((x-a)/(b-a)))
const bell=x=>max(0,1-x*x)
const idx=(x,y)=>(x<0?x+W:x>=W?x-W:x)+(y<0?y+H:y>=H?y-H:y)*W
const field=()=>new Uint8Array(N)
const patina=field(),roll=field(),smear=field(),fret=field(),stain=field(),chip=field(),
    newcut=field(),oldcut=field(),burr=field(),crater=field(),lip=field()
const write=(a,k,v)=>{if(v>a[k])a[k]=min(255,v+.5)}
const hash=Float32Array.from({length:1024*1024},signed)
function noise(x,y,n,m,seed){
    x*=n/W; y*=m/H
    let i=floor(x),j=floor(y)
    x=smooth(x-i);y=smooth(y-j)
    i=(i<0?i+n:i>=n?i-n:i)
    j=(j<0?j+m:j>=m?j-m:j)
    let i1=(i+1===n?0:i+1)+seed,j1=((j+1===m?0:j+1)&1023)<<10
    i=(i+seed)&1023;i1&=1023;j=(j&1023)<<10
    return mix(mix(hash[j+i],hash[j+i1],x),mix(hash[j1+i],hash[j1+i1],x),y)
}
// Buffered deposits. Each splash leaves a dark drying line, then a smaller
// broken family of rings, where the edge of a wet film briefly stopped.
function pool(x,y,r,aspect,rot,strength,kind){
    const c=cos(rot), s=sin(rot), ry=r*aspect
    const l=abs(c*r)+abs(s*ry)+1,h=abs(s*r)+abs(c*ry)+1
    let phase=rand()*TAU
    for(let j=floor(y-h); j<=y+h; j++){
        let ax=(j-y)*s,ay=(j-y)*c
        for(let i=floor(x-l);i<=x+l;i++){
            const u=((i-x)*c+ax)/r,v=(-(i-x)*s+ay)/ry,q=u*u+v*v
            if(q>1)continue
            const k=idx(i,j),t=1-q
            if(kind===0){
                write(patina,k,strength*unit(t*1.68)*(.89+.11*t))
            } else if(kind===1){
                const wy=sin(u*8+phase)+.44*sin(v*17+phase)+.26*sin(v*32+u*7)
                const arc=bell((q-.77+.058*wy)*(10.7+3*cos(phase)))
                const visible=unit(.33+u*cos(phase)+v*sin(phase)+.27*wy)
                write(roll,k,strength*(arc*.86*visible+.24*unit(t*3)))
                write(stain,k,strength*unit(t*3.1)*(.51+.49*visible))
            } else if(kind===2){
                const w=1.6*sqrt(q)
                const broken=.94+signed()*.25
                write(crater,k,strength*unit(1.34-w*w)*broken)
                write(lip,k,strength*bell((w-1.19)*3.94)*(.7+.24*u+.12*v)*broken)
            } else {
                const p=1-.46*max(0,(v+u*u*.82-.55))*2
                write(smear,k,strength*unit(p)*smooth(t))
            }
        }
    }
}
function clusters(){
    // The strongest blooms are relatively sparse. Secondary tarnish can
    // spread further along the brushed direction than across it.
    for(let i=0;i<320;i++){
        const x=rand()*W,y=rand()*H,r=17+rand()**3*216,ang=signed()*.45
        const base=62+rand()*172
        let cx=x,cy=y
        for(let j=0;j<20;j++){
            const d=rand()**1.8*r+.9
            const rot=ang+.55*signed()
            pool(cx,cy,d*(.41+rand()*.41),.32+rand()*.64,rot,base*(.56+.56*rand()),0)
            cx+=signed()*.25*r;cy+=signed()*.125*r
        }
        // Small satellites follow cracks across a larger patch.
        for(let j=0;j<20;j++){
            let u=x+signed()*r,v=y+signed()*r*.8,a=rand()*TAU
            const size=2+rand()**2*r*.085
            for(let k=0;k<8;k++){
                const w=size*(.35+rand()*.8)
                pool(u,v,w,.38+rand()*.59,a,base*(.35+rand()*.71),0)
                a+=signed()*.86;u+=cos(a)*w;v+=sin(a)*w
            }
        }
    }
    for(let i=0;i<340;i++){
        const r=2+rand()**5*91, x=rand()*W,y=rand()*H
        let a=rand()*TAU
        pool(x,y,r,.55+rand()*.45,a,rand()*136+60,1)
        if(i%3===0)for(let k=0;k<18;k++){
            a+=signed()*.61
            const d=(1.03+rand()*.36)*r
            pool(x+d*cos(a),y+d*sin(a),1+rand()**2*min(8,r*.4),.8,a,rand()*188+31,1)
        }
    }
    for(let i=0;i<14200;i++){
        const x=rand()*W,y=rand()*H
        let r=.94+rand()**12*6.92
        const strength=39+rand()*212
        if(patina[idx(floor(x),floor(y))]>131)r*=1.33
        pool(x,y,r,.57+rand()*.43,rand()*PI,strength,2)
        if(r>3)for(let j=0;j<6;j++)
            pool(x+signed()*r*2,y+signed()*r*2,.74+rand()*r*.47,.79,rand()*PI,strength*.7,2)
    }
}
// File cuts and polishing swipes. A gently curving bundle shares a trajectory,
// but individual coarse and fine grains enter and leave at different times.
function draw(a,x,y,theta,len,bend,w,power,raised){
    const c=cos(theta),s=sin(theta)
    const n=max(3,floor((len+abs(bend)*2)*1.24)),rough=rand()*.31
    const d=w+1.2
    let jitter=0,pressure=.9
    for(let j=0;j<n;j++){
        const t=j/n-.5,taper=unit((1-4*t*t)*1.76)
        const height=bend*(t*t*4-.44)+jitter
        jitter=jitter*.81+signed()*rough
        if(j%9===1)pressure=.54+rand()*.54
        const px=x+c*t*len-s*height,py=y+s*t*len+c*height
        const weight=power*pressure*sqrt(taper)*(.81+.36*rand())
        const width=w*(.21+.79*taper)*(.85+.3*rand())
        for(let v=floor(py-d);v<=py+d;v++)for(let u=floor(px-d);u<=px+d;u++){
            const q=(u-px)**2+(v-py)**2
            if(q>d*d)continue
            const k=idx(u,v), e=sqrt(q)-width
            write(a,k,weight*unit(.58-e))
            if(raised)write(burr,k,weight*bell((e-.66)*1.56))
        }
    }
}
function swipes(){
    for(let i=0;i<177;i++){
        const x=rand()*W,y=rand()*H,theta=(i%2?PI:.41)*signed()
        const len=123+rand()*579, half=14+rand()*77
        const bend=len*(.013+rand()*.21)*Math.sign(signed())
        const strength=76+rand()*156
        const c=cos(theta),s=sin(theta)
        for(let j=-5;j<=5;j++){
            const t=j/11,e=bend*(t*t*4-.44)
            pool(x+c*len*t-s*e,y+s*len*t+c*e,len*.19,half/(len*.19),theta+Math.atan(t*8*bend/len),strength*(1-t*t*3.5),3)
        }
        for(let k=0;k<93;k++){
            const v=signed(),along=signed()*.113,dx=-v*s*half+along*len*c,dy=v*c*half+along*len*s
            draw(fret,x+dx,y+dy,theta+along*8*bend/len+signed()*.019,len*(.46+rand()*.53),bend*(.55+rand()*.42),.13+rand()**5*.7,(53+rand()*188)*(1-v*v*.64),false)
        }
    }
    // A few glancing blows cross much finer hairlines. Marks are drawn in
    // clusters, with separate masks for gouges beneath and above the oxide.
    for(let i=0;i<6500;i++){
        const x=rand()*W,y=rand()*H,theta=(i%5===0?PI:.40)*signed()-.082
        const r=rand()**4, len=6+rand()**3*147+r**4*188,w=.23+r**3*.93
        const count=1+floor(13*rand()**5),bend=len*.018*signed(),base=rand()*142+55
        const dest=i%3?oldcut:newcut
        for(let j=0;j<count;j++){
            let u=j===0?0:signed()*len*.19,v=j===0?0:signed()*17
            draw(dest,x+u,y+v,theta+signed()*.054,len*(.56+rand()*.62),bend+signed()*.83,
                w*(j===0?1:.52),base*(j===0?1:.56),true)
        }
    }
    for(let i=0;i<52;i++){
        const x=W*rand(),y=H*rand(),a=signed()*.86,len=75+rand()*351
        draw(i%3?oldcut:newcut,x,y,a,len,signed()*9,.74+rand()*1.59,141+rand()*93,true)
        for(let j=0;j<24;j++){
            const t=signed()*.41
            pool(x+t*len*cos(a)+signed()*4,y+t*len*sin(a)+signed()*5,rand()**2*4.4+1,.51,a,rand()*153+75,2)
        }
    }
}
// Threadlike corrosion creeps away from a flaw in the surface finish. Begin at
// a wet patch, change direction as each short length stops, then fork.
function threads(){
    function advance(x,y,a,t,r,p,level){
        let strength=p
        let bias=signed()*.22
        for(let i=0;i<t;i++){
            let d=1.6+rand()*3.5
            let w=r*(.31+rand()*.65)*(1-i/t*.61)
            let u=x+cos(a)*d,v=y+sin(a)*d
            draw(chip,(x+u)*.5,(y+v)*.5,a,d+1,.05,w,strength,false)
            if(level&&rand()<.085)advance(x,y,a+signed()*1.5,round(rand()*t*.63),r*.81,p*.74,level-1)
            x=u;y=v;bias=.9*bias+.11*signed()
            a+=signed()*.81+bias;strength=p*(.73+.26*rand())
        }
    }
    for(let j=0;j<1750;j++){
        const x=floor(rand()*W),y=floor(rand()*H)
        if(patina[idx(x,y)]<113&&rand()<.81)continue
        advance(x,y,rand()*TAU,round(10+rand()**3*37),.65+rand()*1.09,96+rand()*156,2)
    }
}
function sample(a,x,y){
    const i=floor(x),j=floor(y),u=x-i,v=y-j
    return mix(mix(a[idx(i,j)],a[idx(i+1,j)],u),mix(a[idx(i,j+1)],a[idx(i+1,j+1)],u),v)/255
}
function shade(color,response){
    for(let y=0,k=0;y<H;y++)for(let x=0;x<W;x++,k++){
        const drift=noise(x,y,13,9,54), haze=noise(x,y,31,16,131),cloud=noise(x,y,64,43,331)
        const grit=signed(),stray=signed(),peen=noise(x,y,900,462,92)
        // Resist washes flow into the scale left by earlier patches.
        const u=x+41*haze+15*cloud+noise(x,y,157,83,56)*5+peen*1.6+grit*.84
        const v=y+noise(x,y,33,24,227)*16+noise(x,y,79,63,333)*6+noise(x,y,230,124,758)*3+peen*.8+stray*.94
        const islands=sample(patina,u,v)
        const thread=chip[k]/255
        const drop=sample(roll,x+(u-x)*.14,y+(v-y)*.17)
        const bloom=sample(stain,x+(u-x)*.14,y+(v-y)*.17)
        const grain=noise(u,v,223,146,224),coarse=noise(u,v,114,83,412),fleck=noise(u,v,573,416,713)
        const band=y+noise(x,y,6,9,58)*2.1
        const wire=noise(x,band,37,1739,483)*.74+noise(x,band,163,1581,311)*.47+noise(x,y,11,245,814)*.41
        const cloth=smear[k]/255, buff=fret[k]/255, cut=newcut[k]/255, file=oldcut[k]/255, rim=burr[k]/255
        const dent=crater[k]/255,lead=lip[k]/255
        const rough=grain*.33+coarse*.46+fleck*.31+grit*.21+peen*.18
        const wet=.18+.141*drift+.117*haze+.093*cloud+.73*islands+.43*drop+.11*bloom
        const level=wet+.24*rough+.11*dent-.126*cloth-.074*buff-.051*wire+.62*thread
        const flakes=edge(.44,.636,level), film=edge(.06,.45,level), crust=edge(.59,.859,level)
        const stainEdge=bell((level-.534)*24)*edge(-.44,.37,grain+.46*stray)
        const mint=edge(.821,.981,level+.112*fleck+.052*stray+.117*coarse+.093*peen)*edge(.31,.61,islands+bloom*.55)
        const pit=unit(dent*.96+.43*file*film)
        const bare=unit(.46*cloth+.63*buff+.58*cut+lead*.75+.19*rim+.27*file*(1-flakes)+.71*stainEdge)
        const tarnish=unit(.36*film+.43*flakes+.18*crust+.26*pit+.5*thread)
        const copper=edge(.06,.8,noise(u,v,22,17,913)+haze*.18+rough*.47)
        const olive=edge(.02,.97,noise(u,v,16,10,511)-.44*cloud)
        const variegated=rough*15+grit*5+wire*14+peen*4+stray*3+lead*19+rim*7
        const black=unit(.84*crust+.69*pit+.44*thread)
        const scatter=rough*34+grit*11+peen*7
        let r=208+variegated+4*drift-14*copper-22*olive
        let g=158+variegated+4*drift-24*copper-10*olive
        let b=98+variegated*.68+4*drift-10*copper-15*olive
        r=mix(r,109+scatter+6*copper-24*olive,tarnish)
        g=mix(g,70+scatter*.67-8*copper+6*olive,tarnish)
        b=mix(b,35+scatter*.48+10*copper,tarnish)
        r=mix(r,43+scatter*.28,black);g=mix(g,24+scatter*.18,black);b=mix(b,13+scatter*.14,black)
        r=mix(r,46+scatter*.83,mint);g=mix(g,77+scatter*1.27,mint);b=mix(b,65+scatter*1.14,mint)
        const reveal=unit(bare*(1-.67*flakes)+cut*.52+lead*.28)
        r=mix(r,232+variegated*.64,reveal);g=mix(g,189+variegated*.62,reveal);b=mix(b,126+variegated*.69,reveal)
        color[k*3]=clamp(r)
        color[k*3+1]=clamp(g)
        color[k*3+2]=clamp(b)
        response[k*3]=clamp(128+4*drift+6*haze+cloud*4+wire*6+peen*5+grit*4+rough*6
             +flakes*(rough*39+17)+mint*(scatter*.75+21)+stainEdge*17
             -dent*132+lead*53-cut*91-file*71+rim*24-buff*16-thread*75)
        response[k*3+1]=clamp(77+20*drift+14*haze+rough*23+wire*14+grit*10+film*26+flakes*36+mint*41
            +pit*39-19*cloth-19*buff-reveal*18+file*21+thread*26)
        response[k*3+2]=clamp(245+8*wire+6*grit-27*film-56*flakes-52*black-131*mint+reveal*36)
    }
}
async function run(){
    require('node:fs').mkdirSync(output,{recursive:true})
    console.time('atlas')
    clusters();swipes();threads()
    console.timeLog('atlas','paths')
    const color=Buffer.alloc(N*3),response=Buffer.alloc(N*3)
    shade(color,response)
    console.timeLog('atlas','finish')
    const save=(buffer,name)=>sharp(buffer,{raw:{width:W,height:H,channels:3}})
        .png({compressionLevel:4}).toFile(path.join(output,name+'.png'))
    await save(color,'color')
    await save(response,'response')
    console.timeEnd('atlas')
}
if(require.main===module)run().catch(e=>{console.error(e);process.exitCode=1})
