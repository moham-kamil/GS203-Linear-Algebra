"""Addressable equation systems and augmented matrices for GS203 Chapter 3.

The divider is part of the brackets, so the approved copy/row operations move
it with the matrix. Existing lectures retain the ordinary matrix factory.
"""
from fractions import Fraction
import numpy as np
from manim import *
from .visual_system import math,math_parts,ar,ACCENT,COEFFICIENT,VARIABLE,MUTED,WEIGHT_BOLD
from .matrix_components import EntryMatrix,bracket_pair,matrix
from .reduction import ReductionLectureBase,fraction_tex,row_operation_states
from .elementary_operations import numeric_fraction


class AugmentedMatrix(EntryMatrix):
    def __init__(self,values,**kwargs):
        super().__init__(values,**kwargs)
        # A little additional space reserves the divider without reducing type.
        for row in self.cells:row[-1].shift(RIGHT*.18)
        self.remove(self.brackets)
        self.brackets=bracket_pair(self.entries.get_left()[0]-.23,
            self.entries.get_right()[0]+.23,self.entries.get_bottom()[1]-.14,
            self.entries.get_top()[1]+.14)
        x=(max(self.cell(r,self.ncols-2).get_right()[0] for r in range(self.nrows))+
           min(self.cell(r,self.ncols-1).get_left()[0] for r in range(self.nrows)))/2
        self.divider=Line([x,self.brackets.get_bottom()[1]+.06,0],
            [x,self.brackets.get_top()[1]-.06,0],stroke_width=1.4,color=ACCENT)
        self.brackets.add(self.divider);self.add(self.brackets);self.move_to(ORIGIN)


def augmented_matrix(values,x=0,y=-.2,**kwargs):
    return AugmentedMatrix(values,**kwargs).move_to([x,y,0])


class EquationSystem(VGroup):
    """Numerical terms remain addressable for coefficient/RHS extraction."""
    def __init__(self,coefficients,rhs,variables=None,size=33,row_gap=.28,labels=False,show_zeros=False,orders=None):
        n=len(coefficients[0])
        variables=variables or (['x','y','z'][:n] if n<=3 else [rf'x_{{{j+1}}}' for j in range(n)])
        self.coefficients=coefficients;self.rhs_values=rhs;self.variables=variables
        self.terms=[];self.rhs=[];self.equations=VGroup();self.equal_signs=[]
        self.term_orders=orders or [list(range(n)) for _ in coefficients]
        self.show_zeros=show_zeros
        widths=[]
        for i,row in enumerate(coefficients):
            terms=[]
            order=self.term_orders[i]
            first=order[0] if show_zeros else next((j for j in order if numeric_fraction(row[j])),order[0])
            for j,(value,var) in enumerate(zip(row,variables)):
                q=numeric_fraction(value);sgn='-' if q<0 else '+' if j!=first else ''
                coeff='' if abs(q)==1 else fraction_tex(abs(q))
                tex=sgn+coeff+var if q else ((('' if j==first else '+')+'0'+var) if show_zeros else '0'+var)
                term=math(tex,size)
                if not q and not show_zeros:term.set_opacity(0)
                terms.append(term)
            self.terms.append(terms)
        widths=[max(self.terms[r][c].width for r in range(len(coefficients))) for c in range(len(variables))]
        if orders is not None:widths=[max(widths)]*n
        xs=np.cumsum([0]+[w+.15 for w in widths[:-1]])
        right=sum(widths)+.15*(len(widths)-1)
        for i,terms in enumerate(self.terms):
            for j,t in enumerate(terms):
                slot=self.term_orders[i].index(j) if orders is not None else j
                t.move_to([xs[slot]+widths[slot]/2,-i*(.46+row_gap),0])
            eq=math('=',size).move_to([right+.28,-i*(.46+row_gap),0])
            b=math(str(rhs[i]),size).next_to(eq,RIGHT,buff=.17)
            self.rhs.append(b);self.equal_signs.append(eq)
            self.equations.add(VGroup(*terms,eq,b))
        self.equations.move_to(ORIGIN)
        brace=Brace(self.equations,LEFT,buff=.16,color=WHITE)
        self.left_brace=brace
        super().__init__(brace,self.equations)
        self.line_labels=VGroup()
        if labels:
            for i,line in enumerate(self.equations):
                self.line_labels.add(math(rf'L_{{{i+1}}}:',size-5,MUTED).next_to(line,LEFT,buff=.36))
            self.add(self.line_labels);brace.set_opacity(0)
        self.move_to(ORIGIN)


class SymbolicSystem(VGroup):
    def __init__(self,size=30,homogeneous=False):
        self.coeffs=[];self.variables=[];self.rhs=[];self.rows=VGroup()
        for i in ['1','2',None,'m']:
            if i is None:
                row=math(r'\vdots\qquad\vdots\qquad\qquad\vdots',size).set_y(-1.45)
            else:
                a=[rf'a_{{{i}1}}',rf'a_{{{i}2}}',rf'a_{{{i}n}}']
                row=math_parts(a[0],r'x_1','+',a[1],r'x_2',r'+\cdots+',a[2],r'x_n','=',
                    '0' if homogeneous else rf'b_{{{i}}}',font_size=size)
                self.coeffs.append([row[k] for k in [0,3,6]])
                self.variables.append([row[k] for k in [1,4,7]])
                self.rhs.append(row[9]);row.set_y(-len(self.rows)*.67)
            self.rows.add(row)
        self.rows.arrange(DOWN,buff=.29,aligned_edge=LEFT)
        brace=Brace(self.rows,LEFT,buff=.19,color=WHITE)
        super().__init__(brace,self.rows);self.move_to(ORIGIN)


