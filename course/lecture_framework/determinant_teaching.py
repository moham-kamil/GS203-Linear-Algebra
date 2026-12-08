"""Addressable determinant entries and source-led determinant teaching.
Opt-in only: earlier lectures and their shared classes keep their behaviour.
"""
from pathlib import Path
import json
from fractions import Fraction
import numpy as np
from manim import *
from .visual_system import math,math_parts,ar,ACCENT,WARM,COEFFICIENT,WEIGHT_BOLD
from .matrix_components import EntryMatrix,matrix
from .inverse_teaching import InverseTeachingLectureBase
from .manual_board import ManualBoardMixin
from .inverse_equations_teaching import InverseEquationTeachingMixin
from .reduction import row_operation_states,fraction_tex
from .elementary_operations import numeric_fraction

class EntryDeterminant(EntryMatrix):
    def __init__(self,values,**kwargs):
        super().__init__(values,**kwargs)
        left=self.brackets.get_left()[0];right=self.brackets.get_right()[0]
        low=self.brackets.get_bottom()[1];high=self.brackets.get_top()[1]
        self.remove(self.brackets)
        self.brackets=VGroup(Line([left,low,0],[left,high,0],color=WHITE,stroke_width=2.1),
                            Line([right,low,0],[right,high,0],color=WHITE,stroke_width=2.1))
        self.add(self.brackets);self.move_to(ORIGIN)

def determinant(values,**kwargs):return EntryDeterminant(values,**kwargs)
def det_tex(values):return r'\begin{vmatrix}'+r'\\'.join('&'.join(map(str,row)) for row in values)+r'\end{vmatrix}'

