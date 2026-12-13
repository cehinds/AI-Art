async function actor(world,index) {
 const meta=JSON.parse(document.getElementById('meta'+index).textContent)
 const store={}
 let clip,grid=false,cape=true,effects=false
 /* embed renderer */
 await loadData()
 const gpu=setup(),render=gpu||software()
 return {meta,store,world,basis,readFrame,writeFrame,bridge,gpu:!!gpu,draw(c,frame,axes,center,ext,state){
  clip=c;grid=state.grid;cape=state.cape;effects=state.fx
  render(c.offset+frame,axes,center,ext)
  if(!gpu&&effects)canvasImpact(c.offset+frame,axes,center,ext)
 }}
}
