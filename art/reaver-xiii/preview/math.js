// Studio corrections use world-space pivots and column-major matrices exported from Blender.
let poseRevision=0
const plus=(a,b)=>a.map((x,i)=>x+b[i]),minus=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,k)=>a.map(x=>x*k)
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u]
const len=a=>Math.hypot(...a),unit=a=>mul(a,1/(len(a)||1)),ang=(a,b)=>Math.acos(clamp(dot(unit(a),unit(b)),-1,1))/D
const mix=(a,b,t)=>plus(a,mul(minus(b,a),t)),X=[1,0,0],Y=[0,1,0],Z=[0,0,1],zero=[0,0,0]
function turn(axis,degrees,from=zero,to=from){
 const v=unit(axis),s=Math.sin(degrees*D),c=Math.cos(degrees*D)
 const dir=x=>plus(plus(mul(x,c),mul(cross(v,x),s)),mul(v,dot(x,v)*(1-c)))
 return {dir,pt:x=>plus(to,dir(minus(x,from)))}
}
function align(a,b,from,to){
 const axis=cross(a,b)
 return turn(len(axis)>1e-9?axis:Z,len(axis)>1e-9?ang(a,b):0,from,to)
}
