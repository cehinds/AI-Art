// Sampling in local clip time keeps frame stepping, looping and orbiting deterministic.
function impactGeometry(f,axes,scale,strip,dots){
 const i=f-clip.offset,hit=clip.hits.at(-1),step=24/(clip.fps||24)
 const extHit=impactSource()==='event'&&signal
 const age=step*(i-(extHit?extHit.frames[index]:hit))
 const [first,last]=clip.trails[0],pts=clip.arcSamples,times=clip.clock
 if((i<first||i>Math.max(last+7,hit+16))&&!extHit)return
 const read=(key,col)=>pts[clamp(key,0,pts.length-1)].slice(col,col+3)
 function sample(q){
  const k=Math.floor(q),u=q-k
  const spline=col=>{
   const a=read(k-1,col),b=read(k,col),c=read(k+1,col),d=read(k+2,col)
   return b.map((x,j)=>x+.5*u*(c[j]-a[j]+u*(2*a[j]-5*x+4*c[j]-d[j]+u*(3*(x-c[j])+d[j]-a[j]))))
  }
  const root=spline(0),axis=mul(unit(minus(spline(3),root)),1.612)
  return r=>plus(root,mul(axis,r))
 }
 const end=clamp(i,first,last)
 const q=times[end],trailSpan=clip.id==='sweep'?6.9:clip.id==='sequence'?8.3:4.65
 const travel=len(minus(sample(q)(1),sample(times[end-1])(1)))/step
 const power=clip.fps?clamp(.12+travel*1.12,.18,1):1
 const hold=age>=0&&age<=step*(clip.stop||1)
 const start=Math.max(times[first-1],q-trailSpan*(hold?1:.35+.65*power))
 const delta=q-times[end-1]
 const fade=Math.max(0,1-(i-end)*step/3)
 const energy=i<first?0:(hold?.92:clip.fps?power:clamp(delta*.73,.36,1))*fade
 if(energy>0&&q>start){
  const rows=[]
  for(let j=0;j<=48;j++){
   const t=j/48
   const at=sample(start+(q-start)*t)
   const width=(.08+.92*Math.pow(t,.67))*Math.min(1,(q-start)/2.1)
   const strength=energy*t*(1.65-.65*t)
   const rim=.987-.037*(1-t)**2
   const pt=(r,c,a)=>[...at(r),...c,a*strength,1]
   rows.push([
    pt(rim-.59*width,[.94,.022,.005],0),
    pt(rim-.26*width,[1,.055,.013],.25),
    pt(rim-.078*width,[1,.29,.048],.42),
    pt(rim-.018*width,[1,.56,.16],.73),
    pt(rim,[1,.94,.74],1),
    pt(rim+.008*width,[1,.9,.64],.99),
    pt(rim+.026*width,[1,.27,.015],.24),
    pt(rim+.054*width,[1,.12,.01],0)
   ])
  }
  for(let k=1;k<rows[0].length;k++)strip(rows.flatMap(row=>[...row[k-1],...row[k]]))
  for(const [r,w,g] of [[.78,.004,.46],[.87,.003,.63],[.933,.003,.52]]){
   const streak=[]
   for(let j=0;j<=32;j++){
    const t=j/32,p=sample(start+(q-start)*(.19+.8*t)),u=r+.048*(1-t),a=g*energy*Math.sin(t*Math.PI)
    streak.push(...p(u),1,.37,.06,a,1,...p(u+w),1,.81,.43,a,1)
   }
   strip(streak)
  }
 }
 if(age<0||age>6||impactSource()!=='preview'&&!extHit)return
 const origin=extHit?(extHit.point||sample(times[extHit.frames[index]])(.88)):sample(times[hit])(.88),s=age/7,life=(1-s)**2
 const right=axes.slice(0,3),up=axes.slice(3,6)
 const point=(a,r)=>plus(origin,plus(mul(right,r*Math.cos(a)),mul(up,r*Math.sin(a)-.11*s*s)))
 const glow=[]
 if(age<3){
  glow.push(...origin,1,.24,.028,.89*life,.74*scale,...origin,1,.84,.52,life,.275*scale)
  for(let j=0;j<4;j++){
   const a=.27+j*Math.PI*.5,r=(j%2?.157:.268)*life
   strip([...point(a+Math.PI*.5,.024*life),1,.7,.32,life,1,...point(a,r),1,.6,.17,0,1,...point(a-Math.PI*.5,.024*life),1,.95,.85,life,1])
  }
 }
 for(let j=0;j<19;j++){
  const a=j*2.39996+.42,r=(.05+.48*s)*(1+.42*Math.sin(j*71)),width=(.003+.005*life)
  const p=point(a,r),v=plus(mul(right,-Math.sin(a)*width),mul(up,Math.cos(a)*width))
  strip([...plus(p,v),1,.85,.52,life,1,...point(a,r*.49),1,.27,.04,0,1,...minus(p,v),1,.62,.16,life,1])
  glow.push(...p,1,.48,.08,life,scale*.038)
 }
 dots(glow)
}
// CPU fallback in the same projected camera when WebGL is unavailable.
function canvasImpact(f,axes,org,ext){
 if(!clip.arcSamples)return
 const g=world.getContext('2d'),k=world.height/(2*ext[1])
 function project(v){
  const d=minus(v.slice(0,3),org)
  return [world.width*.5+k*dot(d,axes.slice(0,3)),world.height*.5-k*dot(d,axes.slice(3,6))]
 }
 g.save();g.globalCompositeOperation='lighter'
 impactGeometry(f,axes,k,arr=>{
  for(let i=0;i+23<arr.length;i+=8){
   const a=arr.slice(i,i+8),b=arr.slice(i+8,i+16),c=arr.slice(i+16,i+24)
   g.fillStyle='rgba(255,'+Math.round(255*b[4])+','+Math.round(255*b[5])+','+(a[6]+b[6]+c[6])/3+')'
   g.beginPath();g.moveTo(...project(a));g.lineTo(...project(b));g.lineTo(...project(c));g.fill()
  }
 },arr=>{
  for(let i=0;i<arr.length;i+=8){
   const [x,y]=project(arr.slice(i,i+8)),r=arr[i+7]*.5,grad=g.createRadialGradient(x,y,0,x,y,r)
   grad.addColorStop(0,'rgba(255,176,80,'+arr[i+6]+')');grad.addColorStop(1,'rgba(255,70,7,0)')
   g.fillStyle=grad;g.fillRect(x-r,y-r,2*r,2*r)
  }
 })
 g.restore()
}