class DeterminantTeachingLectureBase(ManualBoardMixin,InverseEquationTeachingMixin,InverseTeachingLectureBase):
    reduction_matrix=staticmethod(determinant)

    def hold(self,stage):
        super().hold(stage)
        if not self.qa_dir:return
        family={id(m):m for root in self.mobjects for m in root.get_family()}
        dets=[m for m in family.values() if isinstance(m,EntryDeterminant)]
        bars_ok=all(len(m.brackets)==2 and all(b.width<1e-6 and all(leaf.get_color().to_hex()=='#FFFFFF' for leaf in b.family_members_with_points()) for b in m.brackets) for m in dets)
        solution=getattr(self,'app_solution_heading',None);prompt=getattr(self,'board_prompt',None)
        record={'stage':stage,'determinants':len(dets),'all_bars_white_and_vertical':bars_ok,
            'solution_heading_present':solution is not None,'solution_heading_visible':solution is not None and all(id(x) in family for x in solution.family_members_with_points()),
            'solution_heading_center':solution.get_center().tolist() if solution is not None else None,
            'manual_prompt_id':id(prompt) if prompt is not None else None}
        records=getattr(self,'determinant_audit',[]);records.append(record);self.determinant_audit=records
        (Path(self.qa_dir)/'determinant_audit.json').write_text(json.dumps(records,indent=2))

    def formal_intro(self):
        from .intro_glyph_motion import existing_glyph_intro
        return existing_glyph_intro(self)

    def formula_line(self,tex,y=0,size=36,color=WHITE):
        f=math(tex,size,color);self.fit_width(f,12.0);return f.move_to([0,y,0])

    def answer(self,tex,stage,y=-2.9,size=37):
        f=self.formula_line(tex,y,size);self.show(f);frame=self.box(f)
        self.play(Create(frame),run_time=.3);self.hold(stage);return f,frame

    def det_data(self,values,name='A',center=(0,-.2,0),size=37,bars=False):
        m=(determinant if bars else matrix)(values,size=size,h_buff=.36,v_buff=.29)
        cap=math((r'\det('+name+')=' if bars else name+'='),30).next_to(m,LEFT,buff=.20)
        group=VGroup(cap,m).move_to(center);return group,m

    def stage_formula(self,old,tex,stage,y=None,size=35,boxed=False):
        f=self.formula_line(tex,old.get_y() if y is None else y,size)
        self.play(TransformFromCopy(old,f),run_time=.65)
        if boxed:self.play(Create(self.box(f)),run_time=.3)
        self.hold(stage);return f

    def sarrus(self,values,prefix,*,numeric=False,keep=(),center=(-2.8,-.65,0),result=None,given=None):
        d=determinant(values,size=39,h_buff=.40,v_buff=.38)
        step=d.col(1).get_x()-d.col(0).get_x()
        duplicates=[d.col(k).copy().shift(RIGHT*3*step) for k in (0,1)]
        diagram=VGroup(d,*duplicates).move_to(center)
        cells=[[d.cell(r,c) if c<3 else duplicates[c-3][r] for c in range(5)] for r in range(3)]
        if given is None:self.show(d)
        else:
            self.play(TransformFromCopy(given,d),run_time=.65)
            self.play(FadeOut(given),run_time=.25)
        self.play(*[TransformFromCopy(d.col(k),duplicates[k]) for k in (0,1)],run_time=.7)
        self.hold(prefix+'_repeated_columns')
        pindices=[[(r,c+r) for r in range(3)] for c in range(3)]
        nindices=[[(r,c-r) for r in range(3)] for c in range(2,5)]
        def product(indices):return ''.join('('+str(values[r][c%3])+')' for r,c in indices)
        def value(indices):
            total=Fraction(1)
            for r,c in indices:total*=numeric_fraction(values[r][c%3])
            return total
        def symbolic(indices):
            entries=[str(values[r][c%3]) for r,c in indices]
            return ''.join(v if len(v)==1 and v.isalpha() else '('+v+')' for v in entries)
        positive=[fraction_tex(value(ix)) if numeric else symbolic(ix) for ix in pindices]
        negative=[fraction_tex(value(ix)) if numeric else symbolic(ix) for ix in nindices]
        if numeric:
            computed=sum(value(ix) for ix in pindices)-sum(value(ix) for ix in nindices)
            if result is not None:assert computed==numeric_fraction(result)
        pos=math_parts(positive[0],'+',positive[1],'+',positive[2],font_size=32).move_to([3.15,-.5,0])
        neg=math_parts(negative[0],'+',negative[1],'+',negative[2],font_size=32).move_to([3.15,-1.55,0])
        self.fit_width(pos,5.4);self.fit_width(neg,5.4)
        label1=ar('مجموع الأقطار الرئيسية',24,ACCENT).move_to([3.15,.1,0])
        label2=ar('مجموع الأقطار الفرعية',24,WARM).move_to([3.15,-.95,0])
        for sign,indices_list,target,color,label in [(1,pindices,pos,ACCENT,label1),(-1,nindices,neg,WARM,label2)]:
            self.show(label);guides=VGroup()
            for k,indices in enumerate(indices_list):
                chosen=VGroup(*[cells[r][c] for r,c in indices])
                line=Line(chosen[0].get_center(),chosen[-1].get_center(),color=color,stroke_width=3,stroke_opacity=.65).set_z_index(-1)
                self.play(Create(line),run_time=.3);guides.add(line)
                if numeric:
                    calc=self.formula_line(product(indices)+'='+ (positive if sign==1 else negative)[k],-3.05,31)
                    self.play(TransformFromCopy(chosen,calc),run_time=.6)
                    self.play(TransformFromCopy(calc,target[2*k]),*([FadeIn(target[2*k-1])] if k else []),run_time=.45)
                    self.hold(prefix+f'_{"positive" if sign==1 else "negative"}_{k+1}')
                    self.play(FadeOut(calc),run_time=.2)
                else:
                    self.play(TransformFromCopy(chosen,target[2*k]),*([FadeIn(target[2*k-1])] if k else []),run_time=.65)
                    self.hold(prefix+f'_{"positive" if sign==1 else "negative"}_{k+1}')
            self.play(FadeOut(guides),run_time=.25)
        tex=r'\det(A)=('+ '+'.join(positive)+')-('+ '+'.join(negative)+')'
        if numeric:tex+='='+fraction_tex(computed)
        f=self.formula_line(tex,-3.0,33)
        self.play(TransformFromCopy(VGroup(pos,neg),f),run_time=.7)
        self.play(Create(self.box(f)),run_time=.3);self.hold(prefix+'_result')
        return diagram,f

    def minor_copy(self,d,r,c,prefix,*,center=(3.1,-.6,0)):
        guide=VGroup(self.operation_box(d,r,WARM),self.operation_box(d,c,COEFFICIENT,column=True))
        selected=self.box(d.cell(r,c),ACCENT,buff=.06)
        self.play(Create(guide),Create(selected),run_time=.3);self.hold(prefix+'_selected')
        remaining=[[d.values[i][j] for j in range(d.ncols) if j!=c] for i in range(d.nrows) if i!=r]
        minor=determinant(remaining,size=36,h_buff=.38,v_buff=.30).move_to(center)
        sign='+' if (r+c)%2==0 else '-'
        name=math(rf'C_{{{r+1}{c+1}}}={sign}M_{{{r+1}{c+1}}}='+('-' if sign=='-' else ''),29).next_to(minor,LEFT,buff=.22)
        self.play(Create(minor.brackets),FadeIn(name),run_time=.3)
        sources=[d.cell(i,j) for i in range(d.nrows) if i!=r for j in range(d.ncols) if j!=c]
        self.play(*[TransformFromCopy(src,dst) for src,dst in zip(sources,minor.entries)],run_time=.75)
        self.hold(prefix+'_minor')
        return minor,VGroup(name,minor),VGroup(guide,selected)

    def expansion(self,values,axis,index,prefix,*,keep=(),numeric=False,center=(-3.8,-.55,0),result=None,arithmetic_tex=None,answer_tex=None):
        d=determinant(values,size=37,h_buff=.36,v_buff=.30).move_to(center)
        self.show(d);self.hold(prefix+'_given')
        coordinates=[(index,j) for j in range(d.ncols)] if axis=='row' else [(i,index) for i in range(d.nrows)]
        terms=[]
        for r,c in coordinates:
            v=values[r][c];sign='+' if (r+c)%2==0 else '-'
            sub=[[values[i][j] for j in range(d.ncols) if j!=c] for i in range(d.nrows) if i!=r]
            terms.append(('' if not terms and sign=='+' else sign)+str(v)+det_tex(sub) if str(v)!='0' else '+0')
        expression=math_parts(r'\det(A)=',*terms,font_size=30).move_to([0,-2.55,0]);self.fit_width(expression,12)
        self.show(expression[0])
        for k,(r,c) in enumerate(coordinates):
            if str(values[r][c])=='0':
                box=self.box(d.cell(r,c),ACCENT,buff=.06)
                self.play(Create(box),TransformFromCopy(d.cell(r,c),expression[k+1]),run_time=.6)
                self.hold(prefix+f'_zero_term_{k+1}');self.play(FadeOut(box),run_time=.2);continue
            minor,unit,guide=self.minor_copy(d,r,c,prefix+f'_cofactor_{k+1}')
            self.play(TransformFromCopy(VGroup(d.cell(r,c),unit),expression[k+1]),run_time=.65)
            self.hold(prefix+f'_term_{k+1}')
            self.play(FadeOut(unit),FadeOut(guide),run_time=.3)
        if numeric:
            if arithmetic_tex is None or answer_tex is None:raise ValueError('Pass source arithmetic and answer TeX from the lecture module.')
            calc=self.formula_line(arithmetic_tex,-2.55,34)
            self.play(ReplacementTransform(expression,calc),run_time=.65);self.hold(prefix+'_arithmetic')
            self.reframe(*keep,d,calc)
            self.answer(answer_tex,prefix+'_answer',y=-3.4,size=34)
        else:
            self.play(Create(self.box(expression)),run_time=.3);self.hold(prefix+'_formula')
        return d,expression

    def copy_and_operate(self,*args,**kwargs):
        result,guides=super().copy_and_operate(*args,**kwargs)
        if getattr(self,'track_determinant_factor',False):
            op=args[2];kind=op[1]
            if kind.endswith('swap'):self.det_correction*=-1
            elif kind.endswith('scale'):
                from .elementary_operations import operation_factor
                self.det_correction/=numeric_fraction(operation_factor(op[0],kind))
            label=self.factor_caption(self.det_correction)
            self.play(Transform(self.det_factor_label,label),run_time=.25)
            self.det_operation_audit.append({'operation':op[0],'correction_factor':str(self.det_correction),'values':result.values})
        return result,guides

    def factor_caption(self,value):
        label=self.inline_question([('a','عامل التصحيح للمحدد الأصلي:'),('m',str(value))],25,29)
        return label.move_to([0,1.05,0])

    def verify_form(self,m,reduced,prefix):
        if isinstance(m,EntryDeterminant):
            targets=[m.col(0)] if getattr(self,'det_goal','triangular')=='column' else [m.cell(i,i) for i in range(m.nrows)]
            self.det_marker=VGroup(*[self.box(t,ACCENT,buff=.09) for t in targets])
            self.play(Create(self.det_marker),run_time=.3);self.hold(prefix+'_det_goal');return
        return super().verify_form(m,reduced,prefix)

    def result_box(self,m):
        if isinstance(m,EntryDeterminant) and hasattr(self,'det_marker'):return self.det_marker
        return super().result_box(m)

    def determinant_operations(self,values,operations,prefix,*,keep=(),groups=None,goal='triangular',prepared_matrix=None):
        self.det_correction=Fraction(1);self.det_factor_label=self.factor_caption(1)
        self.show(self.det_factor_label);self.track_determinant_factor=True;self.det_goal=goal
        self.det_operation_audit=[]
        try:
            m,states,ops=self.reduction_run(values,operations,prefix,keep=(*keep,self.det_factor_label),application=True,
                groups=groups or [1]*len(operations),initial_name=None,result_name=None,prepared_matrix=prepared_matrix)
        finally:self.track_determinant_factor=False
        if self.qa_dir:
            (Path(self.qa_dir)/(prefix+'_operations.json')).write_text(json.dumps(self.det_operation_audit,ensure_ascii=False,indent=2))
        return m,self.det_correction,self.det_factor_label
