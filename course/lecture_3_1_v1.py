"""GS203 Lecture 3-1 — Systems of Linear Equations.

Scientific authority: source_sheets/Lecture_3_1.docx, preserved byte for byte.
Render: manim -qh --fps 60 lecture_3_1.py LinearSystemsLecture
Present: manim-slides present --full-screen --next-terminates-loop LinearSystemsLecture
LECTURE_SECTION selects one method for isolated visual QA.
"""
import json
import os
from pathlib import Path
import numpy as np
from manim import *
from lecture_framework import ar,en,math,matrix,ACCENT,MUTED,WARM,COEFFICIENT,WEIGHT_BOLD
from lecture_framework.visual_system import VARIABLE,DELETE,math_parts
from lecture_framework.linear_systems import (LinearSystemsLectureBase,SymbolicSystem,
    augmented_matrix,EquationSystem)
from lecture_framework.spatial_diagrams import PlaneDiagram
from lecture_framework.reduction import row_operation_states

config.max_files_cached=20000
ROOT=Path(__file__).resolve().parent
PAPER=json.loads((ROOT/'source_sheets/Lecture_3_1_content.json').read_text())
def wt(p):return PAPER[str(p)]['text'].strip()
def wm(p,k=0):return PAPER[str(p)]['math'][k]
def aug(p,a=0,b=1):
    parts=PAPER[str(p)]['matrices']
    return [left+[right[0]] for left,right in zip(parts[a],parts[b])]
def add(i,j,q):return ('add',i-1,j-1,str(q))
def scale(i,q):return ('scale',i-1,i-1,str(q))

SIMPLE_A=[[1,1],[1,-1]];SIMPLE_B=[5,1]
APPLICATION_A=[[1,-1,2,-1],[2,1,-2,-2],[-1,2,-4,1]];APPLICATION_B=[-1,-2,1]
EQUIVALENT_A=[[2,3,1],[6,7,3],[4,6,3]];EQUIVALENT_B=[11,29,25]
GAUSS=aug(126);GAUSS_OPS=[add(2,1,-2),add(3,1,-3),scale(3,2),add(3,2,-3)]
REF=aug(127,4,5)
JORDAN_OPS=[scale(3,-1),add(1,3,-2),add(2,3,7),scale(2,'1/2'),add(1,2,-1)]