class LinearSystemsLectureBase(ReductionLectureBase):
    reduction_matrix=staticmethod(augmented_matrix)

    def reduction_run(self,values,specs,prefix,**kwargs):
        # Scaling may prepare elimination rather than normalize a pivot.
        states,_=row_operation_states(values,specs)
        explanations=dict(kwargs.get('explanations') or {})
        for n,(kind,i,j,q) in enumerate(specs):
            if kind!='scale':continue
            pivot=next((numeric_fraction(x) for x in states[n][i][:-1] if numeric_fraction(x)),None)
            if pivot is None or pivot*Fraction(q)!=1:
                explanations.setdefault(n,'نضرب الصف في ثابت غير صفري لتسهيل الاختزال.')
        kwargs['explanations']=explanations
        return super().reduction_run(values,specs,prefix,**kwargs)

    def system(self,a,b,**kwargs):return EquationSystem(a,b,**kwargs)

    def reveal_coefficients(self,system,target,prefix,include_rhs=True):
        """Extract row by row; the augmented RHS participates in every row."""
        self.play(Create(target.brackets),run_time=.35)
        for r,terms in enumerate(system.terms):
            guide=SurroundingRectangle(system.equations[r],buff=.10,color=COEFFICIENT,stroke_width=1.5)
            self.play(Create(guide),run_time=.25)
            self.play(*[TransformFromCopy(t,target.cell(r,c)) for c,t in enumerate(terms)],
                *([TransformFromCopy(system.rhs[r],target.cell(r,target.ncols-1))] if include_rhs else []),run_time=.8)
            self.play(FadeOut(guide),run_time=.2)
            self.hold(prefix+f'_row_{r+1}')
        self.remove(*target.get_family());self.add(target)

    def back_substitute(self,coefficients,rhs,steps,solution,prefix):
        """Read bottom-to-top with a sliding row marker and short arithmetic."""
        self.clean(keep=(self.header,self.heading))
        note=self.text('المنظومة المقابلة للصورة الدرجية، ثم التعويض العكسي من أسفل إلى أعلى:',1.56,26)
        self.show(note)
        system=self.system(coefficients,rhs,size=32).move_to([-3.2,-.35,0])
        self.show(system);self.hold(prefix+'_triangular_system')
        box=None;previous=None;answers=VGroup()
        for k,(row,formula,value_tex) in enumerate(steps):
            marker=SurroundingRectangle(system.equations[row],buff=.12,color=COEFFICIENT,stroke_width=1.6)
            if box is None:box=marker;self.play(Create(box),run_time=.3)
            else:self.play(Transform(box,marker),run_time=.35)
            calculation=math(formula,29).move_to([2.8,.55-k*.95,0]);self.fit_width(calculation,5.5)
            self.play(TransformFromCopy(system.equations[row],calculation),run_time=.65)
            answer=math(value_tex,31,ACCENT).move_to(calculation)
            self.play(ReplacementTransform(calculation,answer),run_time=.5);answers.add(answer)
            self.hold(prefix+f'_value_{k+1}')
        self.play(FadeOut(box),run_time=.25)
        result=math(r'X=\begin{bmatrix}'+r'\\'.join(map(str,solution))+r'\end{bmatrix}\qquad S=\{('+','.join(map(str,solution))+r')\}',32)
        result.move_to([0,-2.85,0]);self.show(result)
        self.play(Create(self.result_box(result)),run_time=.4);self.hold(prefix+'_solution')
        return system

    def read_reduced_solution(self,m,solution,prefix):
        """Identity coefficients pair each variable with the augmented column."""
        self.clean(keep=(self.header,self.heading))
        note=self.text('نقرأ حل المنظومة مباشرة من الصورة الدرجية المختزلة:',1.60,27);self.show(note)
        left=m.copy().set_color(WHITE).move_to([-3.2,-.5,0]);self.show(left)
        n=len(solution)
        names=['x','y','z'][:n] if n<=3 else [rf'x_{{{i+1}}}' for i in range(n)]
        answers=VGroup();guide=None
        for r,(name,value) in enumerate(zip(names,solution)):
            marker=self.operation_box(left,r,COEFFICIENT)
            if guide is None:guide=marker;self.play(Create(guide),run_time=.3)
            else:self.play(Transform(guide,marker),run_time=.3)
            answer=math(name+'='+str(value),34,ACCENT).move_to([2.5,.30-r*.82,0])
            self.play(TransformFromCopy(left.row(r),answer),run_time=.55);answers.add(answer)
            self.hold(prefix+f'_read_{r+1}')
        self.play(FadeOut(guide),run_time=.2)
        result=math(r'X=\begin{bmatrix}'+r'\\'.join(map(str,solution))+r'\end{bmatrix}\qquad S=\{('+','.join(map(str,solution))+r')\}',32).move_to([0,-2.85,0])
        self.show(result);self.play(Create(self.result_box(result)),run_time=.4);self.hold(prefix+'_solution')
