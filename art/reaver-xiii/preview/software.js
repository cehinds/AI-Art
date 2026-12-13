// Canvas fallback for browser profiles without WebGL. Same mesh, pose tracks and camera.
function software(){
 window.cpuMode=true
 const g=world.getContext('2d',{alpha:false,willReadFrequently:true}),N=meta.vertices
 const data=store,{bones,wt,poses,mat,tri}=data
 const xyz=Float32Array.from(data.pos,x=>x/9600),norm=Float32Array.from(data.nrm,x=>x/127)
 const blend=clothMixer(data,xyz,norm)
 const X=new Float32Array(N),Y=X.slice(),Z=X.slice(),L=X.slice(),pos=xyz.slice(),normal=norm.slice()
 const shade=[[157,84,41],[31,27,34],[193,147,81],[51,51,68],[71,43,40],[55,44,54],[238,37,24],[189,177,151],[193,202,224],[76,83,107],[53,50,65],[242,43,15],[176,126,61],[138,23,50],[91,14,31]]
 if(index===0){shade[3]=[70,68,66];shade[9]=[97,101,106];shade[4]=[104,66,41];shade[13]=[55,64,68];shade[14]=[32,35,38]}
 shade.push([154,177,201],[44,57,81],[82,215,255])
 const ramp=new Uint32Array(shade.length*256)
 for(const [i,[r,g,b]] of shade.entries())for(let j=0;j<256;j++){
  const f=.42+j/188,spec=Math.max(0,j-164)*(i>=13?.27:1.55)
  ramp[i*256+j]=0xff000000|(Math.min(255,b*f+spec)<<16)|(Math.min(255,g*f+spec)<<8)|Math.min(255,r*f+spec)
 }
 let last=-1,revision,depth,img,rgba
 function pose(f){
  const [p,n]=blend(f);xyz.set(p);norm.set(n)
  for(let i=0,j=0;i<N;i++,j+=3){
   const x=xyz[j],y=xyz[j+1],z=xyz[j+2],u=norm[j],v=norm[j+1],w=norm[j+2]
   let px=0,py=0,pz=0,nx=0,ny=0,nz=0,sum=0
   for(let k=i*4;k<i*4+4;k++){
    const a=wt[k];if(!a)continue
    const m=16*(f*meta.groups.length+bones[k])
    px+=a*(poses[m]*x+poses[m+4]*y+poses[m+8]*z+poses[m+12])
    py+=a*(poses[m+1]*x+poses[m+5]*y+poses[m+9]*z+poses[m+13])
    pz+=a*(poses[m+2]*x+poses[m+6]*y+poses[m+10]*z+poses[m+14])
    nx+=a*(poses[m]*u+poses[m+4]*v+poses[m+8]*w)
    ny+=a*(poses[m+1]*u+poses[m+5]*v+poses[m+9]*w)
    nz+=a*(poses[m+2]*u+poses[m+6]*v+poses[m+10]*w)
    sum+=a;if(a===255)break
   }
   pos[j]=px/sum;pos[j+1]=py/sum;pos[j+2]=pz/sum
   const len=Math.sqrt(nx*nx+ny*ny+nz*nz)||1
   normal[j]=nx/len;normal[j+1]=ny/len;normal[j+2]=nz/len
  }
  last=f
 }
 return (f,a,o,e,mask=false)=>{
  if(f!==last||revision!==poseRevision){pose(f);revision=poseRevision}
  const W=world.width,H=world.height,s=H/(2*e[1])
  if(!img||img.width!==W||img.height!==H){
   depth=new Float32Array(W*H);img=g.createImageData(W,H);rgba=new Uint32Array(img.data.buffer)
  }
  depth.fill(-100);rgba.fill(0)
  const sx=W/2-s*(o[0]*a[0]+o[1]*a[1]),sy=H/2+s*(o[0]*a[3]+o[1]*a[4]+o[2]*a[5])
  const min=cape&&!mask?0:meta.cloth
  for(let i=min,j=i*3;i<N;i++,j+=3){
   const x=pos[j],y=pos[j+1],z=pos[j+2]
   X[i]=sx+s*(x*a[0]+y*a[1]);Y[i]=sy-s*(x*a[3]+y*a[4]+z*a[5]);Z[i]=x*a[6]+y*a[7]+z*a[8]
   let u=normal[j],v=normal[j+1],w=normal[j+2],cos=u*a[6]+v*a[7]+w*a[8]
   if(cos<0){u=-u;v=-v;w=-w;cos=-cos}
   const diffuse=Math.max(0,-u*.44-v*.49+w*.75),r=1-cos
   const spec=Math.max(0,2*cos*diffuse+a[6]*.44+a[7]*.49-a[8]*.75)
   const t=spec*spec*spec*spec
   L[i]=Math.min(255,24+133*diffuse+39*Math.max(w,0)+57*Math.max(0,u)+r*r*r*90+t*t*t*111)
  }
  for(let t=0;t<tri.length;t+=3){
   const i=tri[t],j=tri[t+1],k=tri[t+2]
   if(i<min)continue
   const x=X[i],y=Y[i],x1=X[j],y1=Y[j],x2=X[k],y2=Y[k]
   const left=Math.max(0,Math.ceil(Math.min(x,x1,x2))),right=Math.min(W-1,Math.floor(Math.max(x,x1,x2)))
   if(left>right)continue
   const top=Math.max(0,Math.ceil(Math.min(y,y1,y2))),bottom=Math.min(H-1,Math.floor(Math.max(y,y1,y2)))
   if(top>bottom)continue
   const dx=x1-x,dy=y1-y,bx=x2-x,by=y2-y,det=dx*by-dy*bx
   if(Math.abs(det)<.00001)continue
   const ax=by/det,ay=-bx/det,cx=-dy/det,cy=dx/det
   const z=Z[i],zu=Z[j]-z,zv=Z[k]-z,l=L[i],lu=L[j]-l,lv=L[k]-l,offset=mat[i]*256
   for(let py=top;py<=bottom;py++){
    let u=(left-x)*ax+(py-y)*ay,v=(left-x)*cx+(py-y)*cy
    for(let px=left,p=py*W+left;px<=right;px++,p++,u+=ax,v+=cx){
     if(u<-.00001||v<-.00001||u+v>1.00001)continue
     const h=z+zu*u+zv*v
     if(h<=depth[p])continue
     depth[p]=h;rgba[p]=ramp[offset+((l+lu*u+lv*v)|0)]
    }
   }
  }
  if(mask){
   for(let i=0;i<rgba.length;i++)rgba[i]=rgba[i]?0xffffffff:0xff000000
   g.putImageData(img,0,0);return
  }
  const grad=g.createRadialGradient(W*.5,H*.45,0,W*.5,H*.45,Math.max(W,H)*.66)
  grad.addColorStop(0,'#413d46');grad.addColorStop(1,'#101116')
  g.fillStyle=grad;g.fillRect(0,0,W,H)
  if(a[8]>.002){
   g.save();g.transform(s*a[0],-s*a[3],s*a[1],-s*a[4],sx,sy)
   if(grid){
    g.beginPath()
    for(let i=-3;i<=3;i+=.5){g.moveTo(-3,i);g.lineTo(3,i);g.moveTo(i,-3);g.lineTo(i,3)}
    g.strokeStyle='#e8c79520';g.lineWidth=1/s;g.stroke()
    g.beginPath();g.arc(0,0,1,0,Math.PI*2);g.strokeStyle='#e8c79566';g.stroke()
   }
   g.restore()
  }
  const bg=g.getImageData(0,0,W,H),back=new Uint32Array(bg.data.buffer)
  for(let i=0;i<rgba.length;i++)if(!rgba[i])rgba[i]=back[i]
  g.putImageData(img,0,0)
 }
}
