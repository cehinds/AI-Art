// Temporary 3D pose used between takes. All cached frames remain immutable.
const strideM=meta.groups.length*16, modes=meta.arrays.find(r=>r[0]==="scale")[2]/6
const fields={poses:strideM,joints:63,points:12,coeff:modes}
function readFrame(f){
 const out={}
 for(const [k,n] of Object.entries(fields))out[k]=store[k].slice(f*n,(f+1)*n)
 return out
}
function writeFrame(f,src){
 for(const [k,n] of Object.entries(fields))store[k].set(src[k],f*n)
 poseRevision++
}
const trip=(a,k)=>[a[k],a[k+1],a[k+2]]
const names=meta.groups.map(n=>n.replace('bone:','').split(' |')[0])
function bridge(A,B,w){
 const J=s=>Array.from({length:21},(_,k)=>trip(s.joints,3*k))
 const a=J(A),b=J(B),p=a.map((v,i)=>mix(v,b[i],w))
 const m=A.poses.slice(),result={poses:m,points:B.points.slice(),coeff:A.coeff.map((x,i)=>x+(B.coeff[i]-x)*w)}
 // Shortest rotation from one orthonormal basis to the next, also stable near 180 degrees.
 const frame=(s,k)=>[0,4,8].map(i=>unit(trip(s.poses,k*16+i)))
 function relative(k){
  const from=frame(A,k),to=frame(B,k)
  const d=from.map((v,i)=>cross(v,to[i])).reduce(plus,zero)
  const angle=Math.acos(clamp((from.reduce((q,v,i)=>q+dot(v,to[i]),0)-1)/2,-1,1))
  const axis=len(d)>1e-6?d:from.map((v,i)=>plus(v,to[i])).sort((x,y)=>len(y)-len(x))[0]
  return turn(axis,w*angle/D).dir
 }
 const place=(k,dir,x,y)=>{
  for(const i of [0,4,8,12]){
   const v=trip(A.poses,k*16+i)
   m.set(i===12?plus(y,dir(minus(v,x))):dir(v),k*16+i)
  }
 }
 const idx=names.indexOf('Greatsword'),spin=relative(idx)
 const root=mix(trip(A.points,0),trip(B.points,0),w)
 const rigid=v=>plus(root,spin(minus(v,trip(A.points,0))))
 for(const i of [0,3,6])result.points.set(rigid(trip(A.points,i)),i)
 result.points.set(mix(trip(A.points,9),trip(B.points,9),w),9)
 const targets={}
 for(const j of [5,13]){
  const tag=j===5?'.R':'.L'
  p[j+2]=rigid(a[j+2]);p[j+3]=rigid(a[j+3])
  const lift=Math.min(.076,len(minus(a[j+7],b[j+7]))*.17)*Math.sin(Math.PI*w)
  const pivot=j+7,footRotation=relative(names.indexOf('Sabatons'+tag))
  p[pivot][2]+=lift
  p[j+6]=plus(p[pivot],footRotation(minus(a[j+6],a[pivot])))
  for(const start of [j,j+4]){
   const leg=start!==j,mid=start+1,end=mid+1
   const x=p[start],y=p[end],u=unit(minus(y,x)),l=Math.max(.0001,len(minus(y,x)))
   const r=len(minus(a[mid],a[start])),s=len(minus(a[end],a[mid]))
   const along=clamp((l*l+r*r-s*s)/(2*l),0,r)
   const v=minus(p[mid],x),pole=unit(minus(v,mul(u,dot(v,u))))
   p[mid]=plus(x,plus(mul(u,along),mul(pole,Math.sqrt(Math.max(0,r*r-along*along)))))
   const chain=leg?[['Thigh'],['Greave']]:[['Arm','Shoulder','Lame'],['Vambrace','Couter','Sleeve']]
   for(const [o,parts] of chain.entries())for(const name of parts)targets[name+tag]=start+o
  }
 }
 for(const [k,name] of names.entries()){
  if(name==='Greatsword'||name.startsWith('Wrist')){
   place(k,spin,trip(A.points,0),root);continue
  }
  const j=targets[name],r=relative(k)
  if(j!==undefined){
   const corr=align(r(minus(a[j+1],a[j])),minus(p[j+1],p[j]))
   place(k,v=>corr.dir(r(v)),a[j],p[j])
  }else{
   const key=/^(Toe|Sabatons)/.test(name)?(name.endsWith('.R')?12:20):/Helm|Neck/.test(name)?3:/Mantle|Cuirass|Scapula/.test(name)?2:0
   place(k,r,a[key],p[key])
  }
 }
 result.joints=p.flat()
 return result
}
