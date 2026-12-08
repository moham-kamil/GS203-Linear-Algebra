"""Exact 3-D plane geometry, projected into the standard fixed lecture camera.

Native vector polygons/meshes remain sharp. A small azimuth change communicates
depth while the header and explanatory text stay fixed and readable.
"""
import itertools
import numpy as np
from manim import *
from .visual_system import math,ACCENT,WARM,COEFFICIENT,VARIABLE,MUTED,BG


def plane_cube_polygon(normal,offset,bound=2.0):
    """Intersect n.x=b with all twelve cube edges and order the convex face."""
    n=np.array(normal,dtype=float);points=[]
    for axis in range(3):
        rest=[k for k in range(3) if k!=axis]
        if abs(n[axis])<1e-9:continue
        for signs in itertools.product([-bound,bound],repeat=2):
            point=np.zeros(3);point[rest]=signs
            point[axis]=(offset-n@point)/n[axis]
            if abs(point[axis])<=bound+1e-8 and not any(np.linalg.norm(point-p)<1e-7 for p in points):points.append(point)
    if len(points)<3:return []
    center=np.mean(points,axis=0);unit=n/np.linalg.norm(n)
    trial=np.array([1.,0,0]) if abs(unit[0])<.8 else np.array([0.,1,0])
    u=np.cross(unit,trial);u/=np.linalg.norm(u);v=np.cross(unit,u)
    return sorted(points,key=lambda p:np.arctan2((p-center)@v,(p-center)@u))


