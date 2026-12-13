"""Blender 5.x offline viewer export. Run with the original blend open in background."""
import bpy, numpy as np, json, gzip
from pathlib import Path
from mathutils import Vector as V
D = Path(bpy.data.filepath).parent / 'cache'
D.mkdir(exist_ok=True)
s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
s.frame_set(1)
objs=[o for o in s.objects if o.type in ('MESH','CURVE') and not o.hide_render]
def kind(o):
    if o.name.startswith(('Anatomy','Silk |')):return 1
    if o.type=='MESH' and o.data.shape_keys:return 0
    return 2
objs.sort(key=kind)
cloth=objs[0]
for o in objs:
    if o.type=='CURVE':o.data.bevel_resolution=0
    elif kind(o)==0:
        for mod in o.modifiers:mod.show_viewport=False
    elif kind(o)==1:
        for mod in o.modifiers:mod.show_viewport=False
        if o.name.startswith('Silk |'):continue
        m=o.modifiers.new('Orbit underlay','DECIMATE');m.ratio=.17
    elif len(o.data.vertices)>120 or len(o.modifiers)>0:
        m=o.modifiers.new('Orbit level','DECIMATE');m.ratio=.79 if o.name.startswith("XIII |") else .58 if 'glove' not in o.name else .68
mats=[m.name for m in bpy.data.materials]
groups=[];anchors=[]
def joint(label):
    if label not in groups:
        groups.append(label)
        anchors.append(getmat(label).inverted())
    return groups.index(label)
def getmat(key):
    if key.startswith('bone:'):return rig.pose.bones[key[5:]].matrix.copy()
    return bpy.data.objects[key].matrix_world.copy()
def grab(seq,attr,n,dt='f'):
    a=np.empty((len(seq),n),dtype=dt)
    seq.foreach_get(attr,a.ravel())
    return a
def unit(a):return a/np.maximum(1e-9,np.linalg.norm(a,axis=1,keepdims=True))
def cooked(o):
    global count,cloth_count
    ev=o.evaluated_get(graph)
    me=ev.to_mesh()
    if me is None or len(me.vertices)==0:return
    me.calc_loop_triangles()
    tris=grab(me.loop_triangles,'vertices',3,'i')
    if len(tris)==0:return
    pos=grab(me.vertices,'co',3)
    norm=grab(me.vertices,'normal',3)
    m=np.array(o.matrix_world,dtype='f')
    mid=grab(me.loop_triangles,'material_index',1,'i').ravel()
    if not len(me.materials):print('MAT',o.name);return
    mid=np.array([mats.index(mt.name) if mt else 0 for mt in me.materials])[mid]
    ks=kind(o)
    if ks==0:
        # The baked deformation modes are shared by all cloth ornaments.
        keys=o.data.shape_keys.key_blocks
        pos=grab(keys[0].data,'co',3)
        def normals(p):
            a,b,c=p[tris[:,0]],p[tris[:,1]],p[tris[:,2]]
            area=np.cross(b-a,c-a)
            no=np.zeros_like(p)
            for j in range(3):np.add.at(no,tris[:,j],area)
            return unit(no@np.linalg.inv(m[:3,:3]))
        norm=normals(pos)
    else:norm=unit(norm@np.linalg.inv(m[:3,:3]))
    # Preserve material boundaries and the split normals of the hard-surface pieces.
    idx=tris.ravel();mm=np.repeat(mid,3)
    if ks==2:
        corners=grab(me.loop_triangles,'loops',3,'i').ravel()
        cn=grab(me.corner_normals,'vector',3)[corners]
        code=np.round(cn*127).astype('int64')+128
        tags=((idx.astype('int64')*32+mm)*16777216+code[:,0]*65536+code[:,1]*256+code[:,2])
        _,orig,rev=np.unique(tags,return_index=True,return_inverse=True)
        orig=orig.ravel();rev=rev.ravel()
        n=unit(cn[orig]@np.linalg.inv(m[:3,:3]))
    else:
        _,orig,rev=np.unique(idx*32+mm,return_index=True,return_inverse=True)
        orig=orig.ravel();rev=rev.ravel()
        n=norm[idx[orig]]
    ids=idx[orig];mm=mm[orig]
    if ks==0:
        dp=[]
        for k in list(keys)[1:]:
            dest=grab(k.data,'co',3)
            dp.append(np.column_stack(((dest-pos)[ids]@m[:3,:3].T,(normals(dest)-norm)[ids])))
        modes.append(np.stack(dp))
        cloth_count+=len(ids)
    weights=np.zeros((len(pos),4),dtype='f');joints=np.zeros(weights.shape,dtype='u1')
    if ks==1:
        jmap=[joint('bone:'+vg.name) for vg in o.vertex_groups]
        for v in me.vertices:
            for i,slot in enumerate(sorted(v.groups,key=lambda x:-x.weight)[:4]):
                joints[v.index,i]=jmap[slot.group];weights[v.index,i]=slot.weight
        weights/=np.maximum(.0001,weights.sum(axis=1,keepdims=True))
    else:
        target=o.parent.name if o.parent else None
        if o.name.startswith('Leather glove'):target='Wrist'+o.name[-2:]+' | Mount'
        assert target and 'Mount' in target,(o.name,target)
        if target.startswith(('Little.','Ring.','Middle.','Index.','Thumb.','Wrist.')):
            target='Wrist.R | Mount' if '.R |' in target else 'Wrist.L | Mount'
        joints[:,0]=joint(target);weights[:,0]=1
    pts=pos[ids]@m[:3,:3].T+m[:3,3]
    arrs[0].append(pts);arrs[1].append(n);arrs[2].append(mm)
    arrs[3].append(joints[ids]);arrs[4].append(weights[ids]);arrs[5].append(count+rev)
    count+=len(ids)
    ev.to_mesh_clear()
