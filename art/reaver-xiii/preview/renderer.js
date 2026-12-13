async function loadData(){
 const encoded=document.getElementById('pack'+index).textContent.trim(),bytes=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))
 const chunks=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
 const buf=await new Response(chunks).arrayBuffer()
 const types={i2:Int16Array,i1:Int8Array,u1:Uint8Array,u4:Uint32Array,f4:Float32Array}
 for(const [k,offset,n,t] of meta.arrays)store[k]=new types[t](buf,offset,n)
 const canonical=['bronze','dark','gold','iron','leather','lining','ruby','scar','silver','steel','The Fallen | Blued steel','The Fallen | Last breath','The Fallen | Smoked gold','velvet','wine','Moonstone','Nightfall','Skyfire']
 const lut=meta.mats.map(n=>n==='silk'?13:canonical.indexOf(n))
 if(lut.some(x=>x<0))throw Error('Unknown material')
 for(let k=0;k<store.mat.length;k++)store.mat[k]=lut[store.mat[k]]
 document.getElementById('pack'+index).remove()
}
function basis(a,b){
 const x=Math.sin(a*D),y=Math.cos(a*D),u=Math.sin(b*D),v=Math.cos(b*D)
 return [y,x,0,-x*u,y*u,v,x*v,-y*v,u]
}
const vert=`#version 300 es
precision highp float;
layout(location=0)in vec3 xyz;
layout(location=1)in vec3 normal;
layout(location=2)in float material;
layout(location=3)in vec4 joints;
layout(location=4)in vec4 influence;
uniform mat4 transforms[${meta.groups.length}];
uniform mat3 axes;
uniform vec3 origin;
uniform vec2 extents;
uniform bool cape;
out vec3 norm,point,bindPos;
flat out int surface;
void main(){
 ivec4 j=ivec4(joints);
 if(j.x==0&&!cape){gl_Position=vec4(3,3,3,1);return;}
 mat4 m=transforms[j.x];
 if(influence.x<.999){
   vec4 w=influence/dot(influence,vec4(1));
   m=m*w.x+transforms[j.y]*w.y+transforms[j.z]*w.z+transforms[j.w]*w.w;
 }
 bindPos=xyz;
 point=(m*vec4(xyz,1)).xyz;
 norm=mat3(m)*normal;
 surface=int(material);
 vec3 p=(point-origin)*axes;
 gl_Position=vec4(p.xy/extents,-p.z*.15,1);
}`
const common=`
uniform mat3 axes,lightAxes;
uniform vec3 origin;
uniform vec2 extents;
uniform highp sampler2DShadow shadowMap;
float occlusion(vec3 p,float bias){
 vec3 r=(p-vec3(0,0,1.24))*lightAxes;
 vec3 tex=vec3(.5+r.xy/5.6,.5-.075*r.z-bias);
 float s=0.;
 for(int x=-1;x<=1;++x)for(int y=-1;y<=1;++y)
 s+=texture(shadowMap,tex+vec3(float(x),float(y),0.)*.00078);
 return s/9.;
}`
const frag=`#version 300 es
precision highp float;
in vec3 norm,point,bindPos;
flat in int surface;
out vec4 color;
`+common+`
const vec3 pigment[18]=vec3[](
vec3(.41,.14,.044),vec3(.011,.009,.016),vec3(.66,.39,.135),vec3(.024,.028,.049),
vec3(.047,.019,.021),vec3(.034,.026,.04),vec3(.84,.013,.008),vec3(.52,.48,.4),
vec3(.69,.74,.84),vec3(.062,.078,.119),vec3(.018,.022,.036),vec3(.82,.019,.004),
vec3(.5,.28,.094),vec3(.309,.012,.039),vec3(.132,.005,.019),vec3(.28,.36,.46),vec3(.029,.049,.084),vec3(.032,.36,.69));
float hash(vec3 p){p=fract(p*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
float grain3d(vec3 p){
 vec3 u=fract(p),v=floor(p);
 u=u*u*(3.-2.*u);
 vec3 a=vec3(1,0,0),b=vec3(0,1,0),c=vec3(0,0,1);
 return mix(mix(mix(hash(v),hash(v+a),u.x),mix(hash(v+b),hash(v+a+b),u.x),u.y),
  mix(mix(hash(v+c),hash(v+a+c),u.x),mix(hash(v+b+c),hash(v+a+b+c),u.x),u.y),u.z);
}
float card(vec3 d,vec3 v,vec2 width,float gloss){
 vec3 x=normalize(cross(v,vec3(.0,.0,1.)));
 vec3 y=cross(v,x);
 float q=dot(d,v);
 vec2 uv=abs(vec2(dot(d,x),dot(d,y)))/max(.001,q);
 vec2 fade=smoothstep(width-vec2(gloss),width+vec2(gloss),uv);
 return (1.-fade.x)*(1.-fade.y)*smoothstep(.0,.6,q);
}
void main(){
 vec3 V=axes[2],N=normalize(norm);
 if(dot(N,V)<0.)N=-N;
 vec3 L=lightAxes[2],B=normalize(vec3(1.,.37,.66));
 int i=surface;
 bool fabric=(i>=13&&i<15)||i==4||i==5;
 bool trim=i==0||i==2||i==12;
 bool red=i==6||i==11;
 vec3 base=pigment[i];
 if(${index===0?'true':'false'}){
  if(i==3)base=vec3(.062,.061,.058);
  if(i==9)base=vec3(.118,.126,.137);
  if(i==2)base=vec3(.38,.24,.13);
  if(i==4)base=vec3(.155,.065,.031);
  if(i==13)base=vec3(.049,.057,.063);
  if(i==14)base=vec3(.022,.025,.027);
 }
 float a=max(0.,dot(N,L)),b=max(0.,dot(N,B)),f=pow(1.-clamp(dot(V,N),0.,1.),3.);
 float visibility=.24+.76*occlusion(point,.00034+.00045*(1.-a));
 vec3 light=vec3(.25,.26,.35)+max(0.,N.z)*vec3(.27,.31,.38);
 light+=vec3(1.32,1.14,1.)*visibility*a+vec3(.58,.34,.22)*b;
 vec3 H=normalize(L+V);
 float glossy=pow(max(0.,dot(N,H)),fabric?20.:trim?46.:68.);
 vec3 reflected=reflect(-V,N);
 float band=exp(-pow(abs(reflected.z-.40)*5.,2.))*.53+exp(-pow(abs(reflected.z+.24)*12.,2.))*.22;
 vec3 tint=trim?vec3(1,.73,.37):vec3(.74,.83,1.);
 float rough=fabric?.05:trim?.78:.46;
 vec3 c=base*light+rough*tint*(glossy*visibility*1.9+band*.46+pow(b,9.)*.48);
 c+=f*(.18+.79*b)*(fabric?base*1.33:tint*.49);
 if(red)c+=vec3(.39,.007,.001);
 if(i==17)c+=vec3(.035,.43,.84);
 if(i==11)c+=vec3(.68,.061,.009);
 if(i==1)c*=.61;
 if(${store.coarse?'true':'false'}){
  vec3 grain=bindPos*(fabric?vec3(252.):vec3(35.,35.,490.));
  float k=hash(floor(grain))-.5;
  float mask=1.-smoothstep(.9,4.,length(fwidth(grain)));
  c*=1.+mask*k*(fabric?.19:.105);
  c*=.82+.18*smoothstep(.015,.3,point.z);
  c*=.86+.14*occlusion(point-N*.013,.0014);
  if(!fabric && !red)c+=.044*tint*f*visibility;
 }else c*=.982+.036*hash(floor(point*470.));
 if(${meta.edition===13?'true':'false'}){
  bool hideMat=i==4;
  bool metal=!fabric && i!=1 && !red && i!=17;
  float fleck=grain3d(bindPos*48.)-.5,patina=grain3d(bindPos*13.)-.5;
  vec3 uvw=bindPos*(metal?vec3(54,81,460):vec3(296));
  float freq=1.-smoothstep(.65,2.4,length(fwidth(uvw)));
  float grain=(grain3d(uvw)-.5)*freq;
  if(i==9)base=vec3(.28,.296,.303);
  if(i==3)base=vec3(.115,.134,.15);
  if(i==2)base=vec3(.41,.24,.088);
  if(i==0)base=vec3(.23,.125,.049);
  if(i==4)base=vec3(.096,.036,.018);
  if(i==13)base=${index===0?'vec3(.054,.065,.068)':'vec3(.166,.009,.022)'};
  if(i==14)base=${index===0?'vec3(.023,.03,.032)':'vec3(.083,.005,.012)'};
  float ao=mix(.64,1.,occlusion(point-.019*N,.0012))*mix(.72,1.,occlusion(point-.051*N,.0031));
  ao*=.72+.28*smoothstep(.0,.18,point.z);
  float m=metal?.83:.028;
  float rho=clamp((metal?(trim?.38:.305):hideMat?.56:.85)+.12*patina+.12*fleck+.21*grain,.18,.95);
  base*=1.+.42*patina+.29*fleck+.48*grain;
  vec3 R=normalize(reflected+vec3(grain*.058,fleck*.012,grain*.03));
  vec3 room=mix(vec3(.077,.065,.059),vec3(.39,.441,.49),smoothstep(-.38,.7,R.z));
  room*=.36+.64*smoothstep(-.2,.41,abs(R.z));
  vec3 window=normalize(vec3(-.57,-.76,.49));
  vec3 strip=normalize(vec3(.68,.53,.28));
  vec3 fill=normalize(vec3(.75,-.59,.17));
  float blur=rho*1.02;
  room+=vec3(2.95,2.72,2.45)*card(R,window,vec2(.41,.72),blur)*visibility;
  room+=vec3(2.1,2.6,3.2)*card(R,strip,vec2(.135,.86),blur);
  room+=vec3(1.3,1.09,.89)*card(R,fill,vec2(.23,.53),blur);
  room+=vec3(1.3,1.43,1.55)*smoothstep(.78,1.,R.z);
  float key=max(dot(N,window),0.);
  vec3 radiance=vec3(.196,.224,.245)+max(N.z,0.)*.24+vec3(1.65,1.49,1.32)*key*visibility+vec3(.83,.68,.51)*max(dot(N,fill),0.)*.6+vec3(.54,.66,.87)*max(dot(N,strip),0.);
  vec3 F0=mix(vec3(.038),base,m);
  vec3 F=F0+(max(vec3(1.-rho),F0)-F0)*pow(1.-clamp(dot(N,V),0.,1.),5.);
  c=(1.-m)*base*radiance*ao+F*room*ao*(1.04-.77*rho);
  if(fabric&&!hideMat)c+=f*(.05+.47*b)*sqrt(base)*ao;
  if(i==1)c*=.4;
  if(i==17)c+=vec3(.02,.31,.57);
  if(red)c+=vec3(.05,.002,.001);
  c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.);
 }else c=c/(.95+.39*c);
 color=vec4(pow(c,vec3(.4545)),1.);
}`
const floorVS=`#version 300 es
precision highp float;
out vec2 uv;
void main(){uv=vec2((gl_VertexID==1)?3.:-1.,(gl_VertexID==2)?3.:-1.);gl_Position=vec4(uv,.99,1.);}`
const floorFS=`#version 300 es
precision highp float;
in vec2 uv;
uniform bool grid;
uniform vec3 soleR,soleL,heelR,heelL;
float contactPatch(vec2 p,vec3 toe,vec3 ankle){
 vec2 span=ankle.xy-toe.xy;
 float s=clamp(dot(p-toe.xy,span)/max(.0001,dot(span,span)),0.,1.);
 vec2 d=p-toe.xy-s*span;
 float h=mix(toe.z,ankle.z-.132,s);
 return exp(-max(0.,h)*12.-dot(d,d)*66.);
}
out vec4 color;
`+common+`
void main(){
 vec3 ray=axes[2],p=origin+axes[0]*uv.x*extents.x+axes[1]*uv.y*extents.y;
 vec3 bg=mix(vec3(.26,.249,.275),vec3(.061,.067,.088),smoothstep(0.,1.32,length(uv*vec2(.86,1.))));
 if(ray.z>.0001){
   vec2 t=p.xy-ray.xy*(p.z/ray.z);
   float r=length(t);
   vec2 line=abs(fract(t*2.-.5)-.5)/max(fwidth(t*2.),vec2(.001));
   float strength=1.-min(1.,min(line.x,line.y));
   float ring=1.-smoothstep(0.,max(.002,fwidth(r)*1.4),abs(r-1.));
   float fade=1.-smoothstep(1.2,3.65,r);
   bg=mix(bg,vec3(.124,.116,.132),fade*.42);
   if(grid)bg+=vec3(.125,.11,.076)*(strength*.58+ring)*fade;
   float shade=0.;
   if(r<2.65){
    float reach=.008+.038*smoothstep(.14,1.44,r);
    for(int j=0;j<6;j++){
     float a=float(j)*2.39996;
     vec2 tap=t+vec2(cos(a),sin(a))*reach*sqrt(float(j));
     shade+=(1.-occlusion(vec3(tap,0.),.0005))/6.;
    }
   }
   float contact=max(contactPatch(t,soleR,heelR),contactPatch(t,soleL,heelL));
   bg*=max(.14,1.-.37*shade*fade-.23*exp(-r*r*4.)-${store.coarse?'.64':'.47'}*contact);
 }
 color=vec4(bg,1.);
}`
function clothMixer(data,xyz,nn){
 const n=meta.cloth*3,baseP=xyz.slice(0,n),baseN=nn.slice(0,n),outP=baseP.slice(),outN=baseN.slice()
 const dv=data.delta,sc=data.scale
 function cloth(f){
  outP.set(baseP);outN.set(baseN)
  for(let m=0;m<data.scale.length/6;m++){
    const a=data.coeff[f*(data.scale.length/6)+m]
    if(Math.abs(a)<.0002)continue
    let x=m*6;const ax=a*sc[x],ay=a*sc[x+1],az=a*sc[x+2],nx=a*sc[x+3],ny=a*sc[x+4],nz=a*sc[x+5]
    for(let j=0,k=m*n*2;j<n;j+=3,k+=6){
     outP[j]+=dv[k]*ax;outP[j+1]+=dv[k+1]*ay;outP[j+2]+=dv[k+2]*az
     outN[j]+=dv[k+3]*nx;outN[j+1]+=dv[k+4]*ny;outN[j+2]+=dv[k+5]*nz
    }
  }
  return [outP,outN]
 }
 return cloth
}
function setup(){
 const gl=world.getContext('webgl2',{alpha:true,antialias:true,preserveDrawingBuffer:true})
 if(!gl)return null
 function program(a,b){
  const p=gl.createProgram()
  for(const [type,s] of [[gl.VERTEX_SHADER,a],[gl.FRAGMENT_SHADER,b]]){
   const sh=gl.createShader(type);gl.shaderSource(sh,s);gl.compileShader(sh)
   if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh))
   gl.attachShader(p,sh)
  }
  gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p))
  const u={}
  for(const k of ['origin','extents','axes','lightAxes','shadowMap','grid','transforms','cape','soleR','soleL','heelR','heelL'])u[k]=gl.getUniformLocation(p,k)
  return {p,u}
 }
 const drawEffects=liveEffects(gl,program)
 const silhouette=program(vert,'#version 300 es\nprecision highp float;out vec4 color;void main(){color=vec4(1.);}')
 const solid=program(vert,frag),floor=program(floorVS,floorFS),depth=program(vert,'#version 300 es\nprecision highp float;void main(){}')
 const shadow=gl.createTexture(),fb=gl.createFramebuffer(),light=basis(-42,49)
 gl.bindTexture(gl.TEXTURE_2D,shadow)
 gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,896,896,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null)
 for(const [key,val] of [[gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,key,val)
 gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,shadow,0);gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE)
 const vao=gl.createVertexArray();gl.bindVertexArray(vao)
 function attr(loc,data,size,type,norm=false){
   let b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,data,loc<2?gl.DYNAMIC_DRAW:gl.STATIC_DRAW)
   gl.vertexAttribPointer(loc,size,type,norm,0,0);gl.enableVertexAttribArray(loc);return b
 }
 const data=store,xyz=Float32Array.from(data.pos,x=>x/9600),nn=Float32Array.from(data.nrm,x=>x/127)
 const posB=attr(0,xyz,3,gl.FLOAT),normB=attr(1,nn,3,gl.FLOAT)
 attr(2,data.mat,1,gl.UNSIGNED_BYTE);attr(3,data.bones,4,gl.UNSIGNED_BYTE);attr(4,data.wt,4,gl.UNSIGNED_BYTE,true)
 const idx=new Uint32Array(data.tri.length+(data.coarse?.length||0))
 idx.set(data.tri);if(data.coarse)idx.set(data.coarse,data.tri.length)
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,idx,gl.STATIC_DRAW)
 const blend=clothMixer(data,xyz,nn)
 function cloth(f){
  const [outP,outN]=blend(f)
  gl.bindBuffer(gl.ARRAY_BUFFER,posB);gl.bufferSubData(gl.ARRAY_BUFFER,0,outP)
  gl.bindBuffer(gl.ARRAY_BUFFER,normB);gl.bufferSubData(gl.ARRAY_BUFFER,0,outN)
 }
 let last=-1,shown,revision
 const stride=meta.groups.length*16
 return (f,axes,org,ext,mask=false)=>{
  const mats=data.poses.subarray(f*stride,(f+1)*stride)
  function use({p,u},a,o,e){
    gl.useProgram(p)
    gl.uniformMatrix3fv(u.axes,false,a);gl.uniform3fv(u.origin,o);gl.uniform2fv(u.extents,e)
    gl.uniformMatrix3fv(u.lightAxes,false,light);gl.uniform1i(u.grid,grid);gl.uniform1i(u.cape,cape)
    gl.uniformMatrix4fv(u.transforms,false,mats)
  }
  function draw(shadow=false){const low=data.coarse&&(shadow||window.orbiting||ext[1]>2.3);gl.bindVertexArray(vao);gl.enable(gl.DEPTH_TEST);gl.drawElements(gl.TRIANGLES,low?data.coarse.length:data.tri.length,gl.UNSIGNED_INT,low?data.tri.byteLength:0)}
  if(mask){
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,world.width,world.height)
    gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT)
    use(silhouette,axes,org,ext);gl.uniform1i(silhouette.u.cape,false);draw();return
  }
  if(f!==last||cape!==shown||revision!==poseRevision){revision=poseRevision;
    if(cape)cloth(f)
    gl.bindTexture(gl.TEXTURE_2D,null);gl.bindFramebuffer(gl.FRAMEBUFFER,fb)
    gl.viewport(0,0,896,896);gl.clear(gl.DEPTH_BUFFER_BIT)
    use(depth,light,[0,0,1.24],[2.8,2.8]);draw(true)
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindTexture(gl.TEXTURE_2D,shadow);last=f;shown=cape
  }
  gl.viewport(0,0,world.width,world.height);gl.clear(gl.DEPTH_BUFFER_BIT)
  gl.bindVertexArray(null);gl.disable(gl.DEPTH_TEST);use(floor,axes,org,ext);
  for(const [k,id] of [['soleR',12],['soleL',20],['heelR',11],['heelL',19]])gl.uniform3fv(floor.u[k],data.joints.subarray(f*63+id*3,f*63+id*3+3))
  if(window.spriteExport){gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT)}else gl.drawArrays(gl.TRIANGLES,0,3)
  use(solid,axes,org,ext);draw()
  if(effects)drawEffects(f,axes,org,ext)
 }
}