class PlaneDiagram(VGroup):
    """Geometric model in local coordinates, with accurate axes and intersections."""
    def __init__(self,normals,offsets,center=(0,-.7,0),scale=.82,bound=2.0,
                 azimuth=-42,elevation=24,colors=None,point=None,line=None):
        self.normals=[np.array(n,dtype=float) for n in normals];self.offsets=list(offsets)
        self.anchor=np.array(center,dtype=float);self.unit_scale=scale;self.bound=bound
        self.azimuth=azimuth;self.elevation=elevation
        self.colors=colors or [ACCENT,WARM,VARIABLE][:len(normals)]
        self.solution_point=None if point is None else np.array(point,dtype=float)
        self.solution_line=line;self.visible_planes=0;self.show_solution=False;self.show_pair=False
        self.content=VGroup();self.axis_labels=VGroup(*[math(n,22,MUTED) for n in ['x','y','z']])
        self.origin_label=math('O',19,MUTED)
        super().__init__(self.content,self.axis_labels,self.origin_label)
        self.redraw()

    def basis(self):
        yaw=self.azimuth*DEGREES;pitch=self.elevation*DEGREES
        right=np.array([np.cos(yaw),np.sin(yaw),0])
        up=np.array([-np.sin(yaw)*np.sin(pitch),np.cos(yaw)*np.sin(pitch),np.cos(pitch)])
        depth=np.cross(right,up)
        return right,up,depth

    def project(self,p):
        right,up,_=self.basis();p=np.asarray(p)
        return self.anchor+self.unit_scale*np.array([p@right,p@up,0.])

    def shape_for_plane(self,index):
        points=plane_cube_polygon(self.normals[index],self.offsets[index],self.bound)
        if not points:return VGroup()
        color=self.colors[index];corners=[self.project(p) for p in points]
        face=Polygon(*corners,fill_color=color,fill_opacity=.13,stroke_color=color,stroke_width=1.35,stroke_opacity=.8)
        # Fine in-plane grid, clipped exactly to the finite polygon.
        n=self.normals[index];grid=VGroup()
        for axis in range(3):
            for value in np.arange(-self.bound+.5,self.bound,.5):
                hits=[]
                for p,q in zip(points,points[1:]+points[:1]):
                    if abs(q[axis]-p[axis])<1e-8:continue
                    t=(value-p[axis])/(q[axis]-p[axis])
                    if -1e-8<=t<=1+1e-8:
                        hit=p+t*(q-p)
                        if not any(np.linalg.norm(hit-h)<1e-7 for h in hits):hits.append(hit)
                if len(hits)==2:grid.add(Line(self.project(hits[0]),self.project(hits[1]),color=color,stroke_width=.45,stroke_opacity=.23))
        return VGroup(face,grid)

    def redraw(self):
        b=self.bound;content=VGroup();floor=VGroup()
        for t in np.arange(-b,b+.1,1):
            floor.add(Line(self.project([-b,t,-b]),self.project([b,t,-b]),color=MUTED,stroke_width=.5,stroke_opacity=.13))
            floor.add(Line(self.project([t,-b,-b]),self.project([t,b,-b]),color=MUTED,stroke_width=.5,stroke_opacity=.13))
        content.add(floor)
        axes=VGroup()
        for axis in range(3):
            a=np.zeros(3);z=np.zeros(3);a[axis]=-b-.15;z[axis]=b+.35
            axes.add(Arrow(self.project(a),self.project(z),buff=0,color=MUTED,stroke_width=1.0,max_tip_length_to_length_ratio=.035))
            self.axis_labels[axis].move_to(self.project(z)+np.array([.12,.1,0]))
        content.add(axes)
        _,_,depth=self.basis()
        order=sorted(range(self.visible_planes),key=lambda i:(np.array(plane_cube_polygon(self.normals[i],self.offsets[i],b)).mean(axis=0)@depth))
        for i in order:content.add(self.shape_for_plane(i))
        if self.show_pair and len(self.normals)>=2:
            direction=np.cross(self.normals[0],self.normals[1]);direction/=np.linalg.norm(direction)
            a=np.vstack(self.normals[:2]);p=np.linalg.lstsq(a,np.array(self.offsets[:2]),rcond=None)[0]
            content.add(Line(self.project(p-2.15*direction),self.project(p+2.15*direction),color=COEFFICIENT,stroke_width=3.5))
        if self.show_solution:
            if self.solution_line is not None:
                p,d=self.solution_line;p=np.array(p,dtype=float);d=np.array(d,dtype=float);d/=np.linalg.norm(d)
                content.add(Line(self.project(p-2.3*d),self.project(p+2.3*d),color=COEFFICIENT,stroke_width=4.0))
            if self.solution_point is not None:
                p=self.project(self.solution_point)
                content.add(Dot(p,radius=.075,color=COEFFICIENT),Circle(radius=.15,color=COEFFICIENT,stroke_width=1.1,stroke_opacity=.5).move_to(p))
        self.origin_label.move_to(self.project([0,0,0])+np.array([-.13,-.18,0]))
        self.content.become(content)
        return self

    def reveal_plane(self,scene,index):
        self.visible_planes=index+1
        face=self.shape_for_plane(index)
        scene.play(FadeIn(face),run_time=.8)
        scene.remove(face);self.redraw()

    def reveal_solution(self,scene,pair=False):
        previous_pair=self.content[-1] if self.show_pair else None
        if pair:self.show_pair=True
        else:self.show_solution=True;self.show_pair=False
        target=self.copy();target.redraw()
        highlight=(VGroup(*target.content[-2:]) if not pair and self.solution_point is not None
                   else VGroup(target.content[-1]))
        fade_previous=[previous_pair.animate.set_opacity(0)] if previous_pair is not None else []
        scene.play(FadeIn(highlight),*fade_previous,run_time=.65)
        scene.remove(highlight);self.redraw()

    def orbit(self,scene,angle=14,run_time=1.5):
        start=self.azimuth
        def update(mob,alpha):
            self.azimuth=start+angle*alpha;self.redraw()
        scene.play(UpdateFromAlphaFunc(self,update),run_time=run_time,rate_func=smooth)
        self.azimuth=start+angle;self.redraw()


def validate_geometry():
    # The rendered faces lie on their specified mathematical planes.
    for n,b in [([1,1,1],3),([1,-1,0],0),([0,1,-1],0),([1,0,0],0),([1,1,0],0)]:
        points=plane_cube_polygon(n,b)
        assert len(points)>=3
        assert all(abs(np.dot(n,p)-b)<1e-8 for p in points)
    return True
