"""Opt-in adjugate/cofactor and Cramer column choreography. No lecture data here."""
from fractions import Fraction
from manim import *
from .determinant_teaching import DeterminantTeachingLectureBase,determinant
from .matrix_components import matrix
from .visual_system import math,ACCENT,COEFFICIENT
from .reduction import fraction_tex

def exact_det(values):
    a=[[Fraction(v) for v in row] for row in values]
    if len(a)==1:return a[0][0]
    return sum((-1)**j*a[0][j]*exact_det([row[:j]+row[j+1:] for row in a[1:]]) for j in range(len(a)))

def cofactors(values):
    n=len(values)
    return [[fraction_tex((-1)**(i+j)*exact_det([[values[r][c] for c in range(n) if c!=j] for r in range(n) if r!=i])) for j in range(n)] for i in range(n)]

class AdjugateTeachingLectureBase(DeterminantTeachingLectureBase):
    def cofactor_matrix(self,given,prefix,*,numeric=True,keep=()):
        n=given.nrows
        values=cofactors(given.values) if numeric else [[rf'C_{{{r+1}{c+1}}}' for c in range(n)] for r in range(n)]
        self.play(given.animate.move_to([-3.8,-.10,0]),run_time=.55)
        c=matrix(values,size=35,h_buff=.43,v_buff=.33).move_to([3.65,-.10,0])
        name=math(r'C=',29).next_to(c,LEFT,buff=.2)
        self.show(name,c.brackets)
        for r in range(n):
            for col in range(n):
                tag=prefix+f'_C{r+1}{col+1}'
                minor,unit,guides=self.minor_copy(given,r,col,tag,center=(.7,-2.55,0))
                if numeric:
                    result=math('='+values[r][col],32).next_to(minor,RIGHT,buff=.25)
                    self.play(TransformFromCopy(minor.entries,result),run_time=.45)
                    self.play(TransformFromCopy(result,c.cell(r,col)),run_time=.45)
                else:
                    result=VGroup();self.play(TransformFromCopy(unit,c.cell(r,col)),run_time=.6)
                self.hold(tag+'_placed')
                self.play(FadeOut(unit),FadeOut(guides),*([FadeOut(result)] if numeric else []),run_time=.25)
        self.remove(*c.get_family());self.add(c)
        self.hold(prefix+'_cofactors_complete')
        return c,name

    def adjugate_from_cofactors(self,c,prefix,*,keep=()):
        self.reframe(c,*keep)
        self.play(c.animate.move_to([-3.6,-.15,0]),run_time=.55)
        tag=math('C=',29).next_to(c,LEFT,buff=.20);self.show(tag)
        values=[list(row) for row in zip(*c.values)]
        adj=matrix(values,size=35,h_buff=.43,v_buff=.33).move_to([3.65,-.15,0])
        cap=math(r'\operatorname{adj}(A)=C^T=',29).next_to(adj,LEFT,buff=.20)
        # Allocate a readable gap for the full adjugate name.
        self.transpose_copy(c,adj)
        self.show(cap);self.hold(prefix+'_adjugate')
        return adj,cap

    def replaced_column(self,source,rhs,index,prefix,*,center=(0,-1.65,0),size=33):
        values=[[rhs.values[r][0] if col==index else source.values[r][col] for col in range(source.ncols)] for r in range(source.nrows)]
        target=determinant(source.values,size=size,h_buff=.39,v_buff=.30).move_to(center)
        self.play(TransformFromCopy(source,target),run_time=.6)
        old=self.box(target.col(index),COEFFICIENT,buff=.10);b=self.box(rhs,ACCENT,buff=.1)
        self.play(Create(old),Create(b),run_time=.25)
        self.hold(prefix+'_column_selected')
        replacement=determinant(values,size=size,h_buff=.39,v_buff=.30).move_to(target)
        self.play(FadeOut(target.col(index)),*[TransformFromCopy(rhs.cell(r,0),replacement.cell(r,index)) for r in range(source.nrows)],run_time=.7)
        self.remove(*target.get_family(),*[replacement.cell(r,index) for r in range(source.nrows)]);self.add(replacement)
        self.play(FadeOut(old),FadeOut(b),run_time=.2)
        self.hold(prefix+'_column_replaced')
        return replacement
