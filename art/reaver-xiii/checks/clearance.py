"""Body-space measurements in metres. Capsule ends follow articulated pivots."""
from math import degrees,atan2
from mathutils import Vector as V
sides=('.R','.L')
def closest(a,b,c,d):
    # Distance of finite segments, including endpoints, coincident and parallel axes.
    u,v,r=b-a,d-c,a-c
    A=u.dot(u); B=u.dot(v); C=v.dot(v); D=u.dot(r); E=v.dot(r)
    clamp=lambda t:max(0.,min(1.,t))
    if A<1e-10:s=0;t=clamp(E/C) if C>1e-10 else 0
    elif C<1e-10:t=0;s=clamp(-D/A)
    else:
        det=A*C-B*B
        s=clamp((B*E-C*D)/det) if det>1e-10 else 0
        t=(B*s+E)/C
        if t<0:t=0;s=clamp(-D/A)
        elif t>1:t=1;s=clamp((B-D)/A)
    return (r+u*s-v*t).length
def gap(x,y):return closest(*x[:2],*y[:2])-x[2]-y[2]
def body(p):
    m=p['Cuirass'];h=p['Helm'];b=p['Pelvis']
    o={'head':(h@V((0,-.022,.042)),h@V((0,-.025,.20)),.142),
       'chest':(m@V((-.067,0,.355)),m@V((.067,0,.355)),.162),
       'waist':(m@V((0,0,.065)),m@V((0,0,.245)),.147),
       'hips':(b@V((-.067,0,-.044)),b@V((.067,0,-.044)),.135)}
    for side in sides:
        hip,knee=[p[k+side].translation for k in ('Thigh','Greave')]
        foot=p['Sabatons'+side]
        ankle=foot@V((0,0,.132))
        o['thigh'+side]=hip.lerp(knee,.18),knee,.096
        o['shin'+side]=knee,ankle,.078
        o['knee plate'+side]=knee,knee+p['Greave'+side].to_3x3()@V((0,-.052,0)),.080
        o['boot'+side]=foot@V((0,.03,.084)),foot@V((0,-.17,.084)),.081
    return o
def upper(s,h,e,w,g):
    return {'upper'+s:(h.lerp(e,.42),e,.081),'fore'+s:(e,w,.077),'hand'+s:(w,g,.056)}
def arm(p,s):
    return upper(s,*[p[k+s].translation for k in ('Arm','Vambrace','Wrist','Guide')])
def distances(p):
    b=body(p);left=arm(p,'.L');right=arm(p,'.R')
    for x,y in [(right,b),(left,b),(right,left),({k:v for k,v in b.items() if k.endswith('.R')},{k:v for k,v in b.items() if k.endswith('.L')})]:
        for i,u in x.items():
            for j,v in y.items():
                yield i+'/'+j,gap(u,v)
    for group in [right,left]:
        u,f,g=group.values()
        yield 'hand/upper'+next(iter(group))[-2:],gap(u,g)
    for s in sides:
        for j in ('head','chest','waist'):
            u,v,r=b['thigh'+s];yield 'thigh'+s+'/'+j,gap((u.lerp(v,.25),v,r),b[j])
def angles(p,s):
    c=p['Cuirass'];hip=p['Thigh'+s].translation;knee=p['Greave'+s].translation
    foot=p['Sabatons'+s];ankle=foot@V((0,0,.132))
    a,e,w,g=[p[k+s].translation for k in ('Arm','Vambrace','Wrist','Guide')]
    loc=foot.to_3x3().transposed()@(knee-ankle)
    thigh=p['Pelvis'].to_3x3().transposed()@(knee-hip)
    arm=c.to_3x3().transposed()@(e-a)
    return dict(elbow=degrees((e-a).angle(w-e)),wrist=degrees((w-e).angle(g-w)),knee=degrees((knee-hip).angle(ankle-knee)),shoulder=degrees(arm.angle(V((0,0,-1)))),ankle=degrees(atan2(-loc.y,loc.z)),ankle_side=degrees(atan2(loc.x,loc.z)),hip=degrees(atan2(-thigh.y,-thigh.z)),hip_side=degrees(atan2(thigh.x,(thigh.y**2+thigh.z**2)**.5)))
