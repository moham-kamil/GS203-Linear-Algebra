"""Coordinate-plane rectangles for the requested schematic 3-D illustrations.

A finite rectangular window represents each infinite plane. Orthographic
projection and a small orbit preserve the established lecture visual style.
"""
import numpy as np
from manim import *
from .visual_system import math,ACCENT,WARM,VARIABLE,COEFFICIENT,MUTED,BG


def rectangle_vertices(normal,offset,bound=2.):
    n=np.array(normal,dtype=float);unit=n/np.linalg.norm(n)
    trial=np.array([0.,0.,1.]) if abs(unit[2])<.95 else np.array([0.,1.,0.])
    u=np.cross(unit,trial);u/=np.linalg.norm(u);v=np.cross(unit,u)
    center=n*offset/(n@n)
    return center,u,v,[center+bound*(a*u+b*v) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]


class CoordinatePlanes(VGroup):
    def __init__(self,normals=None,offsets=None,*,center=(0,-1.0,0),scale=.9,bound=2.,
                 axes=True,short_negative_z=True,origin=False,point=False,azimuth=-35,elevation=24):
        self.normals=[np.array(n,dtype=float) for n in (normals or [[0,0,1],[0,1,0],[1,0,0]])]
        self.offsets=list(offsets or [0]*len(self.normals));self.anchor=np.array(center,dtype=float)
        self.unit_scale=scale;self.bound=bound;self.axes_visible=axes;self.short_z=short_negative_z
        self.origin_visible=origin;self.point_visible=point;self.azimuth=azimuth;self.elevation=elevation
        self.window_scale=np.array([1.35,1.35,.75]);self.visible_planes=0;self.content=VGroup();self.labels=VGroup(*[math(s,23,MUTED) for s in ['x','y','z']]) if axes else VGroup()
        self.origin_label=math('O',21,WHITE) if origin else VGroup()
        self.intersection_enabled=False
        self.intersection_label=math('(x,y,z)',27,WHITE)
        self.intersection_label_offset=np.array([1.45,-.85,0.])
        self.intersection_annotation=VGroup()
        super().__init__(self.content)
        if axes:self.add(self.labels)
        if origin:self.add(self.origin_label)
        self.add(self.intersection_annotation)
        self.redraw()

    def project(self,p):
        a=self.azimuth*DEGREES;e=self.elevation*DEGREES;p=np.asarray(p)
        right=np.array([np.cos(a),np.sin(a),0.]);up=np.array([-np.sin(a)*np.sin(e),np.cos(a)*np.sin(e),np.cos(e)])
        return self.anchor+self.unit_scale*np.array([p@right,p@up,0.])

    def model(self,i,offset=None):
        center,u,v,points=rectangle_vertices(self.normals[i],self.offsets[i] if offset is None else offset,self.bound)
        # Scale within the plane's orthogonal basis. Component-wise world scaling
        # would tilt a general plane and turn its rectangle into a parallelogram.
        u=u*np.linalg.norm(u*self.window_scale);v=v*np.linalg.norm(v*self.window_scale)
        points=[center+self.bound*(a*u+b*v) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        return center,u,v,points

    def shape_for_plane(self,i):
        center,u,v,points=self.model(i)
        color=[ACCENT,WARM,VARIABLE][i%3]
        face=Polygon(*[self.project(p) for p in points],fill_color=color,fill_opacity=.16,
                     stroke_color=color,stroke_width=1.8,stroke_opacity=.95)
        grid=VGroup()
        for k in np.linspace(-self.bound,self.bound,7)[1:-1]:
            for a,b in [(center+k*u-self.bound*v,center+k*u+self.bound*v),(center+k*v-self.bound*u,center+k*v+self.bound*u)]:
                grid.add(Line(self.project(a),self.project(b),color=color,stroke_width=.55,stroke_opacity=.22))
        return VGroup(face,grid)

    def redraw(self):
        body=VGroup()
        if self.axes_visible:
            axes=VGroup()
            for i in range(3):
                start=np.zeros(3);end=np.zeros(3);start[i]=-.85 if i==2 and self.short_z else -self.bound-.15;end[i]=self.bound*(1.35 if i<2 else 1)+.30
                axes.add(Arrow(self.project(start),self.project(end),buff=0,color=MUTED,stroke_width=1.15,max_tip_length_to_length_ratio=.035))
                self.labels[i].move_to(self.project(end)+np.array([.12,.10,0]))
            body.add(axes)
        for i in range(self.visible_planes):body.add(self.shape_for_plane(i))
        if (self.origin_visible or self.point_visible) and not self.intersection_enabled and self.visible_planes==len(self.normals):
            p=self.project([0,0,0])
            # Plain white points: no dark halo or text outline.
            body.add(Dot(p,radius=.075,color=WHITE))
            if self.origin_visible:self.origin_label.move_to(p+np.array([-.18,-.22,0]))
        if self.origin_visible:
            self.origin_label.set_opacity(1 if self.visible_planes==len(self.normals) else 0)
        self.content.become(body)
        self.update_intersection()
        return self

    def intersection(self):
        """The common point is computed in model coordinates, never screen guessed."""
        n=np.asarray(self.normals,dtype=float)
        if n.shape!=(3,3) or np.linalg.matrix_rank(n)!=3:
            raise ValueError('A unique point requires three independent plane normals.')
        return np.linalg.solve(n,np.asarray(self.offsets,dtype=float))

    def update_intersection(self):
        if not self.intersection_enabled:return
        if self.visible_planes<len(self.normals):
            self.intersection_annotation.set_opacity(0);return
        p=self.project(self.intersection())
        if not self.intersection_annotation.submobjects:
            self.intersection_annotation.add(Dot(p,radius=.08,color=WHITE),
                Line(p,p+RIGHT,color=WHITE,stroke_width=1.0),self.intersection_label.copy())
        dot,leader,label=self.intersection_annotation
        dot.move_to(p);label.move_to(p+self.intersection_label_offset)
        leader.put_start_and_end_on(p+np.array([.10,-.06,0]),label.get_left()+LEFT*.08)
        self.intersection_annotation.set_z_index(12)

    def reveal_intersection(self,scene,offset=(1.45,-.85,0)):
        if self.visible_planes!=len(self.normals):
            raise ValueError('Reveal all planes before the common point.')
        self.intersection_label_offset=np.array(offset,dtype=float)
        self.intersection_enabled=True;self.redraw()
        scene.play(FadeIn(self.intersection_annotation),run_time=.45)

    def inspect_new_plane(self,scene,index):
        """Look around only when the newly added plane needs a clearer face view."""
        if self.visible_planes<2:return False
        reference=self.azimuth
        def facing(angle,i):
            a=angle*DEGREES;e=self.elevation*DEGREES
            forward=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
            n=self.normals[i]/np.linalg.norm(self.normals[i])
            return abs(n@forward)
        if facing(reference,index)>=.60:return False
        candidates=[reference+d for d in [-25,25,-50,50,-90,90]]
        target=next((a for a in candidates if facing(a,index)>=.78 and
                    min(facing(a,i) for i in range(self.visible_planes))>=.30),None)
        if target is None:return False
        def travel(start,end):
            def update(m,a):self.azimuth=(1-a)*start+a*end;self.redraw()
            scene.play(UpdateFromAlphaFunc(self,update),run_time=.85,rate_func=smooth)
        travel(reference,target);scene.wait(.30);travel(target,reference)
        self.azimuth=reference;self.redraw();return True

    def camera_excursion(self,scene,angle=7,time=1.0):
        """A brief explanatory orbit always returns to the reference orientation."""
        reference=self.azimuth
        def update(m,a):
            self.azimuth=reference+angle*np.sin(PI*a)**2;self.redraw()
        scene.play(UpdateFromAlphaFunc(self,update),run_time=time,rate_func=linear)
        self.azimuth=reference;self.redraw()

    def move_offsets(self,scene,offsets,time=1.8):
        start=np.asarray(self.offsets,dtype=float);end=np.asarray(offsets,dtype=float)
        def update(m,a):
            self.offsets=list((1-a)*start+a*end);self.redraw()
        scene.play(UpdateFromAlphaFunc(self,update),run_time=time,rate_func=smooth)
        self.offsets=list(end);self.redraw()

    def fit_frame(self,box,orbit=12):
        old_angle=self.azimuth;self.anchor=np.zeros(3);self.unit_scale=1.
        points=[]
        for i in range(len(self.normals)):points.extend(self.model(i)[3])
        if self.axes_visible:
            for i in range(3):
                for val in [-.85 if i==2 and self.short_z else -self.bound-.15,self.bound*(1.35 if i<2 else 1)+.30]:
                    p=np.zeros(3);p[i]=val;points.append(p)
        # Include the translated third plane used by the nonhomogeneous scene.
        if len(self.normals)==3:
            for i,offset in enumerate([.45,.65,.8]):points.extend(self.model(i,offset=offset)[3])
        screen=[]
        for angle in np.linspace(old_angle,old_angle+orbit,17):
            self.azimuth=angle;screen.extend([self.project(p) for p in points])
        screen=np.array(screen);lo=screen.min(axis=0);hi=screen.max(axis=0)
        xl,xr,yb,yt=box;self.unit_scale=min((xr-xl-.45)/(hi[0]-lo[0]),(yt-yb-.45)/(hi[1]-lo[1]))
        self.anchor=np.array([(xl+xr)/2,(yb+yt)/2,0.])-self.unit_scale*(lo+hi)/2
        self.azimuth=old_angle;self.redraw();return self

    def reveal_plane(self,scene,i):
        face=self.shape_for_plane(i);scene.play(FadeIn(face),run_time=.75)
        scene.remove(face);self.visible_planes=i+1;self.redraw()

    def orbit(self,scene,angle=10,time=1.6):
        start=self.azimuth
        def update(m,a):self.azimuth=start+angle*a;self.redraw()
        scene.play(UpdateFromAlphaFunc(self,update),run_time=time,rate_func=smooth)
        self.azimuth=start+angle;self.redraw()

    def move_plane(self,scene,index,offset,time=1.3):
        start=self.offsets[index]
        def update(m,a):self.offsets[index]=(1-a)*start+a*offset;self.redraw()
        scene.play(UpdateFromAlphaFunc(self,update),run_time=time,rate_func=smooth)
        self.offsets[index]=offset;self.redraw()


def validate_coordinate_planes():
    for n,b in [([0,0,1],0),([0,1,0],0),([1,0,0],0),([1,0,0],.8)]:
        center,u,v,p=rectangle_vertices(n,b)
        assert len(p)==4 and abs(u@v)<1e-9
        assert all(abs(np.dot(n,x)-b)<1e-9 for x in p)
        edges=[p[(i+1)%4]-p[i] for i in range(4)]
        assert all(abs(edges[i]@edges[(i+1)%4])<1e-8 for i in range(4))
    return True