graph=bpy.context.evaluated_depsgraph_get()
count=cloth_count=0
arrs=[[] for _ in range(6)]
modes=[]
for obj in objs:cooked(obj)
print('verts',count,'cloth',cloth_count,'joints',len(groups),flush=True)
pos,nrm,mat,jid,wt,tri=[np.concatenate(a) for a in arrs]
assert len(groups)<=90
clipdata=json.loads(s['library'])
tracks=[];amplitudes=[];markers=[];skeleton=[]
def joints():
    b=rig.pose.bones
    pts=[b['Pelvis'].head,b['Cuirass'].matrix@V((0,0,.24)),b['Cuirass'].matrix@V((0,0,.447)),b['Helm'].head,b['Helm'].matrix@V((0,0,.18))]
    for side in ['.R','.L']:
        pts.extend(b[k+side].head for k in ['Arm','Vambrace','Wrist','Guide','Thigh','Greave','Ankle'])
        pts.append(b['Toe'+side].matrix@V((0,-.094,0)))
    return [tuple(x) for x in pts]
for o in objs:
    for mod in o.modifiers:mod.show_viewport=False

for c in clipdata:
    print(c['id'],flush=True)
    c.pop('contacts',None)
    if 'com' in c:c['com']=[[round(q,5) for q in v] for v in c['com']]
    c['offset']=len(tracks)
    c['length']=len(c.pop('names'))
    for i in range(c['length']):
        s.frame_set(c['start']+i)
        skeleton.append(joints())
        tracks.append([np.array(getmat(k)@a).T for k,a in zip(groups,anchors)])
        amplitudes.append([key.value for key in list(cloth.data.shape_keys.key_blocks)[1:]])
        m=getmat('Greatsword | Mount')
        markers.append([*(m@V((0,0,-.02))),*(m@V((0,0,1.592))),*(m@V((0,0,.31))),*(getmat('Helm | Mount')@V((0,0,.13)))])
print('frames',len(tracks),'triangles',len(tri)//3,flush=True)
arrays=[];payload=bytearray()
def add(name,a,kind):
    while len(payload)%4:payload.append(0)
    a=np.asarray(a,dtype=kind)
    arrays.append([name,len(payload),a.size,kind])
    payload.extend(a.tobytes())
add('pos',np.rint(pos*9600),'i2')
add('nrm',np.rint(np.clip(nrm,-1,1)*127),'i1')
add('mat',mat,'u1');add('bones',jid,'u1')
add('wt',np.rint(wt*255),'u1')
add('tri',tri,'u4')
# Cluster only vertices belonging to the same material and primary attachment.
# Keep the solved fabric and fingers, coarsen smooth surfaces at distance.
cell=np.floor(pos/.008+.5).astype(np.int64)
tags=((((cell[:,0]*1024+cell[:,1])*1024+cell[:,2])*32+mat)*128+jid[:,0])
_,first,assignment=np.unique(tags,return_index=True,return_inverse=True)
indices=first[assignment.ravel()]
indices[:cloth_count]=np.arange(cloth_count)
low=indices[tri.ravel()].reshape(-1,3)
a,b,c=low.T
low=low[(a!=b)&(a!=c)&(b!=c)]
add('coarse',low.ravel(),'u4')
print('LOD',len(low),flush=True)
add('poses',tracks,'f4')
add('points',markers,'f4')
add('joints',skeleton,'f4')
add('coeff',amplitudes,'f4')
modes=np.concatenate(modes,axis=1)
# Separately scale each vector channel for each mode to retain the fine detail.
scale=np.maximum(np.max(abs(modes),axis=1),1.e-7)/32765
add('scale',scale,'f4')
add('delta',np.rint(modes/scale[:,None,:]),'i2')
meta=dict(edition=13,arrays=arrays,vertices=count,cloth=cloth_count,groups=groups,clips=clipdata,mats=mats)
(D/'fast.json').write_text(json.dumps(meta,allow_nan=False,separators=(',',':')),encoding='utf-8')
(D/'fast.gz').write_bytes(gzip.compress(payload,compresslevel=4,mtime=0))
print('Wrote',len(payload),'compressed',(D/'fast.gz').stat().st_size)
