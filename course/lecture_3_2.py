"""GS203 3-2 — Types of solutions, based on the supplied Word sheet.
Render review: manim -qm --fps 30 lecture_3_2.py SolutionTypesLecture
"""
import os,json
from pathlib import Path
import numpy as np
from manim import *
from lecture_framework.visual_system import ar,en,math,math_parts,rtl_text_box,ACCENT,MUTED,WARM,VARIABLE,DELETE,WEIGHT_BOLD
from lecture_framework.systems_teaching import SystemsTeachingLectureBase,white_augmented_matrix
from lecture_framework.linear_systems import EquationSystem
from lecture_framework.coordinate_diagrams import CoordinatePlanes
from lecture_framework.solution_geometry import SolutionPlaneFamily,parallel_to_pairwise_normal
from lecture_framework.solution_sets import SolutionSetTeachingMixin
from lecture_framework.reduction import row_operation_states
from lecture_framework.theoretical_test import theory_question
from lecture_framework.matrix_components import matrix

ROOT=Path(__file__).resolve().parent
PAPER=json.loads((ROOT/'source_sheets/Lecture_3_2_content.json').read_text())
def wt(i):return PAPER[str(i)]['text'].strip()
def aug(i,a=0,b=1):
    m=PAPER[str(i)]['matrices'];return [r+[v[0]] for r,v in zip(m[a],m[b])]
def add(i,j,q):return ('add',i-1,j-1,str(q))
def scale(i,q):return ('scale',i-1,i-1,str(q))
def swap(i,j):return ('swap',i-1,j-1,'1')

EX1=aug(41);EX1_OPS=[add(2,1,-2),add(3,1,-3),add(3,2,-1),add(1,2,2),scale(2,-1)]
APP1=aug(54);APP1_OPS=[add(2,1,-1),add(3,1,-1),add(3,2,-2),add(1,3,-1),add(2,3,-1)]
EX3=aug(78);EX3_OPS=[add(2,1,-2),add(3,1,-4),add(3,2,-1)]
APP3=aug(89);APP3_OPS=[swap(1,2),add(3,1,-2),add(3,2,-3)]
EX4=aug(113);EX4_OPS=[add(2,1,-2),add(1,2,1)]
ONE_FREE=[[1,2,0,5],[0,0,1,3],[0,0,0,0]]
UNIQUE=[[1,0,0,2],[0,1,0,3],[0,0,1,4]]
INCONSISTENT=[[1,0,0,0],[0,1,0,0],[0,0,0,1]]

