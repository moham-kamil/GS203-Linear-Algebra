"""GS203 3-1 V4: final finishing changes on the approved V3.

Word remains the numerical authority. No V2 layouts or V2 implementation are used.
Render: manim -qh --fps 60 lecture_3_1.py LinearSystemsLecture
"""
from lecture_3_1_v1 import *
from lecture_3_1_v1 import LinearSystemsLecture as ApprovedV1
from lecture_framework.systems_teaching import SystemsTeachingMixin,white_augmented_matrix
from lecture_framework.coordinate_diagrams import CoordinatePlanes
from lecture_framework.visual_system import BG,place_back_to_back,start_from_center
augmented_matrix=white_augmented_matrix
APP_ORDERS=[[2,0,3,1],[1,3,0,2],[3,1,2,0]]
E02_ORDERS=[[1,0,2],[0,2,1],[0,1,2]]


class LinearSystemsLecture(SystemsTeachingMixin,ApprovedV1):
    TITLE_EN='System of Linear Equations'
    SECTIONS=[('Introduction','formal_intro'),('Linear equation','linear_equation'),
      ('Equation geometry','equation_geometry'),('Example 1','classification'),
      ('Linear system','linear_system'),('Solution','solution_concept'),
      ('Geometric interpretation','intersecting_lines'),('Matrix form','matrix_form'),
      ('Augmented matrix','augmented_definition'),('System types','system_types'),
      ('Homogeneous geometry','types_lines'),('Nonhomogeneous geometry','types_planes'),
      ('Application 1','application_one'),('Equivalent systems','equivalent_systems'),
      ('Equation to row operations','equivalent_rows'),('Solution methods','solution_methods'),
      ('Gaussian elimination','gauss_method'),('Example 2','example_two'),
      ('Gauss Jordan','jordan_method'),('Example 3','example_three'),
      ('Exercises','exercises'),('Homework','homework')]

    def header_template(self):
        chapter=ar(self.CHAPTER_AR,24*.72,MUTED).to_edge(RIGHT,buff=.45).set_y(3.42)
        title=ar(self.TITLE_AR,19.5,WHITE,WEIGHT_BOLD)
        dash=en('—',18,MUTED);lecture=ar(self.LECTURE_AR,27*.72,ACCENT)
        line=VGroup(title,dash,lecture).arrange(RIGHT,buff=.16).to_edge(RIGHT,buff=.45).set_y(3.08)
        course=ar('رياضة 3 | GS203',31*.55).to_edge(LEFT,buff=.45).set_y(3.42)
        instructor=ar(self.INSTRUCTOR_AR,29*.58,MUTED).to_edge(LEFT,buff=.45).set_y(3.08)
        divider=Line([-6.65,2.8,0],[6.65,2.8,0],color=MUTED,stroke_width=.9,stroke_opacity=.16)
        return VGroup(VGroup(course,instructor),VGroup(chapter,line),divider).set_z_index(20)

    def formal_intro(self):
        chapter=ar(self.CHAPTER_AR,24,MUTED).move_to([0,2.25,0])
        lar=ar(self.LECTURE_AR,27,ACCENT);len_=en(self.LECTURE_EN,25,ACCENT)
        tar,ten=self.bilingual_title_lines(['منظومة','المعادلات الخطية'],['System of','Linear Equations'])
        for t in [tar,ten]:self.fit_width(t,6.05);t.scale(.85)
        course=ar('رياضة 3 | GS203',31).move_to([0,-1.65,0]);instructor=ar(self.INSTRUCTOR_AR,29,MUTED).move_to([0,-2.28,0])
        place_back_to_back(lar,len_,1.20,gap=.28);place_back_to_back(tar,ten,-.20,gap=.34)
        mobs=[lar,len_,tar,ten];targets=[m.get_center().copy() for m in mobs]
        seam=Line([0,-1.02,0],[0,1.65,0],color=MUTED,stroke_width=1,stroke_opacity=.16)
        self.show(chapter,time=.55)
        for m,side,y in [(lar,'ar',1.2),(len_,'en',1.2),(tar,'ar',-.2),(ten,'en',-.2)]:start_from_center(m,side,y)
        self.play(Create(seam),*[m.animate.move_to(t).set_opacity(1) for m,t in zip(mobs,targets)],run_time=.9)
        self.show(course,instructor,time=.6);self.stop('I01_intro')
        h=self.header_template()
        self.play(ReplacementTransform(tar,h[1][1][0]),ReplacementTransform(lar,h[1][1][2]),
                  ReplacementTransform(chapter,h[1][0]),ReplacementTransform(course,h[0][0]),ReplacementTransform(instructor,h[0][1]),
                  FadeOut(len_),FadeOut(ten),FadeOut(seam),FadeIn(h[1][1][1]),Create(h[2]),run_time=1.15)
        self.remove(*h.get_family());self.header=h;self.add(h);self.stop('I02_header')

    def linear_equation(self):
        self.page('المعادلة الخطية')
        definition=self.definition_text(wt(2));self.show(definition)
        f=math_parts('a_1','x_1','+','a_2','x_2',r'+\cdots+','a_n','x_n','=','b',font_size=45).move_to([0,.35,0])
        self.show(f);self.play(Create(self.box(f)),run_time=.35);self.hold('LE_general_form')
        items=[('المجاهيل (المتغيرات)',r'x_1,x_2,\ldots,x_n',VARIABLE,[f[k] for k in [1,4,7]],4.1),
               ('المعاملات',r'a_1,a_2,\ldots,a_n',COEFFICIENT,[f[k] for k in [0,3,6]],0),
               ('الحد المطلق','b',ACCENT,[f[9]],-4.1)]
        self.symbol_legend(f,items,'LE',y=-1.48,symbol_y=-2.25)

    def equation_geometry(self):
        self.page('المعادلة الخطية بيانيًا')
        heads=VGroup(ar('المعادلة الخطية في متغيرين',27,ACCENT,WEIGHT_BOLD).move_to([3.25,1.64,0]),
                     ar('معادلة خطية في ثلاثة متغيرات',27,ACCENT,WEIGHT_BOLD).move_to([-3.25,1.64,0]))
        for h in heads:self.fit_width(h,6.0)
        f2=math(r'a_1x+a_2y=b',35).move_to([3.25,.94,0]);f3=math(r'a_1x+a_2y+a_3z=b',35).move_to([-3.25,.94,0])
        self.show(heads,f2,f3)
        axes,labels=self.axes2([-2,2,1],[-3,3,1],4.4,3.35,(3.2,-1.48,0));self.play(Create(axes),FadeIn(labels),run_time=.6)
        value=ValueTracker(0)
        def shape():return axes.plot(lambda x:2.4*x+value.get_value(),x_range=[-1.05,1.05],color=ACCENT,stroke_width=3.2)
        line=shape();self.play(Create(line),run_time=.75);self.hold('GEO_line')
        line.add_updater(lambda m:m.become(shape()))
        self.play(value.animate.set_value(.42),run_time=.7);self.play(value.animate.set_value(-.42),run_time=.8)
        self.play(value.animate.set_value(0),run_time=.7);line.clear_updaters();self.hold('GEO_line_motion')
        view=CoordinatePlanes([[0,0,1]],[0],axes=True,short_negative_z=True).fit_frame((-6.3,-.35,-3.32,.36),orbit=10)
        self.add(view);view.reveal_plane(self,0);self.hold('GEO_plane')
        self.hold('GEO_plane_orbit')

    def classification(self):
        self.page('مثال 1 — التمييز بين المعادلات الخطية وغير الخطية')
        right=ar('معادلات خطية',28,ACCENT,WEIGHT_BOLD).move_to([3.3,1.44,0])
        left=ar('معادلات غير خطية',28,ACCENT,WEIGHT_BOLD).move_to([-3.35,1.44,0])
        rbox=self.box(right);lbox=self.box(left)
        linear=VGroup(*[math(wm(p),28 if k<6 else 25).move_to([3.3,.67-k*.57,0]) for k,p in enumerate([28,29,30,31,32,33,34])])
        nonlinear=VGroup(*[math(wm(p),28).move_to([-3.35,.67-k*.57,0]) for k,p in enumerate([20,21,22,23,24,25])])
        for f in list(linear)+list(nonlinear):self.fit_width(f,5.85)
        self.show(right,rbox,linear);self.hold('CLASS_linear_all')
        self.show(left,lbox,nonlinear);self.hold('CLASS_all')

    def linear_system(self):
        self.page('منظومة المعادلات الخطية')
        definition=self.definition_text(wt(39));self.show(definition)
        s=SymbolicSystem(35).move_to([0,.02,0]);self.show(s);self.hold('SYS_general')
        items=[('المجاهيل (المتغيرات)',r'x_1,\ldots,x_n',VARIABLE,[x for row in s.variables for x in row],4.1),
               ('المعاملات',r'a_{ij}',COEFFICIENT,[x for row in s.coeffs for x in row],0),
               ('الحدود المطلقة',r'b_1,\ldots,b_m',ACCENT,list(s.rhs),-4.1)]
        self.symbol_legend(s,items,'SYS',y=-2.04,symbol_y=-2.78)

    def solution_concept(self):
        self.page('حل منظومة المعادلات الخطية')
        definition=self.definition_text(wt(47));self.show(definition);self.hold('SOL_definition')
        system=self.system(SIMPLE_A,SIMPLE_B,size=37).move_to([-4.8,-.22,0]);self.show(system);self.hold('SOL_example')
        sum_arrow=Arrow([-3.26,-.20,0],[-1.55,-.20,0],buff=0,color=WHITE,stroke_width=1.4,max_tip_length_to_length_ratio=.08)
        sum_label=ar('بجمع المعادلتين',22).next_to(sum_arrow,UP,buff=.16)
        self.play(GrowArrow(sum_arrow),FadeIn(sum_label),run_time=.4)
        e1=math_parts('x','+y','=','5',font_size=35).move_to([-.15,.08,0])
        e2=math_parts('x','-y','=','1',font_size=35).move_to([-.15,-.57,0])
        self.play(TransformFromCopy(system.equations[0],e1),TransformFromCopy(system.equations[1],e2),run_time=.8)
        plus=math('+',30).next_to(e2,LEFT,buff=.16);rule=Line([-1.25,-.99,0],[.92,-.99,0],color=WHITE,stroke_width=1)
        self.show(plus);self.play(Create(rule),run_time=.25)
        cancellations=VGroup(*[Line(t.get_corner(DL),t.get_corner(UR),color=WARM,stroke_width=1.6) for t in [e1[1],e2[1]]])
        self.play(Create(cancellations),run_time=.35)
        total=math_parts('2x','=','6',font_size=35).move_to([-.15,-1.40,0])
        self.play(TransformFromCopy(VGroup(e1[0],e2[0]),total[0]),FadeIn(total[1]),TransformFromCopy(VGroup(e1[3],e2[3]),total[2]),run_time=.75);self.hold('SOL_add')
        x3=math(r'\Longrightarrow\ x=3',35).next_to(total,RIGHT,buff=.25);self.show(x3);self.hold('SOL_x')
        sub_arrow=Arrow([1.62,-.18,0],[3.08,-.18,0],buff=0,color=WHITE,stroke_width=1.4,max_tip_length_to_length_ratio=.09)
        sub_label=ar('بالتعويض في إحدى المعادلتين',21).next_to(sub_arrow,UP,buff=.18)
        self.fit_width(sub_label,3.3);self.play(GrowArrow(sub_arrow),FadeIn(sub_label),run_time=.4)
        sub0=math('x+y=5',35).move_to([4.52,-.20,0]);self.play(TransformFromCopy(system.equations[0],sub0),run_time=.65)
        sub1=math('3+y=5',35).move_to([4.52,-.88,0]);self.play(TransformFromCopy(sub0,sub1),run_time=.65);self.hold('SOL_substitute')
        sub2=math('y=5-3=2',35).move_to([4.52,-1.55,0]);self.show(sub2);self.hold('SOL_y_arithmetic')
        answer=math('(x,y)=(3,2)',36).move_to([-2.45,-2.84,0]);solset=math(r'S=\{(3,2)\}',36).move_to([2.45,-2.84,0])
        al=ar('حل المنظومة',25).next_to(answer,UP,buff=.20);sl=ar('مجموعة الحل',25).next_to(solset,UP,buff=.20)
        self.show(al,answer);ab=self.result_box(answer);self.play(Create(ab),run_time=.3)
        self.show(sl,solset);sb=self.result_box(solset);self.play(Create(sb),run_time=.3);self.hold('SOL_ordered_pair_and_set')
        calculations=[sum_arrow,sum_label,e1,e2,plus,rule,cancellations,total,x3,sub_arrow,sub_label,sub0,sub1,sub2]
        self.play(*[FadeOut(m) for m in calculations],system.animate.shift(RIGHT*1.55),run_time=.65)
        work=system.copy().shift(RIGHT*6.5);self.play(TransformFromCopy(system,work),run_time=.7);self.hold('SOL_verification_copy')
        numeric=EquationSystem([[3,2],[3,-2]],[5,1],variables=['',''],size=37).move_to(work)
        for r in range(2):
            self.play(*[Transform(work.terms[r][c],numeric.terms[r][c]) for c in range(2)],run_time=.75)
            self.hold(f'SOL_verify_substitution_{r+1}')
            lhs=math(str([5,1][r]),37,VARIABLE).next_to(work.equal_signs[r],LEFT,buff=.17)
            self.play(Transform(work.terms[r][0],lhs),work.terms[r][1].animate.set_opacity(0),run_time=.55)
            guide=self.box(work.equations[r],VARIABLE,buff=.11);self.play(Create(guide),run_time=.3)
            self.hold(f'SOL_verify_equation_{r+1}')
        self.hold('SOL_verify_both')

    def intersecting_lines(self):
        self.page('التفسير الهندسي لحل المنظومة')
        definition=self.definition_text(wt(56));self.show(definition);self.hold('INT_definition')
        axes,labels=self.axes2([-2,2,1],[-3,3,1],3.5,3.1,(-4.1,-1.55,0))
        self.play(Create(axes),FadeIn(labels),run_time=.55)
        a=axes.plot(lambda x:2.1*x,x_range=[-1.1,1.2],color=ACCENT,stroke_width=3.2)
        b=axes.plot(lambda x:-2.1*x+2.1,x_range=[-.35,1.5],color=WARM,stroke_width=3.2)
        self.play(Create(a),run_time=.7);self.play(Create(b),run_time=.7)
        p=axes.c2p(.5,1.05);point=self.point_annotation(p,offset=(1.10,.60,0))
        self.show(point);self.hold('INT_point_2d')
        view=CoordinatePlanes(axes=True).fit_frame((-1.30,6.30,-3.32,.30),orbit=8)
        self.add(view)
        for i in range(3):
            view.reveal_plane(self,i);view.inspect_new_plane(self,i)
        view.reveal_intersection(self,offset=(1.85,-1.05,0));self.hold('INT_point_3d')

    def matrix_form(self):
        self.page('التمثيل المصفوفي للمنظومة')
        definition=self.definition_text(wt(63));self.show(definition)
        source=SymbolicSystem(29).move_to([-3.45,-.45,0]);self.fit_width(source,5.75);self.show(source);self.hold('MAT_source_system')
        a,x,b=self.symbolic_matrices(27);equals=math('=',33)
        product=VGroup(a,x,equals,b).arrange(RIGHT,buff=.22).move_to([3.3,-.5,0]);self.fit_width(product,6.0)
        self.play(Create(a.brackets),run_time=.3)
        for rr,r in enumerate([0,1,3]):
            self.play(*[TransformFromCopy(source.coeffs[rr][cc],a.cell(r,c)) for cc,c in enumerate([0,1,3])],run_time=.7)
        self.show(VGroup(a.cell(0,2),a.cell(1,2),a.row(2),a.cell(3,2)),time=.25)
        self.remove(*a.get_family());self.add(a);ca=self.reveal_matrix_caption(a,'A');self.hold('MAT_coefficients')
        self.play(Create(x.brackets),*[TransformFromCopy(source.variables[0][k],x.cell(r,0)) for k,r in enumerate([0,1,3])],FadeIn(x.cell(2,0)),run_time=.75)
        self.remove(*x.get_family());self.add(x);cx=self.reveal_matrix_caption(x,'X');self.hold('MAT_unknowns')
        self.play(Create(b.brackets),*[TransformFromCopy(source.rhs[k],b.cell(r,0)) for k,r in enumerate([0,1,3])],FadeIn(b.cell(2,0)),FadeIn(equals),run_time=.75)
        self.remove(*b.get_family());self.add(b);cb=self.reveal_matrix_caption(b,'B');self.hold('MAT_constants')
        f=math_parts('A','X','=','B',font_size=42).move_to([0,-2.65,0])
        self.play(TransformFromCopy(ca[1],f[0]),TransformFromCopy(cx[1],f[1]),FadeIn(f[2]),TransformFromCopy(cb[1],f[3]),run_time=.65)
        fb=self.result_box(f);self.play(Create(fb),run_time=.35);self.hold('MAT_AX_B')
        na,nx,nb=self.symbolic_matrices(33)
        na.move_to([-3.8,-.62,0]);nx.move_to([.75,-.62,0]);nb.move_to([4.25,-.62,0])
        targets=[na,nx,nb];old=[a,x,b];caps=[ca,cx,cb]
        ncaps=[self.matrix_caption(m,name,28) for m,name in zip(targets,['A','X','B'])]
        self.play(FadeOut(source),FadeOut(definition),FadeOut(equals),
                  *[Transform(m,t) for m,t in zip(old,targets)],*[Transform(c,t) for c,t in zip(caps,ncaps)],run_time=.9)
        titles=VGroup(*[ar(label,26).move_to([m.get_x(),1.62,0]) for m,label in zip(targets,['مصفوفة المعاملات','متجه المجاهيل','متجه الحدود المطلقة'])])
        self.show(titles);self.hold('MAT_separate_names')
        for name,m,dim in zip(['A','X','B'],old,[r'm\times n',r'n\times1',r'm\times1']):
            d=math(dim,28).next_to(m,DOWN,buff=.25);self.show(d);self.hold('MAT_dimension_'+name)

    def augmented_definition(self):
        self.page('المصفوفة الموسعة')
        definition=self.definition_text(wt(71));self.show(definition);self.hold('AUG_definition')
        a,x,b=self.symbolic_matrices(31);a.move_to([-3.2,-1.35,0]);b.move_to([3.4,-1.35,0]);self.show(a,b)
        ca=self.reveal_matrix_caption(a,'A');cb=self.reveal_matrix_caption(b,'B');self.hold('AUG_separate')
        target,cap=self.merge_augmented(a,b,'AUG',center=(0,-1.35,0),size=31,captions=(ca,cb))
        dim=math(r'm\times(n+1)',31).next_to(target,DOWN,buff=.28);self.show(dim);self.hold('AUG_combined')
        cols=self.box(VGroup(*[target.col(c) for c in range(4)]),COEFFICIENT,buff=.09)
        last=self.box(target.col(4),ACCENT,buff=.1)
        self.play(Create(cols),Create(last),run_time=.5);self.hold('AUG_blocks')

    def system_types(self):
        self.page('أنواع منظومات المعادلات الخطية')
        self.show(self.definition_text(wt(74)));self.hold('TYPE_classification')
        left=SymbolicSystem(28,homogeneous=True).move_to([-3.3,-.95,0]);right=SymbolicSystem(28).move_to([3.35,-.95,0])
        h1=ar('المنظومة المتجانسة',28,ACCENT,WEIGHT_BOLD).move_to([-3.3,.60,0])
        h2=ar('المنظومة غير المتجانسة',28,WARM,WEIGHT_BOLD).move_to([3.35,.60,0])
        self.show(h1,left);self.play(*[x.animate.set_color(ACCENT) for x in left.rhs],run_time=.4)
        f1=math('AX=O',36,ACCENT).move_to([-3.3,-2.76,0]);self.show(f1);self.play(Create(self.box(f1,ACCENT)),run_time=.3);self.hold('TYPE_homogeneous')
        self.show(h2,right);self.play(*[x.animate.set_color(WARM) for x in right.rhs],run_time=.4)
        f2=math(r'AX=B,\quad B\ne O',35,WARM).move_to([3.35,-2.76,0]);self.show(f2);self.play(Create(self.box(f2,WARM)),run_time=.3);self.hold('TYPE_nonhomogeneous')

    def types_lines(self):
        self.page('التفسير الهندسي للمنظومة المتجانسة')
        note=self.definition_text('تمر جميع المستقيمات أو المستويات التي تمثل معادلاتها بنقطة الأصل.')
        self.show(note)
        axes,labels=self.axes2([-2,2,1],[-3,3,1],3.5,3.1,(-4.1,-1.55,0))
        self.play(Create(axes),FadeIn(labels),run_time=.55)
        shift=ValueTracker(0)
        l1=axes.plot(lambda x:1.8*x,x_range=[-1.4,1.4],color=ACCENT,stroke_width=3.2)
        def line_b():
            b=shift.get_value()
            return axes.plot(lambda x:-1.8*x+b,x_range=[max(-1.4,(b-2.6)/1.8),min(1.75,(b+2.6)/1.8)],color=WARM,stroke_width=3.2)
        l2=line_b();self.play(Create(l1),run_time=.65);self.play(Create(l2),run_time=.65)
        point=self.point_annotation(axes.c2p(0,0),offset=(1.10,.60,0));self.show(point)
        self.hold('TYPE_lines_origin')
        view=CoordinatePlanes(axes=True,origin=True).fit_frame((-1.30,6.30,-3.32,.30),orbit=8)
        self.add(view)
        for i in range(3):
            view.reveal_plane(self,i);view.inspect_new_plane(self,i)
        view.reveal_intersection(self,offset=(1.85,-1.05,0));self.hold('TYPE_planes_origin')
        # The same objects persist into the second page; nothing is rebuilt or teleported.
        self.type_geometry=(note,axes,labels,shift,l1,l2,line_b,point,view)

    def types_planes(self):
        if not hasattr(self,'type_geometry'):
            self.types_lines()
        note,axes,labels,shift,l1,l2,line_b,point,view=self.type_geometry
        self.play(FadeOut(note),FadeOut(self.heading),run_time=.3)
        self.remove(self.heading);self.heading=None
        self.title('التفسير الهندسي للمنظومة غير المتجانسة')
        note=self.definition_text('يوجد على الأقل مستقيم أو مستوى يمثل إحدى معادلاتها ولا يمر بنقطة الأصل.')
        self.show(note);self.hold('TYPE_nonhomogeneous_definition')
        l2.add_updater(lambda m:m.become(line_b()))
        point.add_updater(lambda m:m.become(self.point_annotation(axes.c2p(shift.get_value()/3.6,shift.get_value()/2),offset=(1.10,.60,0))))
        self.play(shift.animate.set_value(3.),run_time=2.0)
        l2.clear_updaters();point.clear_updaters();self.hold('TYPE_lines_shifted')
        # All three translated coordinate planes keep a unique common point.
        # Moving more than one avoids suggesting that every solution lies on an axis.
        view.move_offsets(self,[.45,.65,.8],time=2.1)
        self.hold('TYPE_planes_nonhomogeneous')

    def application_one(self):
        self.page('تطبيق 1')
        prompt=self.definition_text(wt(92));self.show(prompt)
        variables=[rf'x_{{{i}}}' for i in range(1,5)]
        system=EquationSystem(APPLICATION_A,APPLICATION_B,variables=variables,size=35,orders=APP_ORDERS).move_to([0,-.36,0]);self.fit_width(system,10.4)
        self.show(system);self.hold('APP01_question');self.countdown(center=(0,-2.65,0))
        self.play(FadeOut(prompt),system.animate.move_to([-3.55,-.33,0]),run_time=.65)
        solution=self.solution_heading(1.52);self.app_solution_heading=solution
        system=self.reorder_system(system,APPLICATION_A,APPLICATION_B,'APP01',variables=variables,size=35)
        a=matrix(APPLICATION_A,size=27,h_buff=.24,v_buff=.26)
        x=matrix([[v] for v in variables],size=27,v_buff=.22);b=matrix([[v] for v in APPLICATION_B],size=27,v_buff=.26);eq=math('=',30)
        product=VGroup(a,x,eq,b).arrange(RIGHT,buff=.23).move_to([3.30,-.62,0]);self.fit_width(product,5.95)
        self.reveal_coefficients(system,a,'APP01_coefficients',include_rhs=False)
        ca=self.reveal_matrix_caption(a,'A',size=25)
        self.play(Create(x.brackets),*[TransformFromCopy(system.terms[0][r],x.cell(r,0)) for r in range(4)],run_time=.75)
        self.remove(*x.get_family());self.add(x);cx=self.reveal_matrix_caption(x,'X',size=25)
        self.play(Create(b.brackets),*[TransformFromCopy(system.rhs[r],b.cell(r,0)) for r in range(3)],FadeIn(eq),run_time=.75)
        self.remove(*b.get_family());self.add(b);cb=self.reveal_matrix_caption(b,'B',size=25);self.hold('APP01_matrix_form')
        self.play(FadeOut(x),FadeOut(eq),FadeOut(cx),run_time=.45)
        target,cap=self.merge_augmented(a,b,'APP01',center=(3.30,-.62,0),size=32,captions=(ca,cb))
        self.show(self.text(wt(97),-2.95,28));self.hold('APP01_type')

    def equivalent_systems(self):
        self.page('المنظومات المتكافئة')
        definition=self.definition_text(wt(100));definition.shift(UP*.05);self.show(definition);self.hold('EQ_definition')
        source=EquationSystem(EQUIVALENT_A,EQUIVALENT_B,size=29,labels=True,show_zeros=True)
        self.fit_width(source,4.95);source.move_to([-3.65,-.60,0]);self.show(source);self.hold('EQ_source')
        work=source.copy().move_to([3.65,-.60,0])
        arrows=VGroup(*[self.operation_arrow(tex,-.85,.95,-.2-i*.85) for i,tex in enumerate([r'L_2\to L_2-3L_1',r'L_3\to L_3-2L_1'])])
        self.show(arrows,time=.3);self.play(TransformFromCopy(source,work),run_time=.75);self.hold('EQ_copied')
        states,ops=row_operation_states([r+[v] for r,v in zip(EQUIVALENT_A,EQUIVALENT_B)],[add(2,1,-3),add(3,1,-2)])
        factor=source.height/EquationSystem(EQUIVALENT_A,EQUIVALENT_B,size=29,labels=True,show_zeros=True).height
        for k,(row,mult) in enumerate([(1,3),(2,2)]):
            self.begin_operation(arrows[k])
            guides=VGroup(self.box(work.equations[0],ACCENT,buff=.09),self.box(work.equations[row],WARM,buff=.09))
            self.play(Create(guides),run_time=.3)
            panel_formula=math(rf'{mult}L_1:\quad '+str(2*mult)+'x+'+str(3*mult)+'y+'+str(mult)+'z='+str(11*mult),28).move_to([0,-3.03,0])
            panel=self.calculation_panel(panel_formula,min_width=6.5,padding=(.4,.23))
            self.play(TransformFromCopy(work.equations[0],panel_formula),Create(panel),run_time=.65);self.hold(f'EQ_step_{k+1}_multiple')
            values=states[k+1];target=EquationSystem([r[:-1] for r in values],[r[-1] for r in values],size=29,labels=True,show_zeros=True).scale(factor).move_to(work)
            self.play(Transform(work,target),FadeOut(panel_formula),FadeOut(panel),FadeOut(guides),run_time=.85)
            self.end_operation(arrows[k]);self.hold(f'EQ_result_{k+1}')
        # Numerical zeros remain explicit during elimination, then leave before substitution.
        zeros=VGroup(*[self.box(work.terms[r][c],ACCENT,buff=.07) for r,c in [(1,0),(2,0),(2,1)]])
        self.play(Create(zeros),run_time=.5);self.hold('EQ_zero_triangle')
        self.back_substitute([[2,3,1],[0,-2,0],[0,0,1]],[11,-4,3],
            [(2,'z=3','z=3'),(1,r'-2y=-4\ \Longrightarrow\ y=2','y=2'),(0,r'2x+3(2)+3=11\ \Longrightarrow\ x=1','x=1')],
            [1,2,3],'EQ_back',source_system=work,keep=(definition,))

    def equivalent_rows(self):
        self.clean(keep=(self.header,self.heading));self.title('من عمليات المعادلات إلى عمليات الصفوف')
        system=EquationSystem(EQUIVALENT_A,EQUIVALENT_B,size=32).move_to([0,.62,0]);self.show(system);self.hold('EQM_system')
        vals=[r+[v] for r,v in zip(EQUIVALENT_A,EQUIVALENT_B)]
        m,cap=self.system_to_augmented(system,vals,'EQM',center=(0,-2.16,0),size=31)
        self.reduction_from_prepared(m,cap,vals,[add(2,1,-3),add(3,1,-2)],'E00',groups=[2],
            result_name=r'\operatorname{REF}([A\mid B])',initial_name=r'[A\mid B]')

    def solution_methods(self):
        self.page('حل المنظومة باختزال المصفوفة الموسعة')
        definition=self.definition_text(wt(110));self.show(definition);self.hold('METHOD_bridge')
        g=ar('حذف جاوس',32,ACCENT,WEIGHT_BOLD).move_to([-3.,-.87,0])
        j=ar('حذف جاوس–جوردن',32,WARM,WEIGHT_BOLD).move_to([3.,-.87,0]);self.show(g,j)
        f1=math(r'\operatorname{REF}([A\mid B])',33).move_to([-3.,-1.98,0])
        f2=math(r'\operatorname{RREF}([A\mid B])',33).move_to([3.,-1.98,0]);self.show(f1,f2)
        self.play(Create(self.box(f1,ACCENT)),Create(self.box(f2,WARM)),run_time=.4);self.hold('METHOD_compare')

    def gauss_method(self):
        self.page('حل المنظومة بحذف جاوس')
        self.show(self.definition_text(wt(116)));self.hold('GAUSS_definition');self.method_chain(False)

    def example_two(self):
        self.page('مثال 2 — حل المنظومة بحذف جاوس')
        coeff=[r[:-1] for r in GAUSS];rhs=[r[-1] for r in GAUSS]
        system=EquationSystem(coeff,rhs,size=36,orders=E02_ORDERS).move_to([0,-.2,0]);self.show(system);self.hold('E02_unsorted')
        system=self.reorder_system(system,coeff,rhs,'E02',size=36);self.hold('E02_ordered')
        self.play(system.animate.move_to([-3.4,-.28,0]),run_time=.65)
        m,cap=self.system_to_augmented(system,GAUSS,'E02',center=(3.25,-.28,0),size=34)
        result,_,_=self.reduction_from_prepared(m,cap,GAUSS,GAUSS_OPS,'E02',groups=[2,1,1],
            explanations={2:'نضاعف الصف الثالث لتسهيل تصفير الحد الثاني دون إدخال كسور.'},
            initial_name=r'[A\mid B]',result_name=r'\operatorname{REF}([A\mid B])')
        self.back_substitute([r[:-1] for r in REF],[r[-1] for r in REF],
            [(2,r'-z=-3\ \Longrightarrow\ z=3','z=3'),(1,r'2y-7(3)=-17\ \Longrightarrow\ y=2','y=2'),
             (0,r'x+2+2(3)=9\ \Longrightarrow\ x=1','x=1')],[1,2,3],'E02_back',source_matrix=result)

    def jordan_method(self):
        self.page('حل المنظومة بحذف جاوس–جوردن')
        self.show(self.definition_text(wt(136)));self.hold('JORDAN_definition');self.method_chain(True)

    def example_three(self):
        self.page('مثال 3 — حل المنظومة بحذف جاوس–جوردن')
        coeff=[r[:-1] for r in GAUSS];rhs=[r[-1] for r in GAUSS]
        system=EquationSystem(coeff,rhs,size=35).move_to([0,-.2,0]);self.show(system);self.hold('E03_question')
        self.alignment_guides(system,'E03')
        self.play(system.animate.move_to([-3.4,-.28,0]),run_time=.65)
        original,cap=self.system_to_augmented(system,GAUSS,'E03',center=(3.25,-.28,0),size=34)
        self.clean(keep=(self.header,self.heading))
        note=self.definition_text(wt(141));self.show(note)
        m=augmented_matrix(REF,size=35,h_buff=.35,v_buff=.29).move_to([0,-.65,0]);self.show(m)
        cap=self.reveal_matrix_caption(m,r'\operatorname{REF}([A\mid B])');self.hold('E03_from_ref')
        result,_,_=self.reduction_from_prepared(m,cap,REF,JORDAN_OPS,'E03',groups=[1,2,1,1],
            initial_name=r'\operatorname{REF}([A\mid B])',result_name=r'\operatorname{RREF}([A\mid B])')
        self.read_reduced_solution(result,[1,2,3],'E03')

    def homework(self):
        self.clean(keep=(self.header,))
        if getattr(self,'board_mode',False):self.play(self.header.animate.shift(DOWN*.42).set_opacity(1),run_time=.4)
        self.board_mode=False;self.heading=None
        self.page('الواجب المنزلي — واجب 1')
        q=self.question_under_heading('أوجد حل المنظومة الآتية:',29);self.show(q)
        system=math(r'\left\{\begin{aligned}2x_1-x_2+x_3+2x_4&=3\\-x_1+x_2+2x_3+x_4&=-2\\x_1+x_2-x_3-x_4&=-2\\x_1+2x_3+x_4&=3\end{aligned}\right.',33).move_to([0,-.2,0])
        self.show(system);self.hold('HW01_question')
        self.page('الواجب المنزلي — واجب 2',related=True)
        q=self.question_under_heading('حل المنظومة التي تمثلها المصفوفة الموسعة الآتية باستخدام حذف جاوس–جوردن:',29);self.show(q)
        m=augmented_matrix(aug(179),size=35,h_buff=.36,v_buff=.28).move_to([0,-.5,0]);self.show(m)
        self.reveal_matrix_caption(m,r'[A\mid B]',size=29);self.hold('HW02_question')
