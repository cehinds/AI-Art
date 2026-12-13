const $=id=>document.getElementById(id),panes=[...document.querySelectorAll('article')]
const actors=[],cam={yaw:31,pitch:10,zoom:1,x:0,y:0}
const options={detail:false,fx:true,cape:true,grid:false,balance:false,turn:false,elbows:false,tour:true}

const ids=['idle','sweep','idle-offensive','attack','idle-counter','counter','idle-smash','smash','idle-defend','block','idle-evade','evade','idle-casting','cast','react','sequence','defeated']
let freezeUntil=0,signal=null,transition=null
function impactSource(){return $('contact').value}
function invalidateHit(){signal=null;freezeUntil=0;flush();dirty=true}
$('contact').onchange=invalidateHit
window.addEventListener('reaver-contact',e=>{
 if(!loaded||displayed<0||impactSource()!=='event'||!clips[1].arcSamples)return
 const point=e.detail?.point
 if(point&&(!Array.isArray(point)||point.length!==3||!point.every(Number.isFinite)))return
 signal={point,frames:align(displayed)}
 freezeUntil=performance.now()+Number($('pauseHit').value);dirty=true
})

const cache=new Map()
let signature='',hitsCached=0
function flush(){
 for(const row of cache.values())for(const canvas of row)canvas.width=0
 cache.clear()
}
function align(n){
 const a=clips[0],b=clips[1]
 if($('sync').value==='time')return [Math.min(n,a.length-1),Math.min(n,b.length-1)]
 const anchors=c=>[0,...c.hits,c.length-1],u=anchors(a),v=anchors(b)
 let j=1
 while(j<v.length-1&&v[j]<n)j++
 return [Math.min(a.length-1,Math.round(u[j-1]+(u[j]-u[j-1])*(n-v[j-1])/Math.max(1,v[j]-v[j-1]))),n]
}
const pad=n=>String(n).padStart(2,'0')
const clipFor=(a,id)=>a.meta.clips.find(c=>c.id===id)
let selected,clips=[],playing=true,playhead=0,loopCount=0,prev=0,dirty=true,view=null,displayed=-1,loaded=false
const el=$('stage'),title=$('title'),slider=$('scrub')
const project=(p,a)=>[p[0]*a[0]+p[1]*a[1],p[0]*a[3]+p[1]*a[4]+p[2]*a[5]]
const at=(v,i)=>[v[i],v[i+1],v[i+2]]
function choose(id,manual=false){
 if(loaded&&playing&&id!==selected&&displayed>=0){
  const last=align(displayed)
  const from=actors.map((model,i)=>transition?.snap?.[i]||model.readFrame(clips[i].offset+last[i]))
  transition={from,prior:view,u:0,snap:[]}
 }else transition=null
 invalidateHit()
 selected=ids.includes(id)?id:'attack';title.value=selected
 clips=[clipFor(actors[0],selected),clipFor(actors[1],selected)];const c=clips[1]

 if(manual)toggle('tour',false)

 slider.max=$('sync').value==='time'?Math.max(clips[0].length,c.length):c.length;playhead=loopCount=0;view=null;dirty=true;displayed=-1
 if(loaded)resize()
 $('pins').replaceChildren()
 for(const n of c.hits){const pin=document.createElement('i');pin.style.left=(n/(+slider.max-1)*100)+'%';$('pins').append(pin)}
 $('jump').textContent=id==='defeated'?'Knee down':id==='sweep'?'Pass':c.hits.length?'Contact':'Midpoint'
 $('jump').title='Pause both at the selected moment'
 location.hash!==('#'+selected)&&history.replaceState(null,'','#'+selected)
}

