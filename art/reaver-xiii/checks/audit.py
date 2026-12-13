"""Audit the actual evaluated armature, including half-frames internal to clips."""
import bpy,json,math,sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from clearance import *
s=bpy.context.scene
arm=next(o for o in s.objects if o.type=='ARMATURE')
b=arm.pose.bones
for obj in s.objects:
    for m in obj.modifiers:m.show_viewport=False
def mount(k):return bpy.data.objects[k+' | Mount'].matrix_world
bounds={'elbow':(0,142),'knee':(0,136),'shoulder':(0,160),'hip':(-19,125),'hip_side':(-47,47),'ankle':(-50,21),'ankle_side':(-18,18),'wrist':(0,43),'swivel':(-12,12),'forearm_twist':(-72,72)}
bounds.update(neck_pitch=(-45,45),neck_tilt=(-35,35),neck_turn=(-78,78),trunk_pitch=(-30,80),trunk_tilt=(-27,27),trunk_turn=(-33,33))
worst={};per={};hits={};ranges={};bad={};mins={};labels={}
n=0;checks=0
def record(d,k,v,where):
    d[k]=max(d.get(k,(-1,'')),(v,where))
def check(k,value,name):
    lim=bounds[k]
    if value<lim[0]-.001 or value>lim[1]+.001:record(bad,k,max(lim[0]-value,value-lim[1]),name)
    record(ranges,k,value,name)
    mins[k]=min(mins.get(k,(1e6,'')),(value,name))
clips = json.loads(s['library'])
assert s['edition'] == 'Reaver XIII' and s.render.fps == 60
assert len(clips) == len({c['id'] for c in clips}) == 34
assert not bpy.data.libraries and not list(bpy.utils.blend_paths())
for c in clips:
    assert c['fps'] == 60
    if c.get('clock'):
        s.frame_set(c['start'] + c['hits'][-1])
        before = [bone.head.copy() for bone in b]
        s.frame_set(s.frame_current + 1)
        assert max((bone.head - pt).length for bone, pt in zip(b, before)) < .001
    origin={};contacts={};previous={}
    for j in range(2*len(c['names'])+1):
        n+=1
        s.frame_set(c['start']+j//2,subframe=(j%2)*.5)
        p={x.name:x.matrix.copy() for x in b}
        key=c['id']+' f'+str(1+j*.5)
        for a,bone,prefix in [('Pelvis','Cuirass','trunk'),('Cuirass','Helm','neck')]:
            joint=p[a].to_3x3().transposed()@p[bone].to_3x3()
            for channel,val in zip(('pitch','tilt','turn'),joint.to_euler('XYZ')):
                check(prefix+'_'+channel,degrees(val),key)
        for tag,v in distances(p):
            checks+=1
            if v<-.0001:
                hits[tag]=hits.get(tag,0)+1
                record(per,tag,-v,key)
        prop=mount('Greatsword')
        if 'sweep' in c['id']:
            record(worst,'plane',abs(prop.col[2].z),key)
        for su,t in [('.R',.080),('.L',-.122)]:
            name=key+su
            vals=angles(p,su)
            for k,v in vals.items():check(k,v,name)
            for label,prefix,idx in [('swivel','Swivel',2),('forearm_twist','Radius',1)]:
                check(label,degrees(b[prefix+su].matrix_basis.to_euler()[idx]),name)
            for tag,i,jj in [('wrist connection','Vambrace','Wrist'),('elbow connection','Arm','Vambrace')]:
                record(worst,tag,(b[i+su].tail-b[jj+su].head).length,name)
            for tag,i,jj,length in [('thigh','Thigh','Greave',.455),('shin','Greave','Ankle',.462)]:
                record(worst,tag,abs((b[i+su].head-b[jj+su].head).length-length),name)
            record(worst,'glove center',(mount('Wrist'+su).translation-prop@V((0,0,t))).length,name)
            record(worst,'glove axis',(mount('Wrist'+su).col[2].xyz-prop.col[2].xyz).length,name)
            toe=mount('Toe'+su)@V((0,-.094/.905,0))
            track=c['contacts'][su]
            target=V(track[j//2])
            if j%2:target=target.lerp(V(track[j//2+1]),.5)
            if not j%2:record(worst,'toe trajectory at keys',(toe-target).length,name)
            # The tip revolves around the ball. Check sliding at the planted pivot.
            toe=p['Toe'+su].translation
            record(worst,'floor',max(0,-toe.z),name)
            if j and max(toe.z,origin[su].z)<.0001:
                record(worst,'planted slide',(toe-origin[su]).length,name)
            origin[su]=toe
            hand=p['Wrist'+su].inverted()
            for part in ['Thumb','Index','Middle','Ring','Little']:
                for number in range(1,4):
                    bone=part+'.0'+str(number)+su
                    mat=hand@p[bone]
                    if not j:contacts[bone]=mat
                    record(worst,'digit drift',max((mat.col[q]-contacts[bone].col[q]).length for q in range(4)),name)
            for part in ('Thigh','Greave','Ankle','Arm','Vambrace','Wrist','Swivel','Radius'):
                bone=part+su;q=p[bone].to_quaternion()
                if j:record(labels,part,degrees(2*math.acos(min(1,abs(q.dot(previous[bone]))))),name)
                previous[bone]=q
print('evaluated',n,'frames and half-frames',checks,'proxy tests',hits,bad)
print('errors',worst)
print('rotation steps',labels)
assert not hits and not bad
assert worst['plane'][0]<.001 and worst['wrist connection'][0]<.001
assert worst['glove center'][0]<.001 and worst['floor'][0]<.001
