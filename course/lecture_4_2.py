"""GS203 4-2. Scientific source: source_sheets/Lecture_4_2.docx.
Previous lectures/framework remain unchanged. Exercises/homework are live-board questions.
"""
from pathlib import Path
import json, os
from manim import *
from lecture_framework.visual_system import ar, en, math, math_parts, ACCENT, WARM, MUTED, COEFFICIENT, WEIGHT_BOLD
from lecture_framework.matrix_components import matrix
from lecture_framework.inverse_teaching import InverseTeachingLectureBase
from lecture_framework.linear_systems import EquationSystem
from lecture_framework.solution_sets import SolutionSetTeachingMixin
from lecture_framework.inverse_equations_teaching import InverseEquationTeachingMixin

ROOT=Path(__file__).resolve().parent
SOURCE=json.loads((ROOT/'source_sheets/Lecture_4_2_content.json').read_text())
A2=[[1,2],[1,3]]; B2=[[1,0],[2,1]]; AI2=[[3,-2],[-1,1]]
A3=[[1,2,3],[2,5,3],[1,0,8]]; AI3=[[-40,16,9],[13,-5,-3],[5,-2,-1]]

def sm(pid,index=0):return SOURCE[str(pid)]['matrices'][index]

class InverseSystemsLecture(InverseEquationTeachingMixin,InverseTeachingLectureBase):
    CHAPTER_AR='الباب الرابع — المعكوس الضربي للمصفوفة'
    LECTURE_AR='المحاضرة \u200e4-2\u200e'; LECTURE_EN='Lecture 4-2'
    TITLE_AR='حل المنظومات الخطية باستخدام المعكوس'
    TITLE_EN='Solving Linear Systems Using the Inverse'
    TITLE_AR_LINES=['حل المنظومات الخطية','باستخدام المعكوس']
    TITLE_EN_LINES=['Solving Linear Systems','Using the Inverse']
    SECTIONS=[('Introduction','formal_intro'),('Matrix equations','matrix_equations'),('Example 1','example_one'),('Application 1','application_one'),('Linear systems','systems'),('Conditions','conditions'),('Example 2','example_two'),('Exercises','exercises'),('Homework','homework')]

    inline_question=SolutionSetTeachingMixin.inline_question

    def hold(self,stage):
        super().hold(stage)
        if not self.qa_dir:return
        family={id(x) for root in self.mobjects for x in root.get_family()}
        rule=getattr(self,'persistent_inverse_rule',None)
        prompt=getattr(self,'board_prompt',None)
        record={'stage':stage,'persistent_rule_visible':rule is not None and id(rule) in family,
            'persistent_rule_center':rule.get_center().tolist() if rule is not None else None,
            'board_prompt_id':id(prompt) if prompt is not None else None,
            'board_prompt_visible':prompt is not None and id(prompt) in family,
            'header_opacity':float(self.header.get_family()[0].get_fill_opacity()) if self.header is not None else None}
        audit=getattr(self,'r3_teaching_audit',[]);audit.append(record);self.r3_teaching_audit=audit
        (Path(self.qa_dir)/'r3_teaching_audit.json').write_text(json.dumps(audit,indent=2))

    def formal_intro(self):
        from lecture_framework.intro_glyph_motion import existing_glyph_intro
        return existing_glyph_intro(self)

    def construct(self):
        self.app_solution_heading=None
        self.persistent_inverse_rule=None
        self.board_prompt=None
        section=os.getenv('LECTURE_SECTION','')
        if section and section!='formal_intro':
            self.header=self.header_template();self.add(self.header)
        for title,method in self.SECTIONS:
            if section and section!=method:continue
            self.next_section(title);getattr(self,method)()

    def line(self,tex,y=0,size=36):
        f=math(tex,size).move_to([0,y,0]);self.fit_width(f,11.9);return f

    def staged(self,steps,prefix,y=.05,size=39):
        """Copy the complete existing expression before transforming the next line."""
        old=self.line(steps[0],y,size);self.show(old);self.hold(prefix+'_given')
        for i,tex in enumerate(steps[1:],1):
            new=self.line(tex,y-1.25,size)
            self.play(TransformFromCopy(old,new),run_time=.7);self.hold(prefix+f'_step_{i}')
            self.play(FadeOut(old),new.animate.move_to([0,y,0]),run_time=.4);old=new
        box=self.box(old);self.play(Create(box),run_time=.3);self.hold(prefix+'_result')
        return old,box

    def data_row(self,items,y=1.0,size=34,show=True):
        units=[];matrices=[]
        for name,values in items:
            m,cap=self.labelled(values,name,(0,0,0),size);units.append(VGroup(cap,m));matrices.append(m)
        group=VGroup(*units).arrange(RIGHT,buff=.65).move_to([0,y,0]);self.fit_width(group,12)
        
        if show:self.show(group)
        return group,matrices

    def multiplication(self,av,bv,answer,prefix,*,names=None,center=(0,-.55,0),size=33,sources=None,lhs=None):
        a=matrix(av,size=size,h_buff=.32,v_buff=.26);b=matrix(bv,size=size,h_buff=.32,v_buff=.26)
        if names:a.operand_name,b.operand_name=names
        if lhs:
            probe=VGroup(a.copy(),b.copy(),math('=',size),matrix(answer,size=size,h_buff=.32,v_buff=.26)).arrange(RIGHT,buff=.44).move_to(center)
            self.fit_width(probe,11.8)
            left=math(lhs+'=',size).next_to(probe,LEFT,buff=.22)
            self.show(left)
        expr,c=self.product_grid(a,b,answer,center,-2.75,prefix,size=size,sources=sources)
        result=self.box(c);self.play(Create(result),run_time=.3);self.hold(prefix+'_complete')
        return expr,c,result

    def matrix_equations(self):
        self.page('حل المعادلات المصفوفية باستخدام المعكوس')
        definition=self.definition_text('يتم ذلك بضرب طرفي المعادلة في معكوس المصفوفة المناسبة، مع مراعاة ترتيب الضرب.')
        self.show(definition);self.hold('ME_definition')
        for kind,prefix in [('left','ME_left'),('right','ME_right'),('both','ME_both')]:
            self.reframe(definition)
            self.equation_isolation(kind,prefix)

    def example_one(self):
        self.page('مثال 1 — حل معادلة مصفوفية باستخدام المعكوس')
        data,mats=self.data_row([('A',A2),('B',B2)],1.3,35)
        self.hold('E01_given')
        equation=math_parts('A','X','=','B',font_size=38).move_to([0,.1,0]);self.show(equation)
        formula,frame=self.equation_isolation('left','E01_X_isolate',original=equation,ys=(.1,-.75,-1.6,-2.45))
        self.reframe(formula)
        self.play(formula.animate.move_to([0,1.25,0]),run_time=.65)
        working_a=mats[0].copy().move_to([-3.7,-.65,0])
        self.play(TransformFromCopy(mats[0],working_a),run_time=.65)
        inverse,inverse_unit=self.derive_application_inverse(working_a,'A',
            [('add',1,0,'-1'),('add',0,1,'-2')],'E01_A',formula)
        self.reframe(inverse_unit,formula)
        target=VGroup(*[unit.copy() for unit in data],inverse_unit.copy()).arrange(RIGHT,buff=.65)
        self.fit_width(target,11.7);target.move_to([0,1.3,0])
        for unit,destination in zip(data,target[:2]):unit.move_to(destination)
        self.play(FadeIn(data),inverse_unit.animate.move_to(target[2]),formula.animate.move_to([0,.2,0]),run_time=.75)
        reference=self.unit(data,inverse_unit)
        self.hold('E01_reference_ready')
        self.multiplication(inverse.values,B2,[[-1,-2],[1,1]],'E01_product_0',
            names=(r'A^{-1}','B'),center=(0,-1.1,0),size=36,sources=(inverse,mats[1]))
        self.reframe(reference)
        equation=math_parts('Y','A','=','B',font_size=38).move_to([0,.1,0]);self.show(equation)
        formula,frame=self.equation_isolation('right','E01_Y_isolate',original=equation,unknown='Y',ys=(.1,-.75,-1.6,-2.45))
        self.reframe(reference,formula)
        self.play(formula.animate.move_to([0,.2,0]),run_time=.6)
        self.multiplication(B2,inverse.values,[[3,-2],[5,-3]],'E01_product_1',
            names=('B',r'A^{-1}'),center=(0,-1.1,0),size=36,sources=(mats[1],inverse))

    def application_one(self):
        self.page('تطبيق 1')
        prompt=self.text('حل المعادلة المصفوفية الآتية:',1.65)
        equation=math_parts(r'A^T','X','B','=','E',font_size=40).move_to([0,.8,0]);self.show(prompt,equation)
        data,mats=self.data_row([('A',sm(15,0)),('B',sm(15,1)),('E',sm(15,2))],-.65,37)
        self.hold('APP01_question');self.countdown(center=(0,-2.7,0))
        self.play(FadeOut(prompt),FadeOut(data),run_time=.35)
        self.active_definition=None
        heading=self.solution_heading(1.72);self.unit(heading);self.app_solution_heading=heading
        formula,frame=self.equation_isolation('transpose','APP01_isolate',original=equation,application=True,keep=(heading,))
        self.reframe(heading,formula)
        self.play(formula.animate.scale(.88).move_to([0,1.04,0]),run_time=.65)
        self.persistent_inverse_rule=formula
        self.hold('APP01_persistent_rule')
        a,acap=self.labelled(sm(15,0),'A',(-3.4,-.65,0),38)
        self.play(TransformFromCopy(mats[0],a),FadeIn(acap),run_time=.7)
        at=matrix([[1,3],[2,1]],size=38,h_buff=.32,v_buff=.26).move_to([3.3,-.65,0])
        self.transpose_copy(a,at);atcap=self.reveal_matrix_tag(at,r'A^T');self.hold('APP01_transpose')
        a_inverse,a_inverse_unit=self.derive_application_inverse(at,r'A^T',[('add',1,0,'-2'),('scale',1,1,'-1/5'),('add',0,1,'-3')],'APP01_AT',heading)
        self.reframe(heading)
        b=matrix(sm(15,1),size=38,h_buff=.32,v_buff=.26).move_to([-3.4,-.65,0])
        self.play(TransformFromCopy(mats[1],b),run_time=.7);bcap=self.reveal_matrix_tag(b,'B');self.hold('APP01_B_given')
        b_inverse,b_inverse_unit=self.derive_application_inverse(b,'B',[('scale',0,0,'-1'),('add',1,0,'-3'),('add',0,1,'-1')],'APP01_B',heading)
        self.reframe(heading,b_inverse_unit)
        # Keep a readable reference row below the persistent symbolic rule.
        e,ecap=self.labelled(sm(15,2),'E',(0,0,0),36);eunit=VGroup(ecap,e)
        reference=VGroup(a_inverse_unit,eunit,b_inverse_unit)
        destination=reference.copy().arrange(RIGHT,buff=.55)
        self.fit_width(destination,11.8);destination.move_to([0,-.05,0])
        motions=[]
        for i,(unit,target) in enumerate(zip(reference,destination)):
            factor=target.width/unit.width
            if i==2:motions.append(unit.animate.scale(factor).move_to(target))
            else:
                unit.scale(factor).move_to(target)
                motions.append(FadeIn(unit) if i==0 else TransformFromCopy(mats[2],e))
        self.play(*motions,FadeIn(ecap),run_time=.75)
        reference=self.unit(a_inverse_unit,eunit,b_inverse_unit);self.hold('APP01_inverses')
        # Whole-matrix substitution and two merges; no scalar-product walkthrough.
        left=math('X=',36)
        factors=[matrix(v,size=36,h_buff=.32,v_buff=.26) for v in (a_inverse.values,e.values,b_inverse.values)]
        row=VGroup(left,*factors).arrange(RIGHT,buff=.32).move_to([0,-1.8,0]);self.fit_width(row,12)
        self.play(FadeIn(left),*[TransformFromCopy(src,dst) for src,dst in zip((a_inverse,e,b_inverse),factors)],run_time=.8)
        self.hold('APP01_substitution')
        intermediate=matrix([[r'-\frac15',r'\frac75'],[r'\frac25',r'\frac15']],size=36,h_buff=.32,v_buff=.26)
        target=VGroup(left.copy(),intermediate,factors[2].copy()).arrange(RIGHT,buff=.32).move_to([0,-1.8,0])
        self.play(ReplacementTransform(VGroup(*factors[:2]),intermediate),left.animate.move_to(target[0]),factors[2].animate.move_to(target[2]),run_time=.9)
        self.hold('APP01_first_merged')
        answer=matrix([[5,r'\frac85'],[-1,r'-\frac15']],size=36,h_buff=.32,v_buff=.26)
        target=VGroup(left.copy(),answer).arrange(RIGHT,buff=.32).move_to([0,-1.8,0])
        self.play(ReplacementTransform(VGroup(intermediate,factors[2]),answer),left.animate.move_to(target[0]),run_time=.9)
        self.play(Create(self.box(answer)),run_time=.3);self.hold('APP01_answer')
        self.persistent_inverse_rule=None;self.app_solution_heading=None

    def systems(self):
        self.page('حل المنظومات الخطية باستخدام المعكوس')
        definition=self.definition_text('نكتب المنظومة في الصورة المصفوفية، ثم نضرب طرفي المعادلة في معكوس مصفوفة المعاملات من اليسار.')
        self.show(definition);self.hold('SYS_definition')
        rows=[]
        for i in ['1','2','n']:
            rows.append(math_parts(r'a_{'+i+r'1}',r'x_1','+',r'a_{'+i+r'2}',r'x_2',r'+\cdots+',r'a_{'+i+r'n}',r'x_n','=',r'b_{'+i+'}',font_size=29))
        ellipsis=math(r'\vdots\qquad\vdots\qquad\qquad\vdots',29)
        lines=VGroup(rows[0],rows[1],ellipsis,rows[2]).arrange(DOWN,buff=.23,aligned_edge=LEFT)
        brace=Brace(lines,LEFT,buff=.15,color=WHITE);source=VGroup(brace,lines).move_to([-3.5,-1.2,0]);self.fit_width(source,5.8)
        self.show(source);self.hold('SYS_general')
        values=[[r'a_{11}',r'a_{12}',r'\cdots',r'a_{1n}'],[r'a_{21}',r'a_{22}',r'\cdots',r'a_{2n}'],[r'\vdots',r'\vdots',r'\ddots',r'\vdots'],[r'a_{n1}',r'a_{n2}',r'\cdots',r'a_{nn}']]
        a=matrix(values,size=27,h_buff=.23,v_buff=.22)
        x=matrix([[r'x_1'],[r'x_2'],[r'\vdots'],[r'x_n']],size=27,v_buff=.22)
        b=matrix([[r'b_1'],[r'b_2'],[r'\vdots'],[r'b_n']],size=27,v_buff=.22);equal=math('=',30)
        product=VGroup(a,x,equal,b).arrange(RIGHT,buff=.24).move_to([3.3,-1.2,0]);self.fit_width(product,6.1)
        self.play(Create(a.brackets),run_time=.3)
        for rr,r in enumerate([0,1,3]):
            selection=self.box(rows[rr],COEFFICIENT,buff=.06);self.play(Create(selection),run_time=.2)
            self.play(*[TransformFromCopy(rows[rr][idx],a.cell(r,c)) for idx,c in [(0,0),(3,1),(6,3)]],run_time=.7)
            self.play(FadeOut(selection),run_time=.2)
        self.show(a.row(2),a.cell(0,2),a.cell(1,2),a.cell(3,2));self.remove(*a.get_family());self.add(a)
        ca=self.reveal_matrix_caption(a,'A');self.hold('SYS_coefficients')
        self.play(Create(x.brackets),*[TransformFromCopy(rows[0][idx],x.cell(r,0)) for idx,r in [(1,0),(4,1),(7,3)]],FadeIn(x.cell(2,0)),run_time=.75)
        self.remove(*x.get_family());self.add(x);cx=self.reveal_matrix_caption(x,'X');self.hold('SYS_unknowns')
        self.play(Create(b.brackets),*[TransformFromCopy(rows[k][9],b.cell(r,0)) for k,r in enumerate([0,1,3])],FadeIn(b.cell(2,0)),FadeIn(equal),run_time=.75)
        self.remove(*b.get_family());self.add(b);cb=self.reveal_matrix_caption(b,'B');self.hold('SYS_constants')
        formula=math_parts('A','X','=','B',font_size=40).move_to([0,-2.85,0])
        self.play(TransformFromCopy(ca[1],formula[0]),TransformFromCopy(cx[1],formula[1]),FadeIn(formula[2]),TransformFromCopy(cb[1],formula[3]),run_time=.7)
        self.play(Create(self.box(formula)),run_time=.3);self.hold('SYS_matrix_form')
        self.reframe(formula);self.play(formula.animate.move_to([0,.65,0]),run_time=.6)
        self.equation_isolation('left','SYS_isolate',original=formula)

    def conditions(self):
        self.page('شروط حل المنظومة باستخدام المعكوس')
        d=self.definition_text('يمكن استخدام طريقة المعكوس إذا كانت مصفوفة المعاملات مربعة وكاملة الرتبة؛ وفي هذه الحالة تمتلك المنظومة حلًا وحيدًا.')
        self.show(d);self.hold('COND_square_full_rank')
        f=self.line(r'\underset{n\times n}{A},\quad\operatorname{rank}(A)=n\iff\operatorname{RREF}(A)=I_n\iff\exists A^{-1}',-.3,33);self.show(f)
        g=self.line(r'\exists A^{-1}\quad\Longrightarrow\quad X=A^{-1}B',-1.45,35);self.show(g);self.play(Create(self.box(g)),run_time=.3);self.hold('COND_equivalence')

    def example_two(self):
        self.page('مثال 2 — حل منظومة خطية باستخدام المعكوس')
        system=EquationSystem(A3,[5,3,17],variables=['x_1','x_2','x_3'],size=36).move_to([0,-.15,0])
        self.show(system);self.hold('E02_system')
        self.play(system.animate.scale(.83).move_to([-3.7,-.35,0]),run_time=.7)
        a=matrix(A3,size=32,h_buff=.28,v_buff=.24)
        x=matrix([[r'x_1'],[r'x_2'],[r'x_3']],size=32,v_buff=.24)
        b=matrix([[5],[3],[17]],size=32,v_buff=.24);equal=math('=',32)
        product=VGroup(a,x,equal,b).arrange(RIGHT,buff=.26).move_to([3.2,-.4,0]);self.fit_width(product,6.0)
        self.play(Create(a.brackets),run_time=.3)
        for r in range(3):
            guide=self.box(system.equations[r],COEFFICIENT,buff=.08);self.play(Create(guide),run_time=.25)
            self.play(*[TransformFromCopy(system.terms[r][c],a.cell(r,c)) for c in range(3) if A3[r][c]!=0],run_time=.75)
            if r==2:
                self.show(a.cell(2,1),time=.35)
            self.play(FadeOut(guide),run_time=.2);self.hold(f'E02_coefficients_row_{r+1}')
        self.remove(*a.get_family());self.add(a);ca=self.reveal_matrix_caption(a,'A')
        self.play(Create(x.brackets),*[TransformFromCopy(system.terms[0][c][0][-2:],x.cell(c,0)) for c in range(3)],run_time=.75)
        self.remove(*x.get_family());self.add(x);cx=self.reveal_matrix_caption(x,'X');self.hold('E02_unknowns')
        self.play(Create(b.brackets),*[TransformFromCopy(system.rhs[r],b.cell(r,0)) for r in range(3)],FadeIn(equal),run_time=.75)
        self.remove(*b.get_family());self.add(b);cb=self.reveal_matrix_caption(b,'B');self.hold('E02_constants')
        relation=math_parts('A','X','=','B',font_size=40).move_to([0,-2.65,0])
        self.play(TransformFromCopy(ca[1],relation[0]),TransformFromCopy(cx[1],relation[1]),FadeIn(relation[2]),TransformFromCopy(cb[1],relation[3]),run_time=.65);self.hold('E02_matrix_form')
        self.reframe(relation)
        formula,frame=self.equation_isolation('left','E02_isolate',original=relation)
        self.reframe(formula)
        self.play(formula.animate.move_to([0,.7,0]),run_time=.6)
        text=self.text('سبق إيجاد معكوس مصفوفة المعاملات، لذلك:',1.6,29);self.show(text)
        inverse,icap=self.labelled(AI3,r'A^{-1}',(-2.4,-.6,0),35)
        self.show(inverse,icap);bcap=self.matrix_tag(b,'B',size=29,style='inline');bunit=self.unit(bcap,b)
        self.play(bunit.animate.move_to([3.1,-.6,0]),run_time=.6);self.hold('E02_reuse_inverse')
        self.play(FadeOut(text),run_time=.25)
        iunit=self.unit(icap,inverse);reference=self.unit(iunit,bunit)
        destination=reference.copy().arrange(RIGHT,buff=1.0).scale(.75).move_to([0,1.28,0])
        self.play(Transform(reference,destination),formula.animate.move_to([0,.3,0]),run_time=.65)
        self.hold('E02_inverse_formula')
        self.multiplication(inverse.values,b.values,[[1],[-1],[2]],'E02_product',
            names=(r'A^{-1}','B'),center=(.4,-1.2,0),size=35,sources=(inverse,b),lhs='X')

    def board_intro(self,label):
        self.active_definition=None
        self.clean(keep=(self.header,))
        self.play(self.header.animate.shift(UP*.42).set_opacity(0),run_time=.35)
        t=ar(label,46,WHITE,WEIGHT_BOLD).move_to([0,.2,0]);self.show(t)
        target=ar(label,32,ACCENT,WEIGHT_BOLD).to_edge(RIGHT,buff=.68).set_y(3.12)
        self.play(Transform(t,target),run_time=.6)
        self.heading=t;self.board_mode=True;self.board_prompt=None

    def question_line(self,segments,size=27,math_size=31):
        if isinstance(segments,str):segments=[('a',segments)]
        q=self.inline_question(segments,size,math_size,width=12.1)
        q.next_to(self.heading,DOWN,buff=.26).align_to(self.heading,RIGHT)
        return q

    def exercise_question(self,number,segments,*,continuation=False):
        if continuation:
            self.clean(keep=(self.header,self.heading,self.board_prompt))
            return self.board_prompt
        self.page(f'تمرين {number}',related=True)
        q=self.question_line(segments)
        self.show(q);self.board_prompt=q
        return q

    def question_row(self,q,items=(),*,tex=None,size=30,tex_size=30,color=COEFFICIENT,left=True):
        parts=[];matrices=[]
        for name,values in items:
            if parts:parts.append(math(',',size))
            m,cap=self.labelled(values,name,(0,0,0),size)
            matrices.append(m);parts.append(VGroup(cap,m))
        if tex:
            if parts:parts.append(math(r',\quad',size))
            parts.append(math(tex,tex_size,color))
        row=VGroup(*parts).arrange(RIGHT,buff=.24)
        self.fit_width(row,12.0)
        row.next_to(q,DOWN,buff=.30)
        if left:row.to_edge(LEFT,buff=.72)
        else:row.set_x(0)
        return row,matrices

    def exercises(self):
        self.board_intro('تمارين متنوعة')
        for j,name in enumerate(['A','B','C']):
            q=self.exercise_question(1,'للمصفوفات الآتية، أوجد المعكوس الضربي إن وجد.',continuation=j>0)
            row,_=self.question_row(q,[(name,sm(39,j))],size=31)
            self.show(row);self.hold(f'EX01_{name}')
        q=self.exercise_question(2,'إذا كانت المصفوفتان المعطاتان كما يأتي، فأوجد:')
        row,_=self.question_row(q,[(r'A^{-1}',sm(63,0)),(r'B^T',sm(63,1))],tex=r'(2AB^{-1})^{-1}',size=30)
        self.show(row);self.hold('EX02_question')
        q=self.exercise_question(3,[('a','إذا كانت'),('m','A'),('a','مربعة وتحقق الآتي، فأثبت أن لها معكوس، وأوجده بدلالة'),('m','A'),('a',':')])
        row,_=self.question_row(q,tex=r'A^2-3A+I_n=O',tex_size=32,color=WHITE)
        self.show(row);self.hold('EX03_question')
        q=self.exercise_question(4,[('a','إذا كانت'),('m',r'A^3=O'),('a','، فأثبت أن'),('m',r'I_n-A'),('a','قابلة للعكس، وأوجد معكوسها.')])
        row,_=self.question_row(q,tex=r'(I_n-A)^{-1}',tex_size=33)
        self.show(row);self.hold('EX04_question')
        q=self.exercise_question(5,'للمصفوفات الموضحة، أوجد الآتي:')
        row,_=self.question_row(q,[('A',A3),('X',[[r'x_1'],[r'x_2'],[r'x_3']]),('B',[[0],[1],[1]])],
            tex=r'A^{-1},\quad (2I_3+C^T)^{-1}=A,\quad AX=B',size=30,tex_size=28)
        self.show(row);self.hold('EX05_question')
        q=self.exercise_question(6,'حل المعادلة المصفوفية الآتية، بحيث:')
        row,_=self.question_row(q,[('A',sm(98,0)),('B',sm(98,1)),('C',sm(98,2))],tex=r'AX+B=C',size=31)
        self.show(row);self.hold('EX06_question')
        q=self.exercise_question(7,[('a','أوجد قيمة'),('m','x'),('a','التي تجعل المصفوفة غير شاذة:')])
        row,_=self.question_row(q,[('A',[[r'x-1',r'x^2',r'x^4'],[0,r'x+2',r'x^3'],[0,0,r'x-4']])],size=31)
        self.show(row);self.hold('EX07_question')

    def restore_header(self):
        self.active_definition=None;self.clean(keep=(self.header,))
        if getattr(self,'board_mode',False):
            self.play(self.header.animate.shift(DOWN*.42).set_opacity(1),run_time=.4)
        self.board_mode=False;self.heading=None;self.board_prompt=None

    def homework(self):
        self.restore_header()
        self.page('الواجب المنزلي');self.hold('HW_section')
        # One whole source question per page; titles enter before the question/data.
        self.page('واجب 1',related=True)
        q=self.question_line('للمصفوفات الآتية، أوجد المعكوس الضربي إن وجد.')
        top,_=self.question_row(q,[('A',sm(113,0)),('B',sm(113,1)),('C',sm(113,2))],size=33,left=False)
        lower,_=self.question_row(q,[('D',sm(114,0)),('T',sm(114,1)),('N',sm(114,2))],size=33,left=False)
        lower.next_to(top,DOWN,buff=.6)
        self.show(q,top,lower,time=.65);self.hold('HW01_question')
        self.page('واجب 2',related=True)
        q=self.question_line([('a','إذا كانت'),('m','A,B,C'),('a','مصفوفات مربعة قابلة للعكس من نفس النوع، فبسط:')])
        row,_=self.question_row(q,tex=r'(3A^TB)^{-1},\qquad(A^{-1}BC^{-1})^{-1},\qquad(A^{-1})^{-2}',tex_size=34,color=WHITE,left=False)
        self.show(q,row,time=.65);self.hold('HW02_question')
        self.page('واجب 3',related=True)
        q=self.question_line([('a','للمصفوفة'),('m','A'),('a','الآتية، أوجد الآتي:')])
        row,_=self.question_row(q,[('A',sm(121))],tex=r'A^{-1},\quad A^{-2}',size=33,tex_size=33,left=False)
        self.show(q,row,time=.65);self.hold('HW03_question')
        self.page('واجب 4',related=True)
        q=self.question_line('حل المنظومة باستخدام طريقة المعكوس:')
        row,_=self.question_row(q,tex=r'\left\{\begin{aligned}3x_1-2x_2&=-1\\4x_1+5x_2&=3\end{aligned}\right.',tex_size=35,color=WHITE,left=False)
        self.show(q,row,time=.65);self.hold('HW04_question')
        self.page('واجب 5',related=True)
        q=self.question_line([('a','أوجد قيم'),('m','a'),('a','التي تجعل المصفوفة لها المعكوس، ثم أوجد المعكوس.')])
        row,_=self.question_row(q,[('A',sm(129,0)),('B',sm(129,1))],size=34,left=False)
        self.show(q,row,time=.65);self.hold('HW05_question')
        self.page('واجب 6',related=True)
        q=self.question_line([('a','للمعادلة المصفوفية الآتية، أوجد'),('m',r'A^{-1}'),('a','ثم أوجد المتجه'),('m','X'),('a',':')])
        row,_=self.question_row(q,[('A',[[r'\cos\theta',r'\sin\theta',0],[r'-\sin\theta',r'\cos\theta',0],[0,0,1]]),
            ('X',[[r'x_1'],[r'x_2'],[r'x_3']]),('B',[[1],[0],[3]])],tex='AX=B',size=32,tex_size=32,left=False)
        self.show(q,row,time=.65);self.hold('HW06_question')