class LinearSystemsLecture(LinearSystemsLectureBase):
    CHAPTER_AR='الباب الثالث — منظومات المعادلات الخطية'
    LECTURE_AR='المحاضرة \u200e3-1\u200e'
    LECTURE_EN='Lecture 3-1'
    TITLE_AR='منظومة المعادلات الخطية'
    TITLE_EN='Systems of Linear Equations'
    HEADER_TITLE_SCALE=.40

    SECTIONS=[('Introduction','formal_intro'),('Linear equation','linear_equation'),
      ('Line and plane','equation_geometry'),('Example 1','classification'),
      ('Linear system','linear_system'),('Solution','solution_concept'),
      ('Intersecting lines','intersecting_lines'),('Three planes point','three_planes_point'),
      ('Three planes line','three_planes_line'),('Matrix form','matrix_form'),
      ('Augmented matrix','augmented_definition'),('System types','system_types'),
      ('Types lines','types_lines'),('Types planes','types_planes'),
      ('Application 1','application_one'),('Equivalent systems','equivalent_systems'),
      ('Equivalent rows','equivalent_rows'),('Solution methods','solution_methods'),
      ('Gaussian elimination','gauss_method'),('Example 2','example_two'),
      ('Gauss Jordan','jordan_method'),('Example 3','example_three'),
      ('Exercises','exercises'),('Homework','homework')]

    def construct(self):
        selected=os.getenv('LECTURE_SECTION')
        if selected and selected!='formal_intro':
            self.header=self.header_template();self.add(self.header)
        for name,method in self.SECTIONS:
            if selected and selected!=method:continue
            self.next_section(name);getattr(self,method)()

    def caption(self,arabic,tex,y,size=27):
        group=VGroup(math(tex,size),ar(arabic,size)).arrange(RIGHT,buff=.25)
        self.fit_width(group,12.0);group.to_edge(RIGHT,buff=.68).set_y(y)
        return group

    def linear_equation(self):
        self.page('المعادلة الخطية')
        intro=self.text(wt(2),1.57,29);self.show(intro)
        formula=math_parts('a_1','x_1','+','a_2','x_2',r'+\cdots+','a_n','x_n','=','b',font_size=43)
        formula.move_to([0,.35,0]);self.show(formula);self.hold('LE_general_form')
        notes=[('المجاهيل (المتغيرات)',r'x_1,x_2,\ldots,x_n',-.80,VARIABLE,[1,4,7]),
               ('المعاملات',r'a_1,a_2,\ldots,a_n',-1.48,COEFFICIENT,[0,3,6]),
               ('الحد المطلق','b',-2.16,ACCENT,[9])]
        for arabic,tex,y,color,indices in notes:
            label=self.caption(arabic,tex,y)
            self.play(*[formula[i].animate.set_color(color) for i in indices],FadeIn(label),run_time=.5)
            self.hold('LE_'+['variables','coefficients','constant'][notes.index((arabic,tex,y,color,indices))])
        condition=self.text('المعاملات لا تساوي صفراً في آن واحد.',-3.04,27)
        domain=math(r'a_1,a_2,\ldots,a_n,b\in\mathbb{R}',28,MUTED).next_to(condition,LEFT,buff=.4)
        self.show(condition,domain);self.hold('LE_nonzero_coefficients')

    def axes2(self,x_range,y_range,width=6.5,height=4,center=(0,-.7,0)):
        axes=Axes(x_range=x_range,y_range=y_range,x_length=width,y_length=height,
            axis_config={'color':MUTED,'stroke_width':1.1,'include_tip':True,'tip_width':.12,'tip_height':.12},
            tips=True).move_to(center)
        labels=VGroup(math('x',23,MUTED).next_to(axes.x_axis,RIGHT,buff=.08),
            math('y',23,MUTED).next_to(axes.y_axis,UP,buff=.08),
            math('O',19,MUTED).next_to(axes.c2p(0,0),DL,buff=.08))
        return axes,labels

    def equation_geometry(self):
        self.page('المعادلة الخطية في متغيرين')
        general=self.formula(r'a_1x+a_2y=b',1.40,38);self.show(general)
        axes,labels=self.axes2([-1,6,1],[-1,4,1],7.1,3.7,(0,-.85,0))
        self.play(Create(axes),FadeIn(labels),run_time=.6)
        line=axes.plot(lambda x:2-x/2,x_range=[-1,6],color=ACCENT,stroke_width=3.2)
        equation=math('x+2y=4',29,ACCENT).move_to([3.6,.34,0])
        self.play(Create(line),FadeIn(equation),run_time=.9);self.hold('GEO_line')
        dot=Dot(axes.c2p(0,2),radius=.065,color=COEFFICIENT)
        value=ValueTracker(0);dot.add_updater(lambda m:m.move_to(axes.c2p(value.get_value(),2-value.get_value()/2)))
        self.show(dot);self.play(value.animate.set_value(4),run_time=1.6);dot.clear_updaters()
        point=math('(4,0)',25,COEFFICIENT).next_to(dot,UR,buff=.12)
        self.show(point);self.hold('GEO_line_points')
        self.page('المعادلة الخطية في ثلاثة متغيرات',related=True)
        f=self.formula(r'a_1x+a_2y+a_3z=b',1.43,37);self.show(f)
        view=PlaneDiagram([[1,1,1]],[3],center=(-.9,-.85,0),scale=.72,bound=2.4)
        self.add(view);view.reveal_plane(self,0)
        lab=math('x+y+z=3',29,ACCENT).move_to([3.9,-.05,0])
        name=ar('مستوى',29,ACCENT).move_to([3.9,-.72,0]);self.show(lab,name)
        self.hold('GEO_plane');view.orbit(self,18,1.5);self.hold('GEO_plane_orbit')

    def classification(self):
        self.page('مثال 1 — التمييز بين المعادلات الخطية وغير الخطية')
        heads=VGroup(ar('معادلات غير خطية',28,DELETE,WEIGHT_BOLD).move_to([-3.4,1.48,0]),
            ar('معادلات خطية',28,ACCENT,WEIGHT_BOLD).move_to([3.3,1.48,0]))
        self.show(heads)
        linear=[28,29,30,31,32,33,34];nonlinear=[20,21,22,23,24,25]
        previous=None
        for k in range(7):
            for side,paragraphs,x,color in [('linear',linear,3.3,ACCENT),('nonlinear',nonlinear,-3.4,DELETE)]:
                if k>=len(paragraphs):continue
                f=math(wm(paragraphs[k]),28 if k<6 else 25).move_to([x,.72-k*.59,0])
                self.fit_width(f,5.8);self.show(f,time=.3)
                marker=Line(f.get_left()+DOWN*(f.height/2+.07),f.get_right()+DOWN*(f.height/2+.07),color=color,stroke_width=1.7)
                if previous:self.play(FadeOut(previous),run_time=.15)
                self.play(Create(marker),run_time=.25);previous=marker
                self.hold(f'CLASS_{side}_{k+1}')
        self.play(FadeOut(previous),run_time=.2);self.hold('CLASS_all')

    def linear_system(self):
        self.page('منظومة المعادلات الخطية')
        self.show(self.text(wt(39),1.62,28))
        system=SymbolicSystem(34).move_to([-2.75,-.65,0]);self.show(system)
        self.hold('SYS_general')
        lines=[('المجاهيل (المتغيرات)',r'x_1,\ldots,x_n',.25,VARIABLE),
            ('المعاملات',r'a_{ij}',-.48,COEFFICIENT),('الحدود المطلقة',r'b_1,\ldots,b_m',-1.21,ACCENT)]
        for label,tex,y,color in lines:
            note=VGroup(math(tex,27,color),ar(label,25)).arrange(RIGHT,buff=.24).move_to([3.55,y,0]);self.fit_width(note,5.4)
            self.show(note)
            objects=(system.variables if color==VARIABLE else system.coeffs if color==COEFFICIENT else [[x] for x in system.rhs])
            self.play(*[x.animate.set_color(color) for row in objects for x in row],run_time=.4)
            self.hold('SYS_'+{VARIABLE:'variables',COEFFICIENT:'coefficients',ACCENT:'constants'}[color])
        sizes=VGroup(self.caption('عدد المعادلات','m',-2.78,28),self.caption('عدد المجاهيل','n',-3.35,28))
        self.show(sizes);self.hold('SYS_dimensions')

    def solution_concept(self):
        self.page('حل منظومة المعادلات الخطية')
        d=self.text(wt(47),1.35,28);self.show(d);self.hold('SOL_definition')
        system=self.system(SIMPLE_A,SIMPLE_B,size=38).move_to([-3.4,-.8,0]);self.show(system)
        self.hold('SOL_example')
        brace=SurroundingRectangle(system.equations,buff=.16,color=COEFFICIENT,stroke_width=1.5)
        self.play(Create(brace),run_time=.35)
        step=math(r'2x=6\ \Longrightarrow\ x=3',34).move_to([2.5,-.18,0])
        self.play(TransformFromCopy(system.equations,step),run_time=.7);self.hold('SOL_add')
        step2=math(r'3+y=5\ \Longrightarrow\ y=2',34).move_to([2.5,-1.12,0]);self.show(step2)
        self.hold('SOL_substitute')
        self.play(FadeOut(brace),run_time=.2)
        answer=math(r'(x,y)=(3,2)\qquad S=\{(3,2)\}',35).move_to([0,-2.75,0]);self.show(answer)
        self.play(Create(self.result_box(answer)),run_time=.4);self.hold('SOL_ordered_pair_and_set')
        self.page('التحقق من الحل',related=True)
        check=math_parts('3+2','=','5',r'\qquad','3-2','=','1',font_size=40).move_to([0,.25,0]);self.show(check)
        both=self.text('القيم نفسها تحقق جميع معادلات المنظومة في آنٍ واحد.',-1.20,29)
        self.play(check[0].animate.set_color(VARIABLE),check[4].animate.set_color(VARIABLE),FadeIn(both),run_time=.55)
        self.hold('SOL_verify_both')

    def intersecting_lines(self):
        self.page('التفسير الهندسي لحل المنظومة')
        definition=self.text(wt(56),1.38,27);self.show(definition);self.hold('INT_definition')
        axes,labels=self.axes2([-.5,6.5,1],[-1.3,5.8,1],6.3,4.1,(-2.15,-1.0,0))
        self.play(Create(axes),FadeIn(labels),run_time=.55)
        l1=axes.plot(lambda x:5-x,x_range=[-.3,6.2],color=ACCENT,stroke_width=3)
        l2=axes.plot(lambda x:x-1,x_range=[-.3,6.2],color=WARM,stroke_width=3)
        eq1=math('x+y=5',31,ACCENT).move_to([3.7,.0,0]);eq2=math('x-y=1',31,WARM).move_to([3.7,-.78,0])
        self.play(Create(l1),FadeIn(eq1),run_time=.7);self.hold('INT_first_line')
        self.play(Create(l2),FadeIn(eq2),run_time=.7);self.hold('INT_second_line')
        p=axes.c2p(3,2);dot=Dot(p,radius=.08,color=COEFFICIENT)
        guides=VGroup(DashedLine(axes.c2p(3,0),p,color=COEFFICIENT,stroke_width=1.1),
            DashedLine(axes.c2p(0,2),p,color=COEFFICIENT,stroke_width=1.1))
        self.play(Create(guides),FadeIn(dot),run_time=.5)
        result=math('(3,2)',29,COEFFICIENT).next_to(dot,UR,buff=.15)
        label=math(r'S=\{(3,2)\}',33).move_to([3.7,-1.8,0]);self.show(result,label)
        self.play(Create(self.result_box(label)),run_time=.35);self.hold('INT_common_point')

    def three_planes_point(self):
        self.page('تقاطع ثلاثة مستويات في نقطة')
        equations=VGroup(*[math(t,29,c) for t,c in zip(['x+y+z=3','x-y=0','y-z=0'],[ACCENT,WARM,VARIABLE])]).arrange(DOWN,buff=.35).move_to([4.2,.10,0])
        view=PlaneDiagram([[1,1,1],[1,-1,0],[0,1,-1]],[3,0,0],center=(-1.5,-.8,0),scale=.90,bound=2.1,point=[1,1,1])
        self.add(view)
        for i in range(3):
            view.reveal_plane(self,i);self.show(equations[i],time=.3)
            if i==1:view.reveal_solution(self,pair=True)
            self.hold(f'PLANES_point_plane_{i+1}')
        view.reveal_solution(self);self.hold('PLANES_point_intersection')
        answer=math(r'S=\{(1,1,1)\}',31).move_to([4.2,-1.85,0]);self.show(answer)
        self.play(Create(self.result_box(answer)),run_time=.35)
        view.orbit(self,16,1.5);self.hold('PLANES_point_orbit')

    def three_planes_line(self):
        self.page('تقاطع ثلاثة مستويات في مستقيم مشترك')
        equations=VGroup(*[math(t,29,c) for t,c in zip(['x=0','y=0','x+y=0'],[ACCENT,WARM,VARIABLE])]).arrange(DOWN,buff=.35).move_to([4.1,.2,0])
        view=PlaneDiagram([[1,0,0],[0,1,0],[1,1,0]],[0,0,0],center=(-1.5,-.75,0),scale=.9,bound=2.1,line=([0,0,0],[0,0,1]))
        self.add(view)
        for i in range(3):
            view.reveal_plane(self,i);self.show(equations[i],time=.25);self.hold(f'PLANES_line_plane_{i+1}')
        view.reveal_solution(self)
        answer=math(r'S=\{(0,0,t):t\in\mathbb{R}\}',28).move_to([3.9,-1.75,0]);self.fit_width(answer,5.0)
        self.show(answer);self.play(Create(self.result_box(answer)),run_time=.35)
        view.orbit(self,17,1.5);self.hold('PLANES_common_line')

    def symbolic_matrices(self,size=28):
        a=matrix([[r'a_{11}',r'a_{12}',r'\cdots',r'a_{1n}'],
            [r'a_{21}',r'a_{22}',r'\cdots',r'a_{2n}'],
            [r'\vdots',r'\vdots',r'\ddots',r'\vdots'],
            [r'a_{m1}',r'a_{m2}',r'\cdots',r'a_{mn}']],size=size,h_buff=.24,v_buff=.23)
        x=matrix([[r'x_1'],[r'x_2'],[r'\vdots'],[r'x_n']],size=size,v_buff=.23)
        b=matrix([[r'b_1'],[r'b_2'],[r'\vdots'],[r'b_m']],size=size,v_buff=.23)
        return a,x,b

    def matrix_form(self):
        self.page('التمثيل المصفوفي للمنظومة')
        self.show(self.text(wt(63),1.62,28))
        source=SymbolicSystem(29).move_to([-3.45,-.45,0]);self.fit_width(source,5.75);self.show(source);self.hold('MAT_source_system')
        a,x,b=self.symbolic_matrices(27);equals=math('=',33)
        product=VGroup(a,x,equals,b).arrange(RIGHT,buff=.22).move_to([3.3,-.5,0]);self.fit_width(product,6.0)
        # Preserve the three source row mappings; dots remain dots.
        self.play(Create(a.brackets),run_time=.3)
        for rr,r in enumerate([0,1,3]):
            self.play(*[TransformFromCopy(source.coeffs[rr][cc],a.cell(r,c)) for cc,c in enumerate([0,1,3])],run_time=.7)
        dots=VGroup(a.cell(0,2),a.cell(1,2),a.row(2),a.cell(3,2));self.show(dots,time=.25)
        self.remove(*a.get_family());self.add(a)
        self.hold('MAT_coefficients')
        self.play(Create(x.brackets),*[TransformFromCopy(source.variables[0][k],x.cell(r,0)) for k,r in enumerate([0,1,3])],FadeIn(x.cell(2,0)),run_time=.75)
        self.remove(*x.get_family());self.add(x);self.hold('MAT_unknowns')
        self.play(Create(b.brackets),*[TransformFromCopy(source.rhs[k],b.cell(r,0)) for k,r in enumerate([0,1,3])],FadeIn(b.cell(2,0)),FadeIn(equals),run_time=.75)
        self.remove(*b.get_family());self.add(b);self.hold('MAT_constants')
        names=VGroup(*[math(t,26,c).next_to(m,DOWN,buff=.26) for t,c,m in [('A',COEFFICIENT,a),('X',VARIABLE,x),('B',ACCENT,b)]])
        self.show(names)
        f=math_parts('A','X','=','B',font_size=42).move_to([0,-2.65,0])
        self.play(TransformFromCopy(names[0],f[0]),TransformFromCopy(names[1],f[1]),FadeIn(f[2]),TransformFromCopy(names[2],f[3]),run_time=.65)
        self.play(Create(self.result_box(f)),run_time=.35);self.hold('MAT_AX_B')
        self.page('مصفوفات المنظومة وأبعادها',related=True)
        a,x,b=self.symbolic_matrices(33)
        mats=VGroup(a,x,b).arrange(RIGHT,buff=1.8).move_to([0,-.5,0]);self.show(mats)
        for m,label,arabic,dim,color in [(a,'A','مصفوفة المعاملات',r'm\times n',COEFFICIENT),
             (x,'X','متجه المجاهيل',r'n\times1',VARIABLE),(b,'B','متجه الحدود المطلقة',r'm\times1',ACCENT)]:
            name=math(label,31,color).next_to(m,UP,buff=.35)
            dimension=math(dim,27,color).next_to(m,DOWN,buff=.26)
            text=ar(arabic,25).next_to(dimension,DOWN,buff=.26)
            self.show(name,dimension,text);self.hold('MAT_dimension_'+label)

    def augmented_definition(self):
        self.page('المصفوفة الموسعة')
        d=self.text(wt(71),1.4,28);self.show(d);self.hold('AUG_definition')
        a,x,b=self.symbolic_matrices(32)
        a.move_to([-3.2,-.65,0]);b.move_to([3.4,-.65,0]);self.show(a,b)
        labels=VGroup(math('A',30,COEFFICIENT).next_to(a,UP,buff=.25),math('B',30,ACCENT).next_to(b,UP,buff=.25));self.show(labels)
        self.hold('AUG_separate')
        vals=[row+[r'b_'+('{'+str(i)+'}' if isinstance(i,int) else '{m}')] for row,i in zip(a.values,[1,2,'dots','m'])]
        vals[2][-1]=r'\vdots'
        target=augmented_matrix(vals,size=32,h_buff=.32,v_buff=.25).move_to([0,-.65,0])
        flying=[]
        for r in range(4):
            for c in range(4):flying.append(TransformFromCopy(a.cell(r,c),target.cell(r,c)))
            flying.append(TransformFromCopy(b.cell(r,0),target.cell(r,4)))
        self.play(*flying,FadeOut(a),FadeOut(b),FadeOut(labels),Create(target.brackets),run_time=1.1)
        self.remove(*target.get_family());self.add(target)
        name=math(r'[A\mid B]',34,ACCENT).next_to(target,UP,buff=.35)
        dimension=math(r'm\times(n+1)',32).next_to(target,DOWN,buff=.36)
        self.show(name,dimension);self.hold('AUG_combined')
        cols=SurroundingRectangle(VGroup(*[target.col(c) for c in range(4)]),buff=.09,color=COEFFICIENT,stroke_width=1.5)
        last=SurroundingRectangle(target.col(4),buff=.1,color=ACCENT,stroke_width=1.5)
        self.play(Create(cols),Create(last),run_time=.5);self.hold('AUG_blocks')

    def system_types(self):
        self.page('أنواع منظومات المعادلات الخطية')
        self.show(self.text(wt(74),1.57,28));self.hold('TYPE_classification')
        left=SymbolicSystem(28,homogeneous=True).move_to([-3.3,-.75,0]);right=SymbolicSystem(28).move_to([3.35,-.75,0])
        heads=VGroup(ar('المنظومة المتجانسة',28,ACCENT,WEIGHT_BOLD).move_to([-3.3,.95,0]),
                     ar('المنظومة غير المتجانسة',28,WARM,WEIGHT_BOLD).move_to([3.35,.95,0]))
        self.show(heads[0],left);self.play(*[x.animate.set_color(ACCENT) for x in left.rhs],run_time=.4)
        f1=math('AX=O',36,ACCENT).move_to([-3.3,-2.65,0]);self.show(f1);self.hold('TYPE_homogeneous')
        self.show(heads[1],right);self.play(*[x.animate.set_color(WARM) for x in right.rhs],run_time=.4)
        f2=math(r'AX=B,\quad B\ne O',35,WARM).move_to([3.35,-2.65,0]);self.show(f2);self.hold('TYPE_nonhomogeneous')

    def types_lines(self):
        self.page('التفسير الهندسي لنوعي المنظومات')
        note=self.text('المتجانسة: تمر جميع المستقيمات بنقطة الأصل.',1.55,27);self.show(note)
        axes,labels=self.axes2([-3.5,5,1],[-3.2,5.5,1],6.7,4.0,(-1.7,-1.0,0));self.play(Create(axes),FadeIn(labels),run_time=.5)
        line1=axes.plot(lambda x:-x,x_range=[-3.1,3.1],color=ACCENT,stroke_width=3)
        line2=axes.plot(lambda x:x,x_range=[-3.1,5],color=WARM,stroke_width=3)
        f1=math('x+y=0',30,ACCENT).move_to([4.1,.1,0]);f2=math('x-y=0',30,WARM).move_to([4.1,-.65,0])
        self.play(Create(line1),Create(line2),FadeIn(f1),FadeIn(f2),run_time=.8)
        dot=Dot(axes.c2p(0,0),radius=.075,color=COEFFICIENT);self.show(dot);self.hold('TYPE_lines_origin')
        newnote=self.text('غير المتجانسة: يوجد على الأقل مستقيم لا يمر بنقطة الأصل.',1.55,27)
        shifted1=axes.plot(lambda x:5-x,x_range=[-.4,5],color=ACCENT,stroke_width=3)
        shifted2=axes.plot(lambda x:x-1,x_range=[-2.1,5],color=WARM,stroke_width=3)
        nf1=math('x+y=5',30,ACCENT).move_to(f1);nf2=math('x-y=1',30,WARM).move_to(f2)
        self.play(Transform(note,newnote),Transform(line1,shifted1),Transform(line2,shifted2),
            Transform(f1,nf1),Transform(f2,nf2),dot.animate.move_to(axes.c2p(3,2)),run_time=1.25)
        self.hold('TYPE_lines_shifted')

    def types_planes(self):
        self.page('المتجانسة وغير المتجانسة في ثلاثة أبعاد')
        note=self.text('المتجانسة: جميع المستويات تمر بالأصل؛ غير المتجانسة: مستوى واحد على الأقل لا يمر به.',1.5,26);self.show(note)
        normals=[[1,1,1],[1,-1,0],[0,1,-1]]
        left=PlaneDiagram(normals,[0,0,0],center=(-3.45,-1.1,0),scale=.63,bound=2.0,point=[0,0,0])
        right=PlaneDiagram(normals,[3,0,0],center=(3.3,-1.1,0),scale=.63,bound=2.0,point=[1,1,1])
        self.add(left,right)
        labels=VGroup(math('AX=O',30,ACCENT).move_to([-3.45,.95,0]),math(r'AX=B,\ B\ne O',30,WARM).move_to([3.3,.95,0]));self.show(labels)
        for i in range(3):
            left.visible_planes=i+1;right.visible_planes=i+1
            l=left.shape_for_plane(i);r=right.shape_for_plane(i)
            self.play(FadeIn(l),FadeIn(r),run_time=.65)
            self.remove(l,r);left.redraw();right.redraw()
        left.reveal_solution(self);right.reveal_solution(self)
        self.hold('TYPE_planes_compare')
        self.play(UpdateFromAlphaFunc(left,lambda m,a:(setattr(left,'azimuth',-42+14*a),left.redraw())),
            UpdateFromAlphaFunc(right,lambda m,a:(setattr(right,'azimuth',-42+14*a),right.redraw())),run_time=1.6)
        self.hold('TYPE_planes_orbit')

    def application_one(self):
        self.page('تطبيق 1')
        prompt=self.text(wt(92),1.55,28);self.show(prompt)
        system=self.system(APPLICATION_A,APPLICATION_B,variables=[rf'x_{i}' for i in range(1,5)],size=34).move_to([0,-.25,0])
        self.show(system);self.hold('APP01_question');self.countdown(center=(0,-2.5,0))
        reference=system.copy().scale(.62).move_to([0,1.15,0])
        self.play(FadeOut(prompt),Transform(system,reference),run_time=.65)
        self.solution_heading(.05)
        # Build AX=B by extracting the same four coefficient columns.
        a=matrix(APPLICATION_A,size=29,h_buff=.28,v_buff=.26)
        x=matrix([[rf'x_{i}'] for i in range(1,5)],size=29,v_buff=.22)
        b=matrix([[v] for v in APPLICATION_B],size=29,v_buff=.26);eq=math('=',31)
        product=VGroup(a,x,eq,b).arrange(RIGHT,buff=.36).move_to([0,-1.7,0]);self.fit_width(product,11.7)
        self.reveal_coefficients(system,a,'APP01_coefficients',include_rhs=False)
        self.show(x);self.play(Create(b.brackets),*[TransformFromCopy(system.rhs[i],b.cell(i,0)) for i in range(3)],FadeIn(eq),run_time=.75)
        self.remove(*b.get_family());self.add(b);self.hold('APP01_matrix_form')
        self.clean(keep=(self.header,self.heading,system))
        target=augmented_matrix([r+[v] for r,v in zip(APPLICATION_A,APPLICATION_B)],size=35,h_buff=.38,v_buff=.30).move_to([0,-1.4,0])
        self.reveal_coefficients(system,target,'APP01_augmented')
        label=math(r'[A\mid B]=',29).next_to(target,LEFT,buff=.35);self.show(label)
        summary=self.text(wt(97),-3.0,28);self.show(summary);self.hold('APP01_type')

    def equivalent_systems(self):
        self.page('المنظومات المتكافئة')
        self.show(self.text(wt(100),1.55,28));self.hold('EQ_definition')
        source=self.system(EQUIVALENT_A,EQUIVALENT_B,size=29,labels=True)
        self.fit_width(source,4.95);source.move_to([-3.65,-.65,0]);self.show(source);self.hold('EQ_source')
        work=source.copy().move_to([3.65,-.65,0])
        arrows=VGroup(*[self.operation_arrow(tex,-.85,.95,-.2-i*.85) for i,tex in enumerate([r'L_2\to L_2-3L_1',r'L_3\to L_3-2L_1'])])
        self.show(arrows,time=.3);self.play(TransformFromCopy(source,work),run_time=.75);self.hold('EQ_copied')
        states,ops=row_operation_states([r+[v] for r,v in zip(EQUIVALENT_A,EQUIVALENT_B)],[add(2,1,-3),add(3,1,-2)])
        factor=source.height/self.system(EQUIVALENT_A,EQUIVALENT_B,size=29,labels=True).height
        for k,(row,mult) in enumerate([(1,3),(2,2)]):
            self.begin_operation(arrows[k])
            guides=VGroup(SurroundingRectangle(work.equations[0],buff=.09,color=ACCENT,stroke_width=1.5),
                SurroundingRectangle(work.equations[row],buff=.09,color=WARM,stroke_width=1.5))
            self.play(Create(guides),run_time=.3)
            panel_formula=math(rf'{mult}L_1:\quad '+str(2*mult)+'x+'+str(3*mult)+'y+'+str(mult)+'z='+str(11*mult),28)
            panel_formula.move_to([0,-3.15,0]);panel=self.calculation_panel(panel_formula,min_width=6.5,padding=(.4,.23))
            self.play(TransformFromCopy(work.equations[0],panel_formula),Create(panel),run_time=.65);self.hold(f'EQ_step_{k+1}_multiple')
            values=states[k+1];target=self.system([r[:-1] for r in values],[r[-1] for r in values],size=29,labels=True).scale(factor).move_to(work)
            self.play(Transform(work,target),FadeOut(panel_formula),FadeOut(panel),FadeOut(guides),run_time=.85)
            self.end_operation(arrows[k]);self.hold(f'EQ_result_{k+1}')
        self.hold('EQ_same_solutions')
        self.back_substitute([[2,3,1],[0,-2,0],[0,0,1]],[11,-4,3],
            [(2,'z=3','z=3'),(1,r'-2y=-4\ \Longrightarrow\ y=2','y=2'),(0,r'2x+3(2)+3=11\ \Longrightarrow\ x=1','x=1')],
            [1,2,3],'EQ_back')

    def equivalent_rows(self):
        self.page('من عمليات المعادلات إلى عمليات الصفوف')
        self.show(self.text(wt(105),1.47,27));self.hold('EQM_bridge')
        self.clean(keep=(self.header,self.heading))
        result,_,_=self.reduction_run([r+[v] for r,v in zip(EQUIVALENT_A,EQUIVALENT_B)],
            [add(2,1,-3),add(3,1,-2)],'E00',groups=[2],result_name=r'\operatorname{REF}([A\mid B])',initial_name=r'[A\mid B]')
        conclusion=self.text('كل عملية على صفّ المصفوفة الموسعة تقابل عملية على معادلة المنظومة.',-2.9,26)
        self.show(conclusion);self.hold('EQM_equivalence')

    def method_chain(self,reduced,y=-.65):
        a=augmented_matrix([[r'a_{11}',r'a_{12}',r'a_{13}',r'b_1'],[r'a_{21}',r'a_{22}',r'a_{23}',r'b_2'],[r'a_{31}',r'a_{32}',r'a_{33}',r'b_3']],size=27,h_buff=.24,v_buff=.25)
        vals=([[1,0,0,'*'],[0,1,0,'*'],[0,0,1,'*']] if reduced else [[r'c_1','*','*','*'],[0,r'c_2','*','*'],[0,0,r'c_3','*']])
        end=augmented_matrix(vals,size=29,h_buff=.26,v_buff=.25)
        x=matrix([[r'x_1'],[r'x_2'],[r'x_3']],size=32,v_buff=.3)
        a.move_to([-4.8,y,0]);end.move_to([.45,y,0]);x.move_to([5.05,y,0])
        self.show(a);self.show(math(r'[A\mid B]',26).next_to(a,DOWN,buff=.28))
        arrow1=Arrow(a.get_right()+RIGHT*.17,end.get_left()-RIGHT*.17,color=WHITE,buff=0,stroke_width=1.4,max_tip_length_to_length_ratio=.12)
        lab=ar('عمليات صف أولية',22).next_to(arrow1,UP,buff=.18)
        self.play(GrowArrow(arrow1),FadeIn(lab),run_time=.45)
        self.play(TransformFromCopy(a,end),run_time=.8)
        self.show(math(r'\operatorname{'+('RREF' if reduced else 'REF')+r'}([A\mid B])',25).next_to(end,DOWN,buff=.28))
        self.hold('METHOD_'+('jordan' if reduced else 'gauss')+'_form')
        arrow2=Arrow(end.get_right()+RIGHT*.2,x.get_left()-RIGHT*.2,buff=0,color=WHITE,stroke_width=1.4,max_tip_length_to_length_ratio=.12)
        text=ar('قراءة الحل مباشرة' if reduced else 'التعويض العكسي',22).next_to(arrow2,UP,buff=.18)
        self.play(GrowArrow(arrow2),FadeIn(text),run_time=.45)
        self.play(TransformFromCopy(end,x),run_time=.7);self.show(math('X',28,ACCENT).next_to(x,DOWN,buff=.28))
        self.show(ar('المخطط يوضح حالة الحل الوحيد.',25,MUTED).move_to([0,-3.2,0]))
        self.hold('METHOD_'+('jordan' if reduced else 'gauss')+'_solution')

    def solution_methods(self):
        self.page('حل المنظومة باختزال المصفوفة الموسعة')
        self.show(self.text(wt(110),1.48,27));self.hold('METHOD_bridge')
        g=ar('حذف جاوس',32,ACCENT,WEIGHT_BOLD).move_to([-3.0,-.1,0])
        j=ar('حذف جاوس–جوردن',32,WARM,WEIGHT_BOLD).move_to([3.0,-.1,0]);self.show(g,j)
        f1=math(r'\operatorname{REF}([A\mid B])',32).move_to([-3.,-1.15,0])
        f2=math(r'\operatorname{RREF}([A\mid B])',32).move_to([3.,-1.15,0]);self.show(f1,f2)
        a1=ar('ثم التعويض العكسي',28).move_to([-3.,-2.15,0]);a2=ar('ثم قراءة الحل مباشرة',28).move_to([3.,-2.15,0]);self.show(a1,a2)
        self.hold('METHOD_compare')

    def gauss_method(self):
        self.page('حل المنظومة بحذف جاوس')
        self.show(self.text(wt(116),1.45,28));self.hold('GAUSS_definition')
        self.method_chain(False)

    def example_two(self):
        self.page('مثال 2 — حل المنظومة بحذف جاوس')
        unsorted=math(r'\left\{\begin{aligned}y+x+2z&=9\\2x-3z+4y&=1\\3x+6y-5z&=0\end{aligned}\right.',36).move_to([0,-.2,0])
        self.show(unsorted);self.hold('E02_unsorted')
        note=self.text(wt(123),1.55,28);self.show(note)
        system=self.system([r[:-1] for r in GAUSS],[r[-1] for r in GAUSS],size=36).move_to(unsorted)
        self.play(ReplacementTransform(unsorted,system),run_time=.9);self.hold('E02_ordered')
        self.clean(keep=(self.header,self.heading))
        note=self.text(wt(125),1.60,27);self.show(note)
        self.hold('E02_matrix_instruction');self.play(FadeOut(note),run_time=.25)
        result,_,_=self.reduction_run(GAUSS,GAUSS_OPS,'E02',groups=[2,1,1],
            explanations={2:'نضاعف الصف الثالث لتسهيل تصفير الحد الثاني دون إدخال كسور.'},
            initial_name=r'[A\mid B]',result_name=r'\operatorname{REF}([A\mid B])')
        self.back_substitute([r[:-1] for r in REF],[r[-1] for r in REF],
            [(2,r'-z=-3\ \Longrightarrow\ z=3','z=3'),(1,r'2y-7(3)=-17\ \Longrightarrow\ y=2','y=2'),
             (0,r'x+2+2(3)=9\ \Longrightarrow\ x=1','x=1')],[1,2,3],'E02_back')

    def jordan_method(self):
        self.page('حل المنظومة بحذف جاوس–جوردن')
        self.show(self.text(wt(136),1.45,28));self.hold('JORDAN_definition')
        self.method_chain(True)

    def example_three(self):
        self.page('مثال 3 — حل المنظومة بحذف جاوس–جوردن')
        system=self.system([r[:-1] for r in GAUSS],[r[-1] for r in GAUSS],size=35).move_to([0,-.2,0]);self.show(system);self.hold('E03_question')
        self.clean(keep=(self.header,self.heading))
        note=self.text(wt(141),1.57,27);self.show(note)
        self.hold('E03_from_ref');self.play(FadeOut(note),run_time=.25)
        result,_,_=self.reduction_run(REF,JORDAN_OPS,'E03',groups=[1,2,1,1],initial_name=r'\operatorname{REF}([A\mid B])',result_name=r'\operatorname{RREF}([A\mid B])')
        self.read_reduced_solution(result,[1,2,3],'E03')

    def exercises(self):
        self.clean(keep=(self.header,));self.play(self.header.animate.shift(UP*.42).set_opacity(0),run_time=.35)
        intro=ar('تمارين متنوعة',46,WHITE,WEIGHT_BOLD).move_to([0,.2,0]);self.show(intro)
        target=ar('تمارين متنوعة',32,ACCENT,WEIGHT_BOLD).to_edge(RIGHT,buff=.68).set_y(3.12)
        self.play(Transform(intro,target),run_time=.6);self.heading=intro;self.board_mode=True
        q=self.manual_exercise_header(1,'أوجد حل المنظومة بطريقتي حذف جاوس وحذف جاوس–جوردن:')
        system=math(r'\left\{\begin{aligned}2x+3y-5z&=1\\x-y+3z&=0\\3x+4z&=-1\end{aligned}\right.',31)
        system.next_to(q,DOWN,buff=.28).to_edge(LEFT,buff=1.6)
        self.show(system);self.hold('EX01_question')
        q=self.manual_exercise_header(2,'أوجد قيمة x باستخدام عمليات الصف الأولية:')
        system=math(r'\left\{\begin{aligned}-x+2y+3z&=-1\\-2x+y+4z&=-5\\x-3y+2z&=0\end{aligned}\right.',31)
        system.next_to(q,DOWN,buff=.28).to_edge(LEFT,buff=1.6)
        self.show(system);self.hold('EX02_question')

    def homework(self):
        if getattr(self,'board_mode',False):
            self.clean(keep=(self.header,));self.header.shift(DOWN*.42).set_opacity(1);self.board_mode=False;self.heading=None
        self.page('الواجب المنزلي — واجب 1')
        q=self.question_under_heading('أوجد حل المنظومة الآتية:',28);self.show(q)
        system=math(r'\left\{\begin{aligned}2x_1-x_2+x_3+2x_4&=3\\-x_1+x_2+2x_3+x_4&=-2\\x_1+x_2-x_3-x_4&=-2\\x_1+2x_3+x_4&=3\end{aligned}\right.',31)
        system.next_to(q,DOWN,buff=.38).to_edge(LEFT,buff=1.2);self.show(system);self.hold('HW01_question')
        self.page('الواجب المنزلي — واجب 2',related=True)
        q=self.question_under_heading('حل المنظومة التي تمثلها المصفوفة الموسعة الآتية باستخدام حذف جاوس–جوردن:',26);self.show(q)
        a=augmented_matrix(aug(179),size=33,h_buff=.35,v_buff=.26)
        a.next_to(q,DOWN,buff=.4).to_edge(LEFT,buff=1.7)
        label=math(r'[A\mid B]=',29).next_to(a,LEFT,buff=.25)
        self.show(a,label);self.hold('HW02_question')