function fit(){
 const a=actors[0].basis(cam.yaw,cam.pitch)
 let l=1e3,r=-1e3,top=-1e3,bot=1e3
 function include(p,pad){
  const [x,y]=project(p,a)
  l=Math.min(l,x-pad);r=Math.max(r,x+pad);bot=Math.min(bot,y-pad);top=Math.max(top,y+pad)
 }
 // One orthographic window encloses both complete motions, including trailing fabric.
 for(const [i,act] of actors.entries()){
  const {joints:j,points:p}=act.store,c=clips[i]
  for(let f=c.offset;f<c.offset+c.length;f++){
   for(const k of [0,2,4,5,6,7,9,10,11,12,13,14,15,17,18,19,20]){
    include(at(j,63*f+k*3),k===4?.23:k===5||k===13?.19:k===12||k===20?.055:.12)
   }
   include(at(p,f*12+3),.094)
   const h=at(p,f*12),t=at(p,f*12+3)
   include(h.map((x,i)=>x+.25*(x-t[i])),.11)
   if(options.cape){
    const hip=at(j,f*63)
    for(const sign of [-1,1])include([hip[0]+sign*.77,hip[1]+1.08,Math.max(.15,hip[2]-.74)],.19)
   }
  }
 }
 const w=actors[0].world,ratio=w.width/w.height
 const cx=(l+r)*.5,cy=(bot+top)*.5
 return {a,ratio,cx,cy,base:Math.max(.95,(r-l)*.53/ratio,(top-bot)*.587)}
}
function overlay(i,f,n,center,half){
 const canvas=panes[i].querySelector('.hud'),g=canvas.getContext('2d'),w=canvas.width,h=canvas.height
 g.clearRect(0,0,w,h)
 if(!options.balance&&!options.turn&&!options.elbows)return
 const {joints}=actors[i].store,scale=h/(2*half)
 const screen=p=>{
  const [x,y]=project(p.map((v,k)=>v-center[k]),view.a)
  return [w*.5+x*scale,h*.5-y*scale]
 }
 const joint=k=>at(joints,63*f+k*3)
 function line(a,b,col,width=1.5){
   g.strokeStyle=col;g.lineWidth=width;g.beginPath();g.moveTo(...screen(a));g.lineTo(...screen(b));g.stroke()
 }
 function dot(p,c,size=5,solid=true){
  g.fillStyle=solid?c:'#111217';g.strokeStyle=c;g.lineWidth=2;g.beginPath();g.arc(...screen(p),size,0,Math.PI*2);g.fill();g.stroke()
 }
 if(options.elbows){
  for(const [k,c,side] of [[5,'#7cdff4','R'],[13,'#f6b15f','L']]){
   const [a,b,d]=[k,k+1,k+2].map(joint)
   line(a,b,c,3);line(b,d,c,3);dot(a,c,4);dot(b,c,6,false);dot(d,c,4)
   const u=b.map((x,i)=>x-a[i]),v=d.map((x,i)=>x-b[i])
   const degrees=Math.acos(clamp(u.reduce((z,x,i)=>z+x*v[i],0)/(Math.hypot(...u)*Math.hypot(...v)),-1,1))/D
   const r=w/canvas.clientWidth
   g.font='600 '+(15*r)+'px Segoe UI'
   g.fillStyle=c;g.fillText(side+'  '+Math.round(degrees)+'°',.04*w+(k===5?0:81*r),.04*h+61*r)
  }
 }
 if(options.turn){
  const r=w/canvas.clientWidth, x=.04*w, y=.04*h+(options.elbows?85:61)*r
  g.save()
  g.shadowColor='#090b15';g.shadowBlur=4*r;g.lineCap='round'
  g.font='600 '+(14*r)+'px Segoe UI'
  for(const [k,c,label,dy] of [[9,'#ffd07a','Hips',0],[5,'#7ce6ff','Shoulders',21]]){
   const a=joint(k),b=joint(k+8),v=b.map((x,i)=>x-a[i])
   const angle=Math.round(Math.atan2(v[1],v[0])*180/Math.PI)
   line(a,b,c,3*r);dot(a,c,3*r);dot(b,c,3*r)
   g.fillStyle=c;g.fillText(label+'  '+angle+'°',x,y+dy*r)
  }
  for(const k of [11,19]){
   const a=joint(k),b=joint(k+1),c='#fff0c8'
   line(a,b,c,2*r);dot(a,c,3*r,false);dot(b,c,2*r)
  }
  g.restore()
 }
 if(!options.balance)return
 const coeff=[[0,.19],[1,.16],[2,.20],[4,.09]]
 for(const [k,c] of [[5,'#7cdff4'],[13,'#f6b15f']]){
  for(const [d,v] of [[0,.013],[1,.0245],[2,.0115],[4,.0445],[5,.0655],[6,.021]])coeff.push([k+d,v])
  const toe=joint(k+7),ankle=joint(k+6)
  const ground=[toe[0],toe[1],0]
  line(toe,ground,c);dot(ground,c,5,toe[2]<.002)
  line(joint(k+4),joint(k+5),c);line(joint(k+5),ankle,c);line(ankle,toe,c)
  for(const q of [k+4,k+5,k+6])dot(joint(q),c,3)
 }
 const cm=[0,1,2].map(axis=>coeff.reduce((s,[q,v])=>s+v*joint(q)[axis],0))
 const base=[cm[0],cm[1],0]
 g.setLineDash([4,4]);line(cm,base,'#fff7eb');g.setLineDash([])
 dot(cm,'#fff7eb',6,false);dot(base,'#fff7eb',3)
}
function draw(){
 if(!loaded)return
 const time=Math.min(+slider.max-1,Math.floor(playhead))
 if(displayed===time&&!dirty&&(!transition||!playing))return
 const [ix,n]=align(time)
 const key=[selected,cam.yaw,cam.pitch,cam.zoom,cam.x,cam.y,options.fx,options.grid,options.detail,options.cape,$('sync').value,...actors.map(x=>[x.world.width,x.world.height])].join('|')
 if(key!==signature){flush();signature=key}
 window.orbiting=!!fingers.size
 const saved=playing&&!transition&&cache.get(time),pair=[]
 if(saved)hitsCached++
 const maySave=!transition&&impactSource()!=='event'&&!fingers.size&&playing&&actors[0].world.width*actors[0].world.height*(+slider.max)<=32200000
 if(!view)view=fit()
 const {a,base,ratio}=view
 let {cx,cy}=view,half=base/cam.zoom
 const w=transition?transition.u**2*(3-2*transition.u):1
 if(transition?.prior){
  const prior=transition.prior
  cx+=(prior.cx-cx)*(1-w);cy+=(prior.cy-cy)*(1-w)
  half+=(prior.base/cam.zoom-half)*(1-w)
 }
 if(options.detail){
  const p=actors[1].store.points,f=12*(clips[1].offset+n)
  const h=at(p,f),t=at(p,f+3)
  ;[cx,cy]=project(h.map((x,i)=>x+.34*(t[i]-x)),a)
  half=1.13*Math.max(1,1/ratio)/cam.zoom
 }
 const center=[0,1,2].map(j=>a[j]*(cx+cam.x)+a[3+j]*(cy+cam.y))
 for(const [i,model] of actors.entries()){
  const c=clips[i],k=i?n:ix
  let keep
  if(transition){
    keep=model.readFrame(c.offset)
    const tmp=model.bridge(transition.from[i],keep,w)
    transition.snap[i]=tmp
    model.writeFrame(c.offset,tmp)
  }
  const screen=model.front
  if(saved){
    const ctx=screen.getContext('2d')
    ctx.globalCompositeOperation='copy';ctx.drawImage(saved[i],0,0);screen.style.display='block'
  }else{
    screen.style.display='none'
    model.draw(c,k,a,center,[half*ratio,half],options)
    if(maySave){
      const still=document.createElement('canvas')
      still.width=screen.width;still.height=screen.height
      still.getContext('2d').drawImage(model.world,0,0)
      pair.push(still)
    }
  }
  overlay(i,c.offset+k,k,center,half)
  if(keep)model.writeFrame(c.offset,keep)
  panes[i].querySelector('output').value=pad(k+1)+' / '+pad(c.length)
  panes[i].querySelector('.meter span').textContent=transition?'Transition':time>=(c.length)&&$('sync').value==='time'?'End hold':c.phases.findLast(q=>k>=q[0])[1]

 }
 if(pair.length===2)cache.set(time,pair)
 slider.value=time+1;displayed=time;dirty=false
 $('angles').value=Math.round(cam.yaw)+'° / '+Math.round(cam.pitch)+'°  ·  '+cam.zoom.toFixed(2)+'×'
}
function tick(t){
 if(playing&&prev&&!document.hidden){
  const speed=Number($('speed').value),length=+slider.max
  // Bound uncached playback to avoid dropping poses on software WebGL.
  const advance=Math.min(cache.size===length?6:3,Math.max(0,t-prev)*.06*speed)
  if(transition){
   transition.u+=Math.min(70,t-prev)*speed/285
   if(transition.u>=1){transition=null;dirty=true}
  }else if(t>freezeUntil){
   const peak=clips[1].hits.find(k=>k>playhead&&k<=playhead+advance)
   if(peak!=null){
    playhead=peak
    if(impactSource()==='preview')freezeUntil=t+Number($('pauseHit').value)
   }else playhead+=advance
  }
  const hold=['collapse','defeated'].includes(selected)?45:selected.startsWith('brace-')?6:0
  if(playhead>=length+hold){
   playhead%=length+hold;loopCount++;signal=null
   if(options.tour&&loopCount>=Math.max(2,Math.ceil(180/(length+hold))))choose(ids[(ids.indexOf(selected)+1)%ids.length])
  }
 }
 prev=t;draw();requestAnimationFrame(tick)
}
function resize(){
 for(const model of actors){
  const {world}=model
  if(!model.front){
   model.front=document.createElement('canvas');model.front.style.display='none'
   world.after(model.front)
  }
  const sc=Math.min(devicePixelRatio,1280/world.clientWidth,1200/world.clientHeight,!playing?2:Math.sqrt(31100000/(Math.max(42,+slider.max)*world.clientWidth*world.clientHeight)))
  for(const c of [world,model.front,model.front.nextElementSibling]){
   c.width=Math.max(2,Math.round(world.clientWidth*sc));c.height=Math.max(2,Math.round(world.clientHeight*sc))
  }
 }
 view=null;dirty=true
}
function play(on){const changed=playing!==on;playing=on;if(changed){flush();resize()}dirty=true;$('play').textContent=on?'Ⅱ Pause':'▶ Play';prev=0}
function seek(n){transition=null;signal=null;freezeUntil=0;play(false);playhead=(n+(+slider.max))%(+slider.max);draw()}
function toggle(key,on=!options[key]){
 options[key]=on;$(key).setAttribute('aria-pressed',on);dirty=true
 if(key==='tour'){loopCount=0;if(on)play(true)}
 if(key==='cape'||key==='detail')view=null
 if(key==='detail'){cam.x=cam.y=0;cam.zoom=1}

 if(key==='balance')$('hint').textContent=on?'Estimated mass in white   ·   Right leg in cyan   ·   Left leg in gold':'Drag either view to orbit both   ·   Wheel to zoom   ·   Shift-drag to pan'
}
function orbit(dx,dy){
 cam.yaw=((cam.yaw-dx+540)%360+360)%360-180
 cam.pitch=clamp(cam.pitch+dy,-84,89)
 view=null;dirty=true
}
function preset(yaw=31,pitch=10){if(options.detail&&arguments.length===0)toggle('detail',false);Object.assign(cam,{yaw,pitch,x:0,y:0,zoom:1});view=null;dirty=true}
function zoom(factor,e){
 const z=clamp(cam.zoom*factor,.6,5)
 if(e&&view){
  const box=e.target.closest('article')?.getBoundingClientRect()
  if(box){
   const u=view.base*(1/cam.zoom-1/z)*2/box.height
   cam.x+=u*(e.clientX-box.left-box.width/2);cam.y-=u*(e.clientY-box.top-box.height/2)
  }
 }
 cam.zoom=z;dirty=true
}
const fingers=new Map()
const pinch=()=>{const [a,b]=[...fingers.values()];return Math.hypot(a.x-b.x,a.y-b.y)}
function interact(){
 for(const key of Object.keys(options))$(key).onclick=()=>toggle(key)
 title.onchange=()=>choose(title.value,true)
 $('play').onclick=()=>play(!playing)
 $('prev').onclick=()=>seek(displayed-1);$('next').onclick=()=>seek(displayed+1)
 $('jump').onclick=()=>seek(clips[1].hits.at(-1)??Math.floor(clips[1].length/2))
 $('sync').onchange=()=>{const n=Math.floor(playhead);choose(selected,true);playhead=Math.min(n,+slider.max-1);draw()}
 slider.oninput=()=>seek(+slider.value-1)
 $('plus').onclick=()=>zoom(1.18);$('minus').onclick=()=>zoom(1/1.18)
 $('reset').onclick=()=>preset()
 for(const b of document.querySelectorAll('[data-v]'))b.onclick=()=>preset(...b.dataset.v.split(',').map(Number))
 el.ondblclick=e=>{if(!e.target.closest('a'))preset()}
 el.oncontextmenu=e=>{if(!e.target.closest('a'))e.preventDefault()}
 el.onpointerdown=e=>{
  if(e.target.closest('a'))return
  el.setPointerCapture(e.pointerId);el.classList.add('drag')
  fingers.set(e.pointerId,{x:e.clientX,y:e.clientY})
 }
 el.onpointermove=e=>{
  const p=fingers.get(e.pointerId)
  if(!p)return
  const dx=e.clientX-p.x,dy=e.clientY-p.y,d=fingers.size===2?pinch():0
  p.x=e.clientX;p.y=e.clientY
  if(d>0)zoom(pinch()/d)
  else if((e.shiftKey||e.buttons&6)&&view){
   const u=2*view.base/(cam.zoom*el.clientHeight)
   cam.x-=dx*u;cam.y+=dy*u;dirty=true
  }else orbit(dx*.42,dy*.36)
 }
 el.onpointercancel=el.onpointerup=el.onlostpointercapture=e=>{fingers.delete(e.pointerId);if(!fingers.size){el.classList.remove('drag');dirty=true}}
 el.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-clamp(e.deltaY*(e.deltaMode?16:1),-130,130)*.0017),e)},{passive:false})
 document.onkeydown=e=>{
  if(e.target.tagName==='SELECT'||e.ctrlKey||e.metaKey||e.altKey)return
  const actions={Space:()=>play(!playing),ArrowLeft:()=>$('prev').click(),ArrowRight:()=>$('next').click(),KeyA:()=>orbit(-10,0),KeyD:()=>orbit(10,0),KeyW:()=>orbit(0,8),KeyS:()=>orbit(0,-8),Equal:()=>zoom(1.16),Minus:()=>zoom(1/1.16),KeyR:()=>preset()}
  if(actions[e.code]){e.preventDefault();actions[e.code]()}
 }
}
async function init(){
 actors.push(...await Promise.all(panes.map((p,i)=>actor(p.querySelector('canvas'),i))))

 for(const c of actors[1].meta.clips)if(!ids.includes(c.id)&&clipFor(actors[0],c.id))ids.push(c.id)
 for(const id of ids)title.add(new Option(id==='idle-sweep'?'Sweep · Stance':id==='sweep'?'Sweep · Action':clipFor(actors[1],id).title,id))
 const first=location.hash.substring(1)||'idle'
 choose(first,!!location.hash);interact()
 resize();new ResizeObserver(resize).observe(el)
 loaded=true;draw();$('loading').hidden=true;window.viewerReady=true;requestAnimationFrame(tick)
}
init().catch(e=>{$('loading').textContent=e.message;console.error(e)})
