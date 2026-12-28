/* Run the offline colour proof in the browser or in the archive checks.
 * Contributions are added in linear light. The sampled AgX transform is last. */
((factory)=>{
  if(typeof module==='object'&&module.exports) module.exports=factory();
  else globalThis.TideDesk=factory();
})(()=>{
  'use strict';
  function bytes(data) {
    if(typeof Buffer!=='undefined') return Buffer.from(data,'base64');
    if(Uint8Array.fromBase64) return Uint8Array.fromBase64(data);
    const raw=atob(data),out=new Uint8Array(raw.length);
    for(let i=0;i<raw.length;i++) out[i]=raw.charCodeAt(i);
    return out;
  }

  async function expand(data) {
    const raw=bytes(data);
    if(typeof require==='function'&&typeof window==='undefined') return require('node:zlib').inflateSync(raw);
    const stream=new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate'));
    return new Uint8Array(await new Response(stream).arrayBuffer());
  }

  function transform(profile,cube) {
    const n=profile.size,row=n*3,deck=n*row;
    if(cube.length!==n*n*n*3) throw Error('Damaged display transform');
    const k=(n-1)/profile.stops,base=profile.base,ceiling=n-1.00001;
    return function write(r,g,b,pixels,i) {
      // The response image uses X = red + blue × N, Y = green.
      const x=Math.min(ceiling,k*Math.log2(1+base*r));
      const y=Math.min(ceiling,k*Math.log2(1+base*g));
      const z=Math.min(ceiling,k*Math.log2(1+base*b));
      const a=x|0,d=y|0,e=z|0,fx=x-a,fy=y-d,fz=z-e;
      const ax=1-fx,ay=1-fy,az=1-fz;
      let j=3*a+deck*d+row*e;
      for(let c=0;c<3;c++,j++) {
        const first=ay*(ax*cube[j]+fx*cube[j+3])+fy*(ax*cube[j+deck]+fx*cube[j+deck+3]);
        const next=ay*(ax*cube[j+row]+fx*cube[j+row+3])+
                   fy*(ax*cube[j+deck+row]+fx*cube[j+deck+row+3]);
        pixels[i+c]=Math.round(az*first+fz*next);
      }
      pixels[i+3]=255;
    };
  }

  // Share the physical angular scale and edge convention with the
  // offline lens calibration. Preserve radiance until the display conversion.
  const lobes=[[.125,.34],[.48,.34],[1.32,.23],[3.75,.09]];
  function pass(input,output,w,h,r,step){
    if(r<0||r>=Math.min(w,h))throw Error('Blur radius outside the frame');
    const d=1+2*r;
    if(step===1){
      for(let n=0;n<h;n++){
        const a=n*w;
        let s=0;
        for(let i=-r;i<=r;i++)s+=input[a+(i<0?-1-i:i)];
        output[a]=s/d;
        for(let x=1;x<w;x++){
          const hi=x+r,lo=x-r-1;
          s+=input[a+(hi>=w?2*w-1-hi:hi)]-input[a+(lo<0?-1-lo:lo)];
          output[a+x]=s/d;
        }
      }
      return;
    }
    // Read consecutive rows and keep the running total for each column.
    const line=new Float64Array(w);
    for(let i=-r;i<=r;i++){
      const a=w*(i<0?-1-i:i);
      for(let j=0;j<w;j++)line[j]+=input[a+j];
    }
    for(let x=0;x<w;x++)output[x]=line[x]/d;
    for(let y=1;y<h;y++){
      const hi=y+r,lo=y-r-1;
      const add=w*(hi>=h?2*h-1-hi:hi),drop=w*(lo<0?-1-lo:lo),row=y*w;
      for(let x=0;x<w;x++){
        line[x]+=input[add+x]-input[drop+x];
        output[row+x]=line[x]/d;
      }
    }
  }
  function model(w,lens=32){
    // Three equal boxes have variance r(r+1) in pixel units on each axis.
    return lobes.map(([angle,weight])=>{
      const nominal=w*lens/36*Math.tan(Math.PI*angle/180);
      const r=Math.max(1,Math.round((Math.sqrt(4*nominal**2+1)-1)/2));
      return {angle,weight,nominal,r,sigma:Math.sqrt(r*(r+1))};
    });
  }
  function spread(a,w,h,settings){
    if(a.length!==w*h)throw Error('Invalid channel size');
    const buffer=new Float64Array(a.length),temp=new Float64Array(a.length),mixed=new Float64Array(a.length);
    for(const {weight,r} of settings){
      for(let round=0;round<3;round++){
        pass(round?buffer:a,temp,w,h,r,1);
        pass(temp,buffer,w,h,r,w);
      }
      for(let i=0;i<a.length;i++)mixed[i]+=buffer[i]*weight;
    }
    return mixed;
  }

  async function decode(set,mood) {
    const record=set.moods[mood];
    if(!record) throw Error('There is no linear image for '+mood);
    const {size:[w,h],steps,groups}=record;
    const ceiling=record.ceiling||steps;
    const table=new Float32Array(ceiling+1);
    for(let i=0;i<=ceiling;i++) table[i]=(2**(i*set.profile.stops/steps)-1)/set.profile.base;
    const passes={};
    for(const [name,blob] of Object.entries(groups)) {
      const data=await expand(blob);
      const slice=w*h*3;
      if(data.length!==slice*2) throw Error('Damaged light pass '+name);
      // Log values use a horizontal delta and two byte planes per image.
      const u=new Uint16Array(slice);
      for(let i=0;i<slice;i++) {
        const delta=data[i]+256*data[slice+i];
        const value=(i%(3*w)<3?0:u[i-3])+delta;
        u[i]=value&65535;
        if(u[i]>ceiling) throw Error('Invalid sample in '+name);
      }
      passes[name]=u;
    }
    const write=transform(set.profile,await expand(set.cube));
    const halo=model(w,record.lens||32);
    let lastLight,light,tail;
    function paint(enabled,pixels,base=true,fraction=0) {
      if(pixels.length!==4*w*h) throw Error('Mismatched display dimensions');
      const list=Object.keys(groups).filter(name=>name==='Natural'?base:enabled.includes(name)).map(name=>passes[name]);
      if(fraction){
        if(!record.ceiling||fraction<0||fraction>1)throw Error('The lens needs unclipped linear samples');
        const key=Number(base)+' '+enabled.join('/');
        if(lastLight!==key){
          lastLight=null;
          light=[];tail=[];
          for(let c=0;c<3;c++){
            const input=new Float64Array(w*h);
            for(const plane of list)for(let i=0,j=c;i<input.length;i++,j+=3)input[i]+=table[plane[j]];
            light.push(input);
            tail.push(spread(input,w,h,halo));
          }
          lastLight=key;
        }
        const [r,g,b]=light,[x,y,z]=tail,t=1-fraction;
        for(let i=0;i<w*h;i++)write(Math.max(0,r[i]*t+x[i]*fraction),Math.max(0,g[i]*t+y[i]*fraction),
          Math.max(0,b[i]*t+z[i]*fraction),pixels,i*4);
        return;
      }
      for(let i=0,j=0;i<w*h*4;i+=4,j+=3) {
        let r=0,g=0,b=0;
        for(let l=0;l<list.length;l++) {
          const plane=list[l];
          r+=table[plane[j]];
          g+=table[plane[j+1]];
          b+=table[plane[j+2]];
        }
        write(r,g,b,pixels,i);
      }
    }
    return {width:w,height:h,paint};
  }
  return {decode,transform,model,spread};
});
