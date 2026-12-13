// A ribbon sampled from the live mesh markers, in the same depth buffer as the armor.
function liveEffects(gl,program){
 const fx=program(`#version 300 es
 precision highp float;
 layout(location=0)in vec3 xyz;
 layout(location=1)in vec4 tint;
 layout(location=2)in float radius;
 uniform mat3 axes;
 uniform vec3 origin;
 uniform vec2 extents;
 out vec4 shade;
 void main(){
  vec3 v=(xyz-origin)*axes;
  gl_Position=vec4(v.xy/extents,-v.z*.15,1.);
  gl_PointSize=radius;
  shade=tint;
 }`,`#version 300 es
 precision highp float;
 in vec4 shade;out vec4 color;
 uniform bool grid;
 void main(){
  float power=1.;
  if(grid){float r=length(gl_PointCoord-.5)*2.;power=pow(max(0.,1.-r*r),2.7);}
  color=vec4(shade.rgb,shade.a*power);
 }`)
 const vao=gl.createVertexArray(),buf=gl.createBuffer()
 gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buf)
 for(const [i,n,o] of [[0,3,0],[1,4,12],[2,1,28]]){
  gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,32,o)
 }
 gl.bindVertexArray(null)
 return (f,axes,org,ext)=>{
  const i=f-clip.offset,p=store.points,scale=world.height/(ext[1]*2)
  const marker=(t,j)=>Array.from(p.slice(12*t+j,12*t+j+3))
  const trail=clip.trails.find(([a,b])=>i>=a&&i<=b+1)
  const step=24/(clip.fps||24),phase=i*step
  const cast=clip.id==='cast'&&phase>=8&&phase<25
  const landings=[]
  if(clip.fps){
   for(const id of [12,20]){
    const height=k=>store.joints[(clip.offset+k)*63+id*3+2]
    for(let k=i;k>Math.max(0,i-26);k--){
     if(height(k)<.001&&height(k-1)>=.001&&height(Math.max(0,k-6))>.009){
       landings.push([id,k,(i-k)*step]);break
     }
    }
   }
  }else{
   const k=clip.id==='smash'?clip.hits.at(-1):clip.id==='evade'?13:-100
   if(i>=k&&i<=k+10)landings.push([12,k,i-k],[20,k,i-k])
  }
  if(!clip.arcSamples&&!trail&&!cast&&!landings.length)return
  gl.useProgram(fx.p);gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buf)
  gl.uniformMatrix3fv(fx.u.axes,false,axes);gl.uniform3fv(fx.u.origin,org);gl.uniform2fv(fx.u.extents,ext)
  gl.enable(gl.BLEND);gl.depthMask(false);gl.blendFunc(gl.SRC_ALPHA,gl.ONE)
  const draw=(mode,vertices)=>{
   if(!vertices.length)return
   gl.uniform1i(fx.u.grid,mode===gl.POINTS)
   gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(vertices),gl.DYNAMIC_DRAW)
   gl.drawArrays(mode,0,vertices.length/8)
  }
  if(clip.arcSamples)impactGeometry(f,axes,scale,v=>draw(gl.TRIANGLE_STRIP,v),v=>draw(gl.POINTS,v))
  else if(trail){
   const end=Math.min(i,trail[1])+clip.offset,start=Math.max(end-2,clip.offset+trail[0]-1)
   const intensity=clamp(len(minus(marker(end,3),marker(end-1,3)))*1.5,0,1)*(i>trail[1]?.32:1)
   const band=[],line=[]
   for(let j=0;j<=24;j++){
    const t=j/24,time=start+(end-start)*t,k=Math.min(end-1,Math.floor(time)),u=time-k
    const a=marker(k,0),b=marker(k+1,0),dir=minus(marker(k,3),a),dir2=minus(marker(k+1,3),b)
    const anchor=mix(a,b,u),normal=cross(dir,dir2)
    const v=len(normal)<1e-8?dir:turn(normal,u*ang(dir,dir2)).dir(dir)
    const at=r=>plus(anchor,mul(v,r)),glow=t*t*intensity
    band.push(...at(.98-.46*t),.5,.04,.015,0,1,...at(.99),1,.52,.19,.39*glow,1)
    line.push(...at(.977),1,.57,.24,glow*.42,1,...at(.986),1,.90,.65,glow*.82,1)
   }
   draw(gl.TRIANGLE_STRIP,band);draw(gl.TRIANGLE_STRIP,line)
  }
  const sparks=[]
  if(cast){
   const w=Math.min(1,(phase-8)/8,(25-phase)/6),o=marker(f,6)
   sparks.push(...o,1,.18,.035,w*.7,.4*scale)
   for(let j=0;j<13;j++){
    const a=j*2.4+phase*.19,r=.075+.032*(j%4)+Math.max(0,phase-18)*.026
    sparks.push(...plus(o,[r*Math.cos(a),r*Math.sin(a),.012*(j-6)+.042*Math.sin(3*a)]),1,j%3?.64:.08,.14,w,.031*scale)
   }
  }
  if(landings.length){
   gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
   const weight=(clip.id==='smash'?1:.58)*(clip.fps&&(index===0)?.62:1)
   for(const [id,landing,age] of landings){
    const t=(age+.5)/11
    const idx=(clip.offset+landing)*63+id*3,joint=store.joints
    for(let j=0;j<24;j++){
     const a=j*2.399,r=(.07+weight*Math.sqrt(t)*(.23+.065*(j%5)))
     sparks.push(joint[idx]+Math.cos(a)*r,joint[idx+1]+Math.sin(a)*r,.026+.09*Math.sin(t*2.8)*weight,.69,.53,.39,(1-t)*weight*.34,(.088+t*.24)*scale)
    }
   }
  }
  draw(gl.POINTS,sparks)
  gl.depthMask(true);gl.disable(gl.BLEND);gl.bindVertexArray(null)
 }
}
