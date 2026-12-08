"""Opt-in determinant choreography R2. Previous lecture bases stay unchanged."""
from fractions import Fraction
from pathlib import Path
import json
from manim import *
from .determinant_teaching import DeterminantTeachingLectureBase,determinant,det_tex
from .matrix_components import matrix
from .visual_system import ar,en,math,math_parts,ACCENT,WARM,COEFFICIENT,DELETE,WEIGHT_BOLD
from .elementary_operations import numeric_fraction
from .reduction import fraction_tex

class DeterminantRevisionBase(DeterminantTeachingLectureBase):
    def bilingual_title_lines(self,arabic,english,size=50):
        a=VGroup(*[ar(t,size,WHITE,WEIGHT_BOLD) for t in arabic]).arrange(DOWN,buff=.18,aligned_edge=RIGHT)
        e=VGroup(*[en(t,size,WHITE,WEIGHT_BOLD) for t in english]).arrange(DOWN,buff=.18,aligned_edge=LEFT)
        height=max(a.height,e.height)
        a.scale_to_fit_height(height);e.scale_to_fit_height(height)
        factor=min(1,6.05/max(a.width,e.width));a.scale(factor);e.scale(factor)
        self.intro_title_heights=[a.height*.85,e.height*.85]
        return a,e

    def diagonal_guides(self,d,prefix=None,*,hold=False):
        assert d.nrows==d.ncols==2
        g=VGroup(Line(d.cell(0,0).get_center(),d.cell(1,1).get_center(),color=ACCENT,stroke_width=3),Line(d.cell(0,1).get_center(),d.cell(1,0).get_center(),color=WARM,stroke_width=3)).set_z_index(-1)
        self.play(Create(g),run_time=.3)
        if hold:self.hold(prefix+'_diagonals')
        return g

    def minor_copy(self,d,r,c,prefix,*,center=(3.1,-.45,0)):
        guide=VGroup(self.operation_box(d,r,WARM),self.operation_box(d,c,COEFFICIENT,column=True))
        selected=self.box(d.cell(r,c),ACCENT,buff=.06)
        self.play(Create(guide),Create(selected),run_time=.3);self.hold(prefix+'_selected')
        remaining=[[d.values[i][j] for j in range(d.ncols) if j!=c] for i in range(d.nrows) if i!=r]
        minor=determinant(remaining,size=36,h_buff=.38,v_buff=.30).move_to(center)
        name=math(rf'C_{{{r+1}{c+1}}}=',29).next_to(minor,LEFT,buff=.65)
        sign=math('+' if (r+c)%2==0 else '-',34,COEFFICIENT).next_to(minor,LEFT,buff=.22)
        original=d.cell(r,c).copy();marker=math('+' if (r+c)%2==0 else '-',34,COEFFICIENT).move_to(original)
        self.play(Transform(d.cell(r,c),marker),run_time=.4);self.hold(prefix+'_position_sign')
        self.play(Create(minor.brackets),FadeIn(name),TransformFromCopy(d.cell(r,c),sign),run_time=.55)
        sources=[d.cell(i,j) for i in range(d.nrows) if i!=r for j in range(d.ncols) if j!=c]
        self.play(*[TransformFromCopy(src,dst) for src,dst in zip(sources,minor.entries)],run_time=.7)
        self.play(Transform(d.cell(r,c),original),run_time=.25)
        self.remove(*minor.get_family());self.add(minor)
        self.hold(prefix+'_minor')
        if self.qa_dir:
            records=getattr(self,'sign_flow_audit',[]);records.append({'prefix':prefix,'row':r,'column':c,'coefficient':d.values[r][c],'sign':'+' if (r+c)%2==0 else '-','minor':remaining});self.sign_flow_audit=records
            (Path(self.qa_dir)/'sign_flow_audit.json').write_text(json.dumps(records,indent=2))
        return minor,VGroup(name,sign,minor),VGroup(guide,selected)

    def expansion(self,values,axis,index,prefix,*,keep=(),numeric=False,center=(-3.8,-.45,0),result=None,arithmetic_tex=None,answer_tex=None,given=None):
        d=given or determinant(values,size=37,h_buff=.36,v_buff=.30).move_to(center)
        if given is None:self.show(d)
        else:self.play(d.animate.move_to(center),run_time=.5)
        row=self.operation_box(d,index,ACCENT,column=axis=='column');self.play(Create(row),run_time=.3);self.hold(prefix+'_given');self.play(FadeOut(row),run_time=.2)
        coordinates=[(index,j) for j in range(d.ncols)] if axis=='row' else [(i,index) for i in range(d.nrows)]
        terms=[]
        for r,c in coordinates:
            v=values[r][c];sign='+' if (r+c)%2==0 else '-'
            sub=[[values[i][j] for j in range(d.ncols) if j!=c] for i in range(d.nrows) if i!=r]
            terms.append(('' if not terms and sign=='+' else sign)+'('+str(v)+')'+det_tex(sub) if str(v)!='0' else '+0')
        expression=math_parts(r'\det(A)=',*terms,font_size=30).move_to([0,-2.45,0]);self.fit_width(expression,12)
        self.show(expression[0])
        for k,(r,c) in enumerate(coordinates):
            if str(values[r][c])=='0':
                self.play(TransformFromCopy(d.cell(r,c),expression[k+1]),run_time=.45);self.hold(prefix+f'_zero_term_{k+1}');continue
            minor,unit,guide=self.minor_copy(d,r,c,prefix+f'_cofactor_{k+1}')
            diagonals=self.diagonal_guides(minor) if minor.nrows==2 else VGroup()
            self.play(TransformFromCopy(VGroup(d.cell(r,c),unit),expression[k+1]),run_time=.65);self.hold(prefix+f'_term_{k+1}')
            self.play(FadeOut(unit),FadeOut(guide),FadeOut(diagonals),run_time=.25)
        if numeric:
            if arithmetic_tex is None or answer_tex is None:raise ValueError('Supply source arithmetic and answer.')
            calc=self.formula_line(arithmetic_tex,-2.45,34);self.play(ReplacementTransform(expression,calc),run_time=.65);self.hold(prefix+'_arithmetic')
            self.reframe(*keep,d,calc);self.answer(answer_tex,prefix+'_answer',y=-3.35,size=34)
        else:
            calc=self.formula_line(r'\det(A)=a(ei-fh)-b(di-fg)+c(dh-eg)',-2.45,33)
            self.play(ReplacementTransform(expression,calc),run_time=.65);self.play(Create(self.box(calc)),run_time=.3);self.hold(prefix+'_formula')
        return d,expression

    def extract_row_factor(self,d,row,values,factor,prefix,*,factor_label=None,cumulative=None):
        """Extract from one highlighted row in the same fixed determinant."""
        selected=self.operation_box(d,row,ACCENT);self.play(Create(selected),run_time=.25)
        tokens=VGroup(*[d.cell(row,c)[0][0] for c in range(d.ncols)])
        target=determinant(values,size=35,h_buff=.38,v_buff=.30).move_to(d)
        label=math(cumulative or str(factor),35,COEFFICIENT).next_to(target,LEFT,buff=.24)
        if factor_label is not None:label.move_to([factor_label.get_right()[0]-label.width/2,factor_label.get_y(),0])
        flying=[label.copy() for _ in tokens]
        self.play(*[TransformFromCopy(t,f) for t,f in zip(tokens,flying)],run_time=.55)
        self.play(*[FadeOut(f) for f in flying],run_time=.15)
        if factor_label is None:self.add(label)
        else:self.play(ReplacementTransform(factor_label,label),run_time=.25)
        self.play(ReplacementTransform(d,target),run_time=.55)
        self.hold(prefix)
        if self.qa_dir:
            records=getattr(self,'factor_extraction_audit',[]);records.append({'prefix':prefix,'row':row,'before':d.values,'after':target.values,'factor':str(factor),'cumulative':cumulative,'center':target.get_center().tolist(),'factor_right':float(label.get_right()[0])});self.factor_extraction_audit=records
            (Path(self.qa_dir)/'factor_extraction_audit.json').write_text(json.dumps(records,indent=2))
        self.play(FadeOut(selected),run_time=.2)
        return target,label

    def sarrus(self,values,prefix,*,numeric=False,keep=(),center=(-2.8,-.10,0),result=None,given=None):
        d=determinant(values,size=38,h_buff=.40,v_buff=.36);step=d.col(1).get_x()-d.col(0).get_x()
        duplicates=[d.col(k).copy().shift(RIGHT*3*step) for k in (0,1)]
        diagram=VGroup(d,*duplicates).move_to(center)
        cells=[[d.cell(r,c) if c<3 else duplicates[c-3][r] for c in range(5)] for r in range(3)]
        if given is None:self.show(d)
        else:
            self.play(TransformFromCopy(given,d),run_time=.6);self.play(FadeOut(given),run_time=.2)
        self.play(*[TransformFromCopy(d.col(k),duplicates[k]) for k in (0,1)],run_time=.65);self.hold(prefix+'_repeated_columns')
        pi=[[(r,c+r) for r in range(3)] for c in range(3)];ni=[[(r,c-r) for r in range(3)] for c in range(2,5)]
        def value(ix):
            total=Fraction(1)
            for r,c in ix:total*=numeric_fraction(values[r][c%3])
            return total
        def symbolic(ix):return ''.join(str(values[r][c%3]) for r,c in ix)
        positive=[fraction_tex(value(ix)) if numeric else symbolic(ix) for ix in pi];negative=[fraction_tex(value(ix)) if numeric else symbolic(ix) for ix in ni]
        if numeric:
            computed=sum(value(ix) for ix in pi)-sum(value(ix) for ix in ni)
            if result is not None:assert computed==numeric_fraction(result)
        pos=math_parts(positive[0],'+',positive[1],'+',positive[2],font_size=32).move_to([3.1,.15,0]);neg=math_parts(negative[0],'+',negative[1],'+',negative[2],font_size=32).move_to([3.1,-.9,0])
        self.fit_width(pos,5.4);self.fit_width(neg,5.4)
        labels=[ar('مجموع الأقطار الرئيسية',24,ACCENT).move_to([3.1,.75,0]),ar('مجموع الأقطار الفرعية',24,WARM).move_to([3.1,-.3,0])]
        for indices_list,target,color,label,terms,kind in [(pi,pos,ACCENT,labels[0],positive,'positive'),(ni,neg,WARM,labels[1],negative,'negative')]:
            self.show(label);guides=VGroup()
            for k,ix in enumerate(indices_list):
                chosen=VGroup(*[cells[r][c] for r,c in ix]);g=Line(chosen[0].get_center(),chosen[-1].get_center(),color=color,stroke_width=3,stroke_opacity=.65).set_z_index(-1);self.play(Create(g),run_time=.25);guides.add(g)
                if numeric:
                    product=''.join('('+str(values[r][c%3])+')' for r,c in ix)
                    calc=self.formula_line(product+'='+terms[k],-2.7,31);panel=self.calculation_panel(calc,min_width=6.4)
                    self.show(panel,time=.2);self.play(TransformFromCopy(chosen,calc),run_time=.55)
                    self.play(TransformFromCopy(calc,target[2*k]),*([FadeIn(target[2*k-1])] if k else []),run_time=.4);self.hold(prefix+f'_{kind}_{k+1}');self.play(FadeOut(calc),FadeOut(panel),run_time=.2)
                else:
                    self.play(TransformFromCopy(chosen,target[2*k]),*([FadeIn(target[2*k-1])] if k else []),run_time=.6);self.hold(prefix+f'_{kind}_{k+1}')
            self.play(FadeOut(guides),run_time=.2)
        tex=r'\det(A)=('+ '+'.join(positive)+')-('+ '+'.join(negative)+')'
        if numeric:tex+='='+fraction_tex(computed)
        f=self.formula_line(tex,-2.25,33);self.play(TransformFromCopy(VGroup(pos,neg),f),run_time=.65);self.play(Create(self.box(f)),run_time=.3);self.hold(prefix+'_result')
        return diagram,f