class SolutionTypesLecture(SolutionSetTeachingMixin,SystemsTeachingLectureBase):
    CHAPTER_AR='الباب الثالث — منظومات المعادلات الخطية'
    LECTURE_AR='المحاضرة \u200e3-2\u200e';LECTURE_EN='Lecture 3-2'
    TITLE_AR='أنواع حلول المنظومات الخطية';TITLE_EN='Types of Solutions for Linear Systems'
    TITLE_AR_LINES=['أنواع حلول','المنظومات الخطية']
    TITLE_EN_LINES=['Types of Solutions','for Linear Systems']
    SECTIONS=[('Introduction','formal_intro'),('Basic and free variables','variables'),
      ('Possible solution cases','overview'),('Unique solution','unique'),('Infinitely many solutions','infinite'),
      ('No solution','inconsistent'),('Example 1','example_one'),('Application 1','application_one'),
      ('Example 2','example_two'),('Application 2','application_two'),('Example 3','example_three'),
      ('Application 3','application_three'),('Homogeneous solutions','homogeneous'),('Example 4','example_four'),
      ('Exercises','exercises'),('Theoretical test','theory'),('Homework','homework')]

    def construct(self):
        selected=os.getenv('LECTURE_SECTION')
        if selected and selected!='formal_intro':self.header=self.header_template();self.add(self.header)
        for title,method in self.SECTIONS:
            if selected and selected!=method:continue
            self.next_section(title);getattr(self,method)()

    def page(self,*args,**kwargs):
        self.persistent_solution=None
        return super().page(*args,**kwargs)

    def clean(self,keep=()):
        solution=getattr(self,'persistent_solution',None)
        if solution is not None:keep=(*keep,solution)
        return super().clean(keep=keep)

    def begin_solution(self):
        group=self.solution_heading(1.52)
        self.remove(*group.get_family());self.add(group)
        self.persistent_solution=group

    def hold(self,stage):
        super().hold(stage)
        marker=getattr(self,'persistent_solution',None)
        if self.qa_dir and marker is not None:
            family={id(x) for root in self.mobjects for x in root.get_family()}
            visible=all(id(x) in family for x in marker.get_family())
            assert visible,('Solution heading disappeared',stage)
            records=getattr(self,'solution_heading_audit',[]);records.append({'stage':stage,'visible':visible})
            self.solution_heading_audit=records
            (Path(self.qa_dir)/'solution_heading_audit.json').write_text(json.dumps(records,indent=2))

    def axes2(self,center):
        axes=Axes(x_range=[-2,2,1],y_range=[-3,3,1],x_length=3.5,y_length=3.1,
            axis_config={'color':MUTED,'stroke_width':1.1,'include_tip':True,'tip_width':.12,'tip_height':.12}).move_to(center)
        labels=VGroup(math('x',23,MUTED).next_to(axes.x_axis,RIGHT,buff=.08),math('y',23,MUTED).next_to(axes.y_axis,UP,buff=.08),
                      math('O',19,MUTED).next_to(axes.c2p(0,0),DL,buff=.08))
        return axes,labels

    def column_headers(self,m,variables):
        headers=VGroup(*[math(v,24).move_to([m.cell(0,c).get_x(),m.get_top()[1]+.25,0]) for c,v in enumerate(variables+['B'])])
        return headers

    def named_headers(self,m,variables,name=r'\operatorname{RREF}([A\mid B])'):
        headers=self.column_headers(m,variables)
        brace=Brace(VGroup(m.brackets,headers),UP,buff=.09,color=MUTED)
        caption=VGroup(brace,math(name,24).next_to(brace,UP,buff=.07))
        caption.is_matrix_caption=True;caption.caption_name=name
        self.show(headers);self.play(GrowFromCenter(brace),FadeIn(caption[1]),run_time=.4)
        self.remove(*caption.get_family());self.add(caption)
        return headers,caption

    def variable_legend(self,m,headers,variables,pivots,prefix,*,side=False):
        frees=[c for c in range(len(variables)) if c not in pivots]
        for label,cols,color,y,x in [('المتغيرات الأساسية',pivots,ACCENT,-2.35,-3.65),('المتغيرات الحرة',frees,WARM,-3.10,-3.65)]:
            if not cols:continue
            boxes=VGroup(*[self.box(m.col(c),color,buff=.07) for c in cols])
            self.play(Create(boxes),*[headers[c].animate.set_color(color) for c in cols],run_time=.4)
            tex=','.join(variables[c] for c in cols)
            symbols=math(tex,31,color)
            text=ar(label,24,color)
            if side:
                x=4.75 if color==ACCENT else -4.75
                text.move_to([x,-.95,0]);symbols.move_to([x,-1.70,0])
            else:
                group=VGroup(symbols,text).arrange(RIGHT,buff=.18).move_to([x,y,0]);self.fit_width(group,5.5)
            self.play(TransformFromCopy(VGroup(*[headers[c] for c in cols]),symbols),run_time=.65)
            self.play(FadeIn(text),run_time=.25)
            self.hold(prefix+('_basic' if color==ACCENT else '_free'))
            self.play(FadeOut(boxes),run_time=.2)







    def variables(self):
        self.page('المتغيرات الأساسية والمتغيرات الحرة')
        definition=self.definition_text(wt(2));self.show(definition)
        m=white_augmented_matrix(ONE_FREE,size=33,h_buff=.28,v_buff=.25).move_to([-2.7,-1.25,0]);self.show(m)
        variables=[r'x_1',r'x_2',r'x_3'];headers,cap=self.named_headers(m,variables);self.hold('VAR_matrix')
        legends=[]
        for index,(text,cols,color,y) in enumerate([('المتغيرات الأساسية',[0,2],ACCENT,-.75),('المتغيرات الحرة',[1],WARM,-1.75)]):
            if index:
                self.play(FadeOut(definition),run_time=.3);definition=self.definition_text(wt(3));self.show(definition)
            guides=VGroup(*[self.box(m.col(c),color,buff=.07) for c in cols])
            self.play(Create(guides),*[headers[c].animate.set_color(color) for c in cols],run_time=.4)
            symbols=math(','.join(variables[c] for c in cols),32,color)
            label=ar(text,27,color)
            legend=VGroup(symbols,label).arrange(RIGHT,buff=.22).move_to([2.5,y,0]);self.fit_width(legend,5.6)
            self.play(TransformFromCopy(VGroup(*[headers[c] for c in cols]),symbols),run_time=.65);self.show(label,time=.25)
            self.remove(*legend.get_family());self.add(legend);legends.append(legend)
            self.hold('VAR_basic' if not index else 'VAR_free');self.play(FadeOut(guides),run_time=.2)
        self.free_parameter(m,headers,cap,definition,legends)

    def free_parameter(self,m,headers,cap,definition,legends):
        self.play(FadeOut(definition),*[FadeOut(x) for x in legends],run_time=.35)
        definition=self.definition_text('يعطى للمتغير الحر قيمة اختيارية، بينما تحدد قيم المتغيرات الأساسية بدلالته.');self.show(definition)
        delta=np.array([-3.65,-.75,0])-m.get_center()
        self.play(m.animate.shift(delta),headers.animate.shift(delta),cap.animate.shift(delta),run_time=.65)
        eq=EquationSystem([[1,2,0],[0,0,1]],[5,3],variables=[r'x_1',r'x_2',r'x_3'],size=34).move_to([3.1,-.10,0])
        self.play(GrowFromCenter(eq.left_brace),run_time=.25)
        for r in range(2):self.play(TransformFromCopy(m.row(r),eq.equations[r]),run_time=.65);self.hold(f'FREE_equation_{r+1}')
        param=math(r'x_2=t',35,WARM).move_to([3.1,-1.30,0]);self.show(param);self.hold('FREE_parameter')
        answer=self.solution_vector(['5-2t','t','3'],r't\in\mathbb R',32,center=(3.1,-2.55,0))
        self.copy_vector(answer,[eq.equations[0],param,eq.equations[1]])
        self.play(Create(self.box(answer)),run_time=.3);self.hold('FREE_vector')

    def overview(self):
        self.page('الحالات الممكنة لحل المنظومة')
        self.show(self.definition_text(wt(12)))
        for text,color,y in [('حل وحيد',ACCENT,.3),('عدد لا نهائي من الحلول',WARM,-.85),('لا يوجد حل',DELETE,-2.)]:
            t=ar(text,34,color,WEIGHT_BOLD).move_to([0,y,0]);self.show(t);self.hold('CASE_overview_'+str(y))


    def case(self,kind):
        names={'unique':'حل وحيد','infinite':'عدد لا نهائي من الحلول','none':'لا يوجد حل'}
        pid={'unique':14,'infinite':23,'none':31}[kind]
        values={'unique':UNIQUE,'infinite':ONE_FREE,'none':INCONSISTENT}[kind]
        self.page(names[kind]);definition=self.definition_text(wt(pid));self.show(definition);self.hold(kind+'_definition')
        condition={'unique':r'\operatorname{rank}(A)=\operatorname{rank}([A\mid B])=n',
                   'infinite':r'\operatorname{rank}(A)=\operatorname{rank}([A\mid B])<n',
                   'none':r'\operatorname{rank}(A)<\operatorname{rank}([A\mid B])'}[kind]
        formula=math(condition,31).next_to(definition,DOWN,buff=.40).set_x(0)
        box=self.box(formula,{'unique':ACCENT,'infinite':WARM,'none':DELETE}[kind])
        self.show(formula);self.play(Create(box),run_time=.3);self.hold(kind+'_rank_condition')
        y=-1.35 if kind=='none' else -1.85
        m=white_augmented_matrix(values,size=32,h_buff=.30,v_buff=.26).move_to([-4.55,y,0]);self.show(m)
        variables=[r'x_1',r'x_2',r'x_3'];headers,cap=self.named_headers(m,variables)
        pivots=[0,1,2] if kind=='unique' else [0,2] if kind=='infinite' else [0,1]
        self.mark_variables(m,headers,variables,pivots,kind)
        if kind=='unique':
            answer=self.vector(['2','3','4'],32).move_to([4.55,y,0]);self.copy_vector(answer,[m.row(i) for i in range(3)])
            notes=[('لا يوجد تناقض رياضي',None),('لا توجد متغيرات حرة',None),('جميع المتغيرات أساسية',[0,1,2])]
        elif kind=='infinite':
            answer=self.solution_vector(['5-2t','t','3'],r't\in\mathbb R',29,center=(4.5,y,0),width=3.9)
            eq=EquationSystem([[1,2,0],[0,0,1]],[5,3],variables=variables,size=27,row_gap=.16).move_to([-.15,-1.45,0])
            self.play(GrowFromCenter(eq.left_brace),run_time=.25)
            for i in range(2):
                self.play(TransformFromCopy(m.row(i),eq.equations[i]),run_time=.6);self.hold(f'infinite_equation_{i+1}')
            parameter=math(r'x_2=t',28,WARM).move_to([-.15,-2.5,0]);self.show(parameter)
            assignment=math_parts(r'x_1','=',r'5-2t',font_size=27).move_to(eq.equations[0])
            self.play(TransformFromCopy(eq.terms[0][0],assignment[0]),TransformFromCopy(eq.equal_signs[0],assignment[1]),
                TransformFromCopy(VGroup(eq.rhs[0],eq.terms[0][1],parameter),assignment[2]),FadeOut(eq.equations[0]),run_time=.65)
            self.hold('infinite_parameter_equations')
            self.copy_vector(answer,[assignment[2],parameter,eq.equations[1]])
            notes=[('لا يوجد تناقض رياضي',None),('يوجد متغير حر واحد',[1]),('يوجد متغيران أساسيان',[0,2])]
        else:
            contradiction=math('0=1',38,DELETE).move_to([4.55,-1.0,0]);self.play(TransformFromCopy(m.row(2),contradiction),run_time=.65)
            answer=math(r'S=\varnothing',36).move_to([4.55,-1.85,0]);self.show(answer)
            notes=[('يوجد تناقض رياضي','contradiction')]
        self.hold(kind+'_algebra')
        if kind=='infinite':self.clean(keep=(self.header,self.heading,definition,formula,box,m,headers,cap,answer))
        for index,(text,cols) in enumerate(notes):
            note=ar(text,25,WHITE).move_to([-.25,-1.1-index*.82,0]);self.fit_width(note,4.3);self.show(note,time=.3)
            if cols is None:self.play(Wiggle(m,scale_value=1.015,rotation_angle=.012,n_wiggles=3),run_time=.6)
            else:
                color=DELETE if cols=='contradiction' else WARM if text=='يوجد متغير حر واحد' else ACCENT
                guides=self.box(m.row(2),color) if cols=='contradiction' else VGroup(*[self.box(m.col(c),color,buff=.07) for c in cols])
                self.play(Create(guides),run_time=.35);self.hold(kind+f'_criterion_{index+1}');self.play(FadeOut(guides),run_time=.2)
                continue
            self.hold(kind+f'_criterion_{index+1}')
        self.clean(keep=(self.header,self.heading,definition));self.geometry_pair(kind)

    def unique(self):self.case('unique')
    def infinite(self):self.case('infinite')
    def inconsistent(self):self.case('none')


    def geometry_pair(self,kind):
        lift=.45 if kind=='none' else 0
        axes,labels=self.axes2((-4.1,-1.6+lift,0));self.play(Create(axes),FadeIn(labels),run_time=.5)
        if kind=='unique':
            a=axes.plot(lambda x:2*x,x_range=[-1.2,1.35],color=ACCENT,stroke_width=3.2)
            b=axes.plot(lambda x:-2*x+2.2,x_range=[-.2,1.6],color=WARM,stroke_width=3.2)
            self.play(Create(a),run_time=.55);self.play(Create(b),run_time=.55)
            self.show(self.point_annotation(axes.c2p(.55,1.1),offset=(1.1,.6,0)))
            view=CoordinatePlanes(offsets=[.35,.55,.65],axes=True).fit_frame((-1.3,6.3,-3.35,.12),orbit=8)
        elif kind=='infinite':
            a=axes.plot(lambda x:1.7*x+.3,x_range=[-1.4,1.4],color=ACCENT,stroke_width=4)
            value=ValueTracker(.8)
            def coincident():return DashedVMobject(axes.plot(lambda x:1.7*x+.3+value.get_value(),x_range=[-1.2,1.2],color=WARM,stroke_width=2.5),num_dashes=20)
            b=coincident();self.play(Create(a),Create(b),run_time=.7);b.add_updater(lambda m:m.become(coincident()))
            self.play(value.animate.set_value(0),run_time=1.1);b.clear_updaters()
            self.show(VGroup(*[Dot(axes.c2p(x,1.7*x+.3),radius=.055,color=WHITE) for x in [-.7,0,.7]]))
            view=SolutionPlaneFamily([[1,0,0],[0,1,0],[1,1,0]],[.45,.35,.8],axes=True)
            # Normalize the third equation with its offset, preserving the same line.
            view.offsets[2]/=np.sqrt(2);view.normals[2]/=np.sqrt(2)
            view.fit_configurations((-1.3,6.3,-3.35,.12),[([[1,0,0]]*3,[.45]*3,{'pivot':(.45,.35,0)})])
        else:
            a=axes.plot(lambda x:1.7*x-.8,x_range=[-1.1,1.5],color=ACCENT,stroke_width=3.2)
            b=axes.plot(lambda x:1.7*x+.9,x_range=[-1.5,1.0],color=WARM,stroke_width=3.2)
            self.play(Create(a),run_time=.55);self.play(Create(b),run_time=.55)
            view=SolutionPlaneFamily([[0,0,1],[0,1,0],[0,1,0]],[0,0,.9],axes=True)
            # Equal finite windows: three identical square sheets throughout the rotation.
            view.bases=[(u/np.linalg.norm(u)*1.2,v/np.linalg.norm(v)*1.2) for u,v in view.bases]
            view.fit_configurations((-1.3,6.3,-2.9,.57),[([[0,0,1]]*3,[-.9,0,.9])])
        self.hold(kind+'_geometry_2d');self.add(view)
        for i in range(3):view.reveal_plane(self,i);view.inspect_new_plane(self,i)
        if kind=='unique':view.reveal_intersection(self,offset=(1.7,-1.02,0))
        elif kind=='infinite':
            line=Line(view.project([.45,.35,-1.35]),view.project([.45,.35,1.35]),color=WHITE,stroke_width=3.4)
            self.play(Create(line),run_time=.7);label=math('L',28).next_to(line,RIGHT,buff=.23);self.show(label)
        self.hold(kind+'_geometry_3d')
        if kind=='infinite':
            self.play(FadeOut(line),FadeOut(label),run_time=.3)
            view.move_configuration(self,[[1,0,0]]*3,[.45]*3,coincident=True,pivot=(.45,.35,0))
            self.hold('infinite_geometry_coincident')
        elif kind=='none':
            view.move_configuration(self,[[0,0,1]]*3,[-.9,0,.9]);self.hold('none_geometry_parallel')

    def question_system(self,title,values,prefix,variables=None,application=False):
        self.page(title)
        if application:self.show(self.question_under_heading(wt(51 if prefix=='APP01' else 86),29))
        system=EquationSystem([r[:-1] for r in values],[r[-1] for r in values],variables=variables,size=36).move_to([0,-.15,0]);self.fit_width(system,10.5)
        self.show(system);self.hold(prefix+'_question')
        if application:self.countdown(center=(0,-2.7,0))
        self.clean(keep=(self.header,self.heading,system))
        if application:self.begin_solution()
        factor=min(1,5.9/system.width)
        self.play(system.animate.scale(factor).move_to([-3.45,-.5,0]),run_time=.6)
        m,cap=self.system_to_augmented(system,values,prefix,center=(3.25,-.5,0),size=33)
        return m,cap

    def reduce_question(self,title,values,ops,groups,prefix,variables=None,application=False,reduced=True):
        m,cap=self.question_system(title,values,prefix,variables,application)
        result,states,_=self.reduction_from_prepared(m,cap,values,ops,prefix,groups=groups,application=application,
            initial_name=r'[A\mid B]',result_name=(r'\operatorname{RREF}([A\mid B])' if reduced else r'\operatorname{REF}([A\mid B])'))
        return result,states[-1]

    def parametric_solution(self,m,values,variables,pivots,parameters,entries,prefix,*,decomposition=None,solution_set=None):
        self.clean(keep=(self.header,self.heading,m))
        self.play(m.animate.move_to([-3.65,-.85,0]),run_time=.65)
        headers,cap=self.named_headers(m,variables)
        self.variable_legend(m,headers,variables,pivots,prefix)
        n=len(variables);r=len(pivots)
        self.rank_comparison(m,values,prefix,center=(3.0,-.25,0),size=27,compact=True)
        nonzero=[i for i,row in enumerate(values) if any(str(q)!='0' for q in row[:-1])]
        crowded=len(nonzero)>2
        eq=EquationSystem([values[i][:-1] for i in nonzero],[values[i][-1] for i in nonzero],variables=variables,size=30,row_gap=.12 if crowded else .28).move_to([3.0,-.23 if crowded else -.35,0]);self.fit_width(eq,5.8)
        if len(nonzero)==1:
            eq.remove(eq.left_brace);lead=math(r'\Longrightarrow',30).next_to(eq.equations,LEFT,buff=.25);self.show(lead,time=.25)
        else:self.play(GrowFromCenter(eq.left_brace),run_time=.25)
        for k,row in enumerate(nonzero):self.play(TransformFromCopy(m.row(row),eq.equations[k]),run_time=.65);self.hold(prefix+f'_equation_{k+1}')
        param=math(parameters,32,WARM).move_to([3.05,-1.35,0]);self.fit_width(param,5.7);self.show(param);self.hold(prefix+'_parameters')
        isolated=[]
        for k,c in enumerate(pivots):
            free_terms=[eq.terms[k][j] for j in range(n) if j not in pivots and str(values[nonzero[k]][j])!='0']
            if free_terms:self.play(*[t.animate.set_color(WARM) for t in free_terms],run_time=.25)
            assignment=math_parts(variables[c],'=',entries[c],font_size=30).move_to(eq.equations[k])
            operands=VGroup(eq.rhs[k],*free_terms,*([param] if free_terms else []))
            self.play(TransformFromCopy(eq.terms[k][c],assignment[0]),TransformFromCopy(eq.equal_signs[k],assignment[1]),
                TransformFromCopy(operands,assignment[2]),FadeOut(eq.equations[k]),run_time=.75)
            isolated.append(assignment);self.hold(prefix+f'_isolate_{k+1}')
        domain=r's,t\in\mathbb R' if 's' in parameters else r't\in\mathbb R'
        answer=self.solution_vector(entries,domain,30)
        sources=[isolated[pivots.index(c)][2] if c in pivots else param for c in range(n)]
        self.copy_vector(answer,sources)
        self.play(Create(self.box(answer)),run_time=.3);self.hold(prefix+'_solution')
        if solution_set:
            self.clean(keep=(self.header,self.heading,answer));self.play(answer.animate.move_to([-3.9,-.65,0]),run_time=.6)
            result=math(solution_set,30).move_to([2.1,-.65,0]);self.fit_width(result,7.8)
            self.play(TransformFromCopy(answer,result),run_time=.75);self.play(Create(self.box(result)),run_time=.3);self.hold(prefix+'_solution_set')
        if decomposition:
            self.clean(keep=(self.header,self.heading,answer));self.play(answer.animate.move_to([-3.8,-.65,0]),run_time=.65)
            combination=math(decomposition+r',\quad s,t\in\mathbb R',30).move_to([2.3,-.65,0]);self.fit_width(combination,7.5)
            self.play(TransformFromCopy(answer,combination),run_time=.85);self.play(Create(self.box(combination)),run_time=.3)
            self.hold(prefix+'_linear_combination')

    def no_solution(self,m,values,prefix,variables):
        self.clean(keep=(self.header,self.heading,m));self.play(m.animate.move_to([-3.6,-.70,0]),run_time=.6)
        self.reveal_matrix_caption(m,r'\operatorname{REF}([A\mid B])',size=25)
        last=len(values)-1;guide=self.box(m.row(last),DELETE,buff=.1);self.play(Create(guide),run_time=.3)
        zero=math('0'+variables[0]+'+0'+variables[1]+'+0'+variables[2]+'='+str(values[-1][-1]),31).move_to([3.0,.1,0]);self.fit_width(zero,5.5)
        self.play(TransformFromCopy(m.row(last),zero),run_time=.7);self.hold(prefix+'_zero_equation')
        contradiction=math('0='+str(values[-1][-1]),39,DELETE).move_to([3.,-.85,0]);self.play(TransformFromCopy(zero,contradiction),run_time=.6)
        self.hold(prefix+'_contradiction')
        self.clean(keep=(self.header,self.heading,m))
        self.reveal_matrix_caption(m,r'\operatorname{REF}([A\mid B])',size=25)
        self.rank_comparison(m,values,prefix,center=(3.0,-.25,0),size=27)
        result=math(r'S=\varnothing',38).move_to([3.0,-2.7,0]);self.show(result);self.play(Create(self.box(result,DELETE)),run_time=.3);self.hold(prefix+'_empty_set')

    def example_one(self):
        m,v=self.reduce_question('مثال 1 — منظومة لها عدد لا نهائي من الحلول',EX1,EX1_OPS,[2,1,2],'E01')
        self.parametric_solution(m,v,['x','y','z'],[0,1],'z=t',['3-3t','1+t','t'],'E01')

    def application_one(self):
        vars=[rf'x_{i}' for i in range(1,5)]
        m,v=self.reduce_question('تطبيق 1',APP1,APP1_OPS,[2,1,2],'APP01',vars,True)
        self.parametric_solution(m,v,vars,[0,1,3],r'x_3=t',['2-2t','-1-3t','t','3'],'APP01',
            solution_set=r'S=\{(2-2t,-1-3t,t,3)\},\quad t\in\mathbb R')

    def example_two(self):
        self.page('مثال 2 — منظومة لها متغيران حران')
        v=aug(62);m=white_augmented_matrix(v,size=35,h_buff=.33,v_buff=.27).move_to([0,-.6,0]);self.show(m)
        self.reveal_matrix_caption(m,r'[A\mid B]',size=26);self.hold('E02_question')
        self.parametric_solution(m,v,['x','y','z'],[0],r'y=s,\quad z=t',['4+5s-t','s','t'],'E02')

    def application_two(self):
        self.page('تطبيق 2')
        self.show(self.question_under_heading(wt(68),29));v=aug(69)
        m=white_augmented_matrix(v,size=34,h_buff=.32,v_buff=.27).move_to([0,-.65,0]);self.show(m)
        self.reveal_matrix_caption(m,r'[A\mid B]',size=26);self.hold('APP02_question');self.countdown(center=(0,-2.8,0))
        self.clean(keep=(self.header,self.heading,m))
        self.begin_solution()
        self.parametric_solution(m,v,[rf'x_{i}' for i in range(1,5)],[1,3],r'x_1=s,\quad x_3=t',['s','1+2t','t','3'],'APP02')

    def example_three(self):
        m,v=self.reduce_question('مثال 3 — منظومة لا يوجد لها حل',EX3,EX3_OPS,[2,1],'E03',reduced=False)
        self.no_solution(m,v,'E03',['x','y','z'])

    def application_three(self):
        m,v=self.reduce_question('تطبيق 3',APP3,APP3_OPS,[1,1,1],'APP03',['a','b','c'],True,False)
        self.no_solution(m,v,'APP03',['a','b','c'])

    def homogeneous(self):
        self.page('الحل الصفري للمنظومة المتجانسة')
        definition=self.definition_text('الحل الصفري هو الحل الذي تكون فيه جميع المجاهيل مساوية للصفر.');self.show(definition)
        zero=math_parts('X','=','O',font_size=40).move_to([-2.6,.35,0]);self.show(zero);self.hold('HOM_zero')
        zeros=matrix([['0'],['0'],[r'\vdots'],['0']],size=26,v_buff=.14)
        explicit=VGroup(math('X=',32).next_to(zeros,LEFT,buff=.2),zeros).move_to([2.2,.35,0])
        self.play(TransformFromCopy(VGroup(zero[0],zero[1]),explicit[0]),TransformFromCopy(zero[2],zeros),run_time=.8)
        self.remove(*explicit.get_family());self.add(explicit);self.hold('HOM_zero_vector')
        note=self.text('للمنظومة المتجانسة حل صفري دائمًا، ويكون هو الحل الوحيد إذا تحقق الشرط:',-1.35,29)
        self.show(note);condition=math(r'\operatorname{rank}(A)=n',37).next_to(note,DOWN,buff=.35).set_x(0)
        self.show(condition);self.play(Create(self.box(condition)),run_time=.3);self.hold('HOM_only_zero')
        self.page('الحلول غير الصفرية للمنظومة المتجانسة',related=True)
        self.show(self.definition_text('الحل غير الصفري هو أي حل يكون فيه مجهول واحد على الأقل غير مساوٍ للصفر.'))
        nonzero=math(r'X\ne O',40).move_to([0,.35,0]);self.show(nonzero)
        self.play(Create(self.box(nonzero)),run_time=.3);self.hold('HOM_nonzero')
        note=self.text('يوجد متغير حر واحد على الأقل، وتكون للمنظومة حلول غير صفرية وعدد لا نهائي من الحلول إذا تحقق الشرط:',-1.15,29)
        self.show(note);condition=math(r'\operatorname{rank}(A)<n',37).next_to(note,DOWN,buff=.35).set_x(0)
        self.show(condition);self.play(Create(self.box(condition,WARM)),run_time=.3);self.hold('HOM_nonzero_condition')

    def example_four(self):
        variables=[rf'x_{i}' for i in range(1,5)]
        m,v=self.reduce_question('مثال 4 — حل منظومة متجانسة',EX4,EX4_OPS,[1,1],'E04',variables)
        self.parametric_solution(m,v,variables,[0,2],r'x_2=s,\quad x_4=t',['-2s-2t','s','-t','t'],'E04',
            decomposition=r'X=s\begin{bmatrix}-2\\1\\0\\0\end{bmatrix}+t\begin{bmatrix}-2\\0\\-1\\1\end{bmatrix}')

    def board_intro(self,label):
        self.persistent_solution=None;self.clean(keep=(self.header,))
        self.play(self.header.animate.shift(UP*.42).set_opacity(0),run_time=.35)
        t=ar(label,46,WHITE,WEIGHT_BOLD).move_to([0,.2,0]);self.show(t)
        target=ar(label,32,ACCENT,WEIGHT_BOLD).to_edge(RIGHT,buff=.68).set_y(3.12)
        self.play(Transform(t,target),run_time=.6);self.heading=t;self.board_mode=True




    def exercises(self):
        self.board_intro('تمارين متنوعة')
        self.clean(keep=(self.header,self.heading))
        target=ar('تمرين 1',28,ACCENT,WEIGHT_BOLD).to_edge(RIGHT,buff=.68).set_y(3.12)
        self.play(ReplacementTransform(self.heading,target),run_time=.3);self.heading=target
        q=self.inline_question([('a','أوجد رتبتي مصفوفة المعاملات والمصفوفة الموسعة، ثم حل المنظومتين:'),('m',r'AX=B,\quad AX=O')],24,28)
        q.next_to(self.heading,DOWN,buff=.22).align_to(self.heading,RIGHT);self.show(q)
        a=self.question_matrix([[1,2,1],[4,9,3],[2,4,2]],'A',27,h_buff=.27,v_buff=.19)
        b=self.question_matrix([[-1],[1],[-2]],'B',27,v_buff=.19)
        x=self.question_matrix([[r'x_1'],[r'x_2'],[r'x_3']],'X',27,v_buff=.19)
        group=VGroup(a,b,x).arrange(RIGHT,buff=.48).to_edge(LEFT,buff=.72)
        group.next_to(q,DOWN,buff=.32).to_edge(LEFT,buff=.72)
        self.show(group);self.hold('EX01_question')
        q=self.manual_exercise_header(2,wt(136).replace('تمرينــــ 2','').replace('∎','').strip())
        f=math(r'\left\{\begin{aligned}x_1+x_2-2x_3&=b_1\\2x_1-x_2-x_3&=b_2\\4x_1+x_2-5x_3&=b_3\end{aligned}\right.',29)
        f.next_to(q,DOWN,buff=.28).to_edge(LEFT,buff=.72);self.show(f);self.hold('EX02_question')
        q=self.manual_exercise_header(3,'أوجد قيم البارامترين التي تجعل للمنظومة: لا حل، أو حلولًا لا نهائية، أو حلًا وحيدًا.')
        f=math(r'\left\{\begin{aligned}x+y+z&=6\\x+2y+3z&=10\\x+2y+\sigma z&=\mu\end{aligned}\right.',29)
        f.next_to(q,DOWN,buff=.28).to_edge(LEFT,buff=.72);self.show(f);self.hold('EX03_question')

    def restore_header(self):
        self.clean(keep=(self.header,))
        if getattr(self,'board_mode',False):self.play(self.header.animate.shift(DOWN*.42).set_opacity(1),run_time=.4)
        self.board_mode=False;self.heading=None

    def theory(self):
        self.restore_header();self.page('اختبار نظري')
        items=[([
            [('a','إذا كانت'),('m',r'A_{7\times7}'),('a','وصورتها المختزلة'),('m',r'A_R=I_7')],
            [('a','فإن المنظومة'),('m','AX=O'),('a','لها حل صفري فقط.')]],True),
            ([[('a',wt(176))]],False),([[('a',wt(181))]],False),([[('a',wt(186))]],False),([[('a',wt(191))]],True),
            ([[('a','إذا كانت'),('m',r'A_{5\times4}'),('a','ورتبتها تساوي 2 فإن المنظومة')],
              [('m','AX=O'),('a','لها متغيران حران.')]],True),
            ([[('a','إذا كانت'),('m',r'A_{3\times6}'),('a','فإن المنظومة'),('m','AX=O')],
              [('a','لها ثلاثة متغيرات حرة على الأقل.')]],True)]
        for i,(lines,truth) in enumerate(items,1):theory_question(self,lines,truth,f'TF{i:02d}')


    def hw_page(self,number,prompt,content,*,inline=None):
        self.page(f'واجب {number}',related=True)
        if inline:
            q=self.inline_question(inline,29,33)
            q.next_to(self.heading,DOWN,buff=.26).align_to(self.heading,RIGHT)
        else:q=self.question_under_heading(prompt,29)
        objects=content(q)
        self.show(q,*objects,time=.65)
        self.hold(f'HW{number:02d}_question')

    def homework(self):
        self.restore_header();self.page('الواجب المنزلي');self.hold('HW_section')
        self.hw_page(1,'',lambda q:[math(r'\left\{\begin{aligned}x+2y-3z&=-1\\3x-y+2z&=7\\5x+3y-4z&=5\end{aligned}\right.',35).move_to([0,-.45,0])],
            inline=[('a','أوجد حل المنظومة، ثم الحل الخاص عندما يكون'),('m','x=0'),('a',':')])
        self.hw_page(2,'أوجد شرط وجود الحل، ثم اكتب الحل العام عند القيم المعطاة:',lambda q:[
            math(r'b_1=1,\quad b_2=2,\quad b_3=-1',32).move_to([0,.55,0]),
            math(r'\left\{\begin{aligned}x_1-2x_2+5x_3&=b_1\\4x_1-5x_2+8x_3&=b_2\\-3x_1+3x_2-3x_3&=b_3\end{aligned}\right.',35).move_to([0,-1.0,0])])
        self.hw_page(3,'أوجد قيم البارامتر التي تعطي: لا حل، أو حلولًا لا نهائية، أو حلًا وحيدًا.',lambda q:[
            math(r'\left\{\begin{aligned}x_1+x_3&=4\\2x_1+x_2+3x_3&=5\\3x_1-3x_2+(a^2-5a)x_3&=a+16\end{aligned}\right.',31).move_to([3.05,-.7,0]),
            math(r'\left\{\begin{aligned}ax+y+z&=1\\x+ay+z&=1\\x+y+az&=1\end{aligned}\right.',31).move_to([-3.6,-.7,0])])
        self.hw_page(4,'أوجد قيم البارامتر التي تعطي حلولًا غير صفرية، واكتب الحل العام عندها:',lambda q:[
            math('AX=O',34).move_to([0,.55,0]),
            self.question_matrix([[0,'k-3',6],['2k',2,2],[0,r'\tfrac13','-k']],'A',34,h_buff=.45,v_buff=.32).move_to([0,-1.,0])])
        self.hw_page(5,'اكتب المنظومة في صورة معادلات، ثم حلها وحدد عدد المتغيرات الحرة:',lambda q:[
            math('AX=O',35).move_to([0,.55,0]),
            math(r'A=[a_{ij}]_{3\times3},\qquad a_{ij}=i+1',37).move_to([0,-.8,0])])
        def final_content(q):
            substitution=math(r'u=\sin\alpha,\quad v=\cos\beta,\quad w=\tan\gamma',31).move_to([0,.65,0])
            system=math(r'\left\{\begin{aligned}2\sin\alpha-\cos\beta+\tan\gamma&=3\\4\sin\alpha+2\cos\beta-2\tan\gamma&=2\\6\sin\alpha-3\cos\beta+\tan\gamma&=9\end{aligned}\right.',34).move_to([0,-.8,0])
            bounds=math(r'0\le\alpha\le2\pi,\quad0\le\beta\le\pi,\quad0\le\gamma\le\pi',29).next_to(system,DOWN,buff=.30)
            return [substitution,system,bounds]
        self.hw_page(6,'حل المنظومة باستخدام التعويض المعطى، مع مراعاة المجالات:',final_content)
