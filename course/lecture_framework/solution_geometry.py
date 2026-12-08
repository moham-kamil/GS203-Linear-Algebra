"""Continuous rectangular-plane motions for solution-set illustrations.

Opt-in extension; the approved earlier coordinate diagrams remain unchanged.
"""
import numpy as np
from manim import *
from .coordinate_diagrams import CoordinatePlanes,rectangle_vertices
from .visual_system import ACCENT,WARM,VARIABLE


def normal_rotation(start,end,alpha):
    a=np.asarray(start,dtype=float);a=a/np.linalg.norm(a)
    b=np.asarray(end,dtype=float);b=b/np.linalg.norm(b)
    cross=np.cross(a,b);length=np.linalg.norm(cross)
    if length<1e-10:
        if a@b>0:return np.eye(3)
        trial=np.array([0.,0.,1.]) if abs(a[2])<.9 else np.array([0.,1.,0.])
        axis=np.cross(a,trial);axis/=np.linalg.norm(axis);angle=PI*alpha
    else:axis=cross/length;angle=np.arctan2(length,a@b)*alpha
    x,y,z=axis;k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+np.sin(angle)*k+(1-np.cos(angle))*(k@k)


class SolutionPlaneFamily(CoordinatePlanes):
    def __init__(self,*args,**kwargs):
        self.bases=None;self.coincident=False
        super().__init__(*args,**kwargs)
        self.bases=[]
        for normal in self.normals:
            _,u,v,_=rectangle_vertices(normal,0,self.bound)
            self.bases.append((u*np.linalg.norm(u*self.window_scale),v*np.linalg.norm(v*self.window_scale)))
        self.redraw()

    def model(self,i,offset=None):
        if self.bases is None:return super().model(i,offset)
        normal=self.normals[i];b=self.offsets[i] if offset is None else offset
        center=normal*b/(normal@normal);u,v=self.bases[i]
        return center,u,v,[center+self.bound*(a*u+b*v) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]

    def shape_for_plane(self,i):
        group=super().shape_for_plane(i)
        if self.coincident:
            color=[ACCENT,WARM,VARIABLE][i%3]
            group[0].set_fill(opacity=.055)
            if i:
                outline=group[0].copy().set_fill(opacity=0)
                group[0].set_stroke(opacity=0)
                group.add(DashedVMobject(outline,num_dashes=32,dashed_ratio=.32,
                    dash_offset=.48*i,color=color,stroke_width=2.4))
        return group

    def configuration_sample(self,start_normals,start_offsets,start_bases,normals,offsets,alpha,*,pivot=None,normal_path=None):
        result=[];bases=[]
        for i,(n0,n1,b0,b1,(u,v)) in enumerate(zip(start_normals,normals,start_offsets,offsets,start_bases)):
            rotation=normal_rotation(n0,n1,alpha) if normal_path is None else normal_rotation(n0,normal_path(i,alpha),1.)
            normal=rotation@np.asarray(n0,dtype=float);normal/=np.linalg.norm(normal)
            result.append(normal);bases.append((rotation@u,rotation@v))
        b=list((1-alpha)*np.asarray(start_offsets)+alpha*np.asarray(offsets))
        if pivot is not None:b=[float(n@np.asarray(pivot)) for n in result]
        return result,b,bases

    def move_configuration(self,scene,normals,offsets,*,coincident=False,time=2.2,pivot=None,normal_path=None):
        start=[n.copy() for n in self.normals];bs=list(self.offsets);uv=[(u.copy(),v.copy()) for u,v in self.bases]
        def update(m,a):
            self.normals,self.offsets,self.bases=self.configuration_sample(start,bs,uv,normals,offsets,a,pivot=pivot,normal_path=normal_path)
            self.redraw()
        scene.play(UpdateFromAlphaFunc(self,update),run_time=time,rate_func=smooth)
        self.coincident=coincident;self.redraw()

    def fit_configurations(self,box,targets):
        original=([n.copy() for n in self.normals],list(self.offsets),[(u.copy(),v.copy()) for u,v in self.bases])
        self.anchor=np.zeros(3);self.unit_scale=1.;points=[]
        start=original
        for target in [([n.copy() for n in self.normals],list(self.offsets)),*targets]:
            normals,offsets=target[:2];options=target[2] if len(target)>2 else {}
            for alpha in np.linspace(0,1,41):
                self.normals,self.offsets,self.bases=self.configuration_sample(*start,normals,offsets,float(alpha),**options)
                for i in range(len(self.normals)):points.extend(self.model(i)[3])
            start=([n.copy() for n in self.normals],list(self.offsets),[(u.copy(),v.copy()) for u,v in self.bases])
        self.normals,self.offsets,self.bases=original
        for i in range(3):
            for val in [-.85 if i==2 else -self.bound-.15,self.bound*(1.35 if i<2 else 1)+.30]:
                p=np.zeros(3);p[i]=val;points.append(p)
        screen=np.array([self.project(p) for p in points]);lo=screen.min(axis=0);hi=screen.max(axis=0)
        xl,xr,yb,yt=box;self.unit_scale=min((xr-xl-.55)/(hi[0]-lo[0]),(yt-yb-.55)/(hi[1]-lo[1]))
        self.anchor=np.array([(xl+xr)/2,(yb+yt)/2,0.])-self.unit_scale*(lo+hi)/2
        self.redraw();return self


def parallel_to_pairwise_normal(index,alpha):
    """A rank-two fan: all intermediate configurations stay inconsistent.

    Rotate the common vertical normal toward X while opening three normals
    within the same two-dimensional span. No spurious unique intersection.
    """
    base=np.array([np.sin(PI*alpha/2),0.,np.cos(PI*alpha/2)])
    angle=[0,PI/2,PI/4][index]*alpha
    return np.cos(angle)*base+np.sin(angle)*np.array([0.,1.,0.])
