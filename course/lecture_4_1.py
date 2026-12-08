"""GS203 4-1. Scientific data follow source_sheets/Lecture_4_1.docx.
Render: manim -qm --fps 30 lecture_4_1.py InverseMatrixLecture
Present: manim-slides present InverseMatrixLecture
"""
import os,json
from pathlib import Path
import numpy as np
from manim import *
from lecture_framework.visual_system import ar,en,math,math_parts,ACCENT,WARM,MUTED,VARIABLE,COEFFICIENT,DELETE,WEIGHT_BOLD
from lecture_framework.matrix_components import matrix
from lecture_framework.linear_systems import EquationSystem
from lecture_framework.inverse_teaching import InverseTeachingLectureBase,inverse_augmented_matrix
from lecture_framework.reduction import row_operation_states
ROOT=Path(__file__).resolve().parent
SOURCE=json.loads((ROOT/'source_sheets/Lecture_4_1_content.json').read_text())
def sm(i,k=0):return SOURCE[str(i)]['matrices'][k]
def ident(n):return [[int(i==j) for j in range(n)] for i in range(n)]
def augment(a):return [list(r)+b for r,b in zip(a,ident(len(a)))]
def add(i,j,q):return ('add',i-1,j-1,str(q))
def scale(i,q):return ('scale',i-1,i-1,str(q))
def swap(i,j):return ('swap',i-1,j-1,'1')
E3_OPS=[add(2,1,-2),add(3,1,-1),add(3,2,2),scale(3,-1),add(1,3,-3),add(2,3,3),add(1,2,-2)]
APP1_OPS=[swap(1,2),add(2,3,-2),add(1,2,-1)]
E4_OPS=[add(2,1,-2),add(3,1,1),add(3,2,1)]
E5_OPS=[add(2,3,-4),add(1,3,-3),add(1,2,-2)]
E7_OPS=[add(2,1,-1),add(1,2,-2)]

class InverseMatrixLecture(InverseTeachingLectureBase):
    CHAPTER_AR='الباب الرابع — المعكوس الضربي للمصفوفة'
    LECTURE_AR='المحاضرة \u200e4-1\u200e';LECTURE_EN='Lecture 4-1'
    TITLE_AR='المعكوس الضربي للمصفوفة المربعة';TITLE_EN='Inverse of a Square Matrix'
    TITLE_AR_LINES=['المعكوس الضربي','للمصفوفة المربعة']
    TITLE_EN_LINES=['Inverse of a','Square Matrix']
    SECTIONS=[('Introduction','formal_intro'),('Definition','definition'),('Example 1','example_one'),
      ('Example 2','example_two'),('Elementary matrices','reduction_principle'),('Augmented method','augmented_method'),
      ('Singular case','singular_method'),('Example 3','example_three'),('Application 1','application_one'),
      ('Example 4','example_four'),('Identity and scalar','identity_scalar'),('Diagonal','diagonal'),('Triangular','triangular'),
      ('Example 5','example_five'),('Inverse and product properties','properties_product'),('Scalar and transpose','properties_transpose'),
      ('Powers','properties_powers'),('Cancellation','cancellation'),('Zero matrix','zero_matrix'),('Orthogonal','orthogonal'),
      ('Example 6','example_six'),('Application 2','application_two'),('Example 7','example_seven')]
    def construct(self):
        selected=os.getenv('LECTURE_SECTION')
        if selected and selected!='formal_intro':self.header=self.header_template();self.add(self.header)
        for title,method in self.SECTIONS:
            if selected and method!=selected:continue
            self.next_section(title);getattr(self,method)()

    def prompt(self,text):
        p=self.definition_text(text);self.show(p);return p


    def definition(self):
        self.page('المعكوس الضربي للمصفوفة المربعة')
        definition=self.prompt('يقال إن المصفوفة المربعة A قابلة للعكس إذا وجدت مصفوفة B من الرتبة نفسها بحيث:')
        f=math_parts('A','B','=','B','A','=','I_n',font_size=43).move_to([0,.20,0])
        box=self.box(f);self.show(f);self.play(Create(box),run_time=.3);self.hold('D01_definition')
        symbol=math('B',46).move_to([0,-1.15,0])
        self.play(TransformFromCopy(f[1],symbol),run_time=.7)
        note=self.inline_ar_symbol('المعكوس الضربي للمصفوفة','A',30,36,ACCENT).move_to([0,-2.05,0])
        self.show(note);self.hold('D02_inverse_name')
        target=math_parts('A',r'A^{-1}','=',r'A^{-1}','A','=','I_n',font_size=43).move_to(f)
        target_symbol=math(r'A^{-1}',46).move_to(symbol)
        self.play(*[Transform(f[i],target[i]) for i in range(len(f))],Transform(symbol,target_symbol),Transform(box,self.box(target)),run_time=.85)
        self.hold('D03_two_sides')
        self.play(FadeOut(symbol),FadeOut(note),run_time=.35)
        for tex,caption,x,color,key in [(r'\exists\ A^{-1}','قابلة للعكس',3.25,ACCENT,'Invertible'),(r'\nexists\ A^{-1}','غير قابلة للعكس',-3.25,DELETE,'Singular')]:
            exists=math(tex,39,color).move_to([x,-1.18,0])
            name=ar(caption,31,color,WEIGHT_BOLD).move_to([x,-2.12,0])
            self.show(exists,name)
            if key=='Singular':self.show(ar('(مفردة أو شاذة)',27,color).next_to(name,DOWN,buff=.20))
            self.hold('D04_'+key)



    def example_one(self):
        self.page('مثال 1 — التحقق من المعكوس')
        self.prompt('للتحقق من أن B هي المعكوس الضربي للمصفوفة A نستخدم التعريف.')
        ga,gac=self.labelled(sm(8,0),'A',(-2.7,-.35,0),43)
        gb,gbc=self.labelled(sm(8,1),'B',(2.7,-.35,0),43)
        self.show(ga,gac,gb,gbc);self.hold('E01_given')
        self.play(FadeOut(gac),FadeOut(gbc),run_time=.3)
        a=matrix(sm(8,0),size=31,h_buff=.3,v_buff=.25);b=matrix(sm(8,1),size=31,h_buff=.3,v_buff=.25)
        a.operand_name='A';b.operand_name='B'
        first,c=self.product_grid(a,b,ident(2),(0,.2,0),-2.95,'E01_AB',sources=(ga,gb),transition='move')
        caps=VGroup(a.early_caption,b.early_caption,self.matrix_tag(c,'I_2',size=24))
        self.show(caps[2]);self.remove(*caps.get_family());self.add(caps);self.hold('E01_AB_identity')
        b2=matrix(sm(8,1),size=31,h_buff=.3,v_buff=.25);a2=matrix(sm(8,0),size=31,h_buff=.3,v_buff=.25)
        b2.operand_name='B';a2.operand_name='A'
        second,c2=self.product_grid(b2,a2,ident(2),(0,-1.35,0),-2.95,'E01_BA',sources=(a,b),transition='reverse_copy')
        cap2=VGroup(b2.early_caption,a2.early_caption,self.matrix_tag(c2,'I_2',size=24));self.show(cap2[2]);self.remove(*cap2.get_family());self.add(cap2)
        self.boxed_formula(r'AB=BA=I_2\quad\Longrightarrow\quad A^{-1}=B',(0,-3.05,0),32);self.hold('E01_verified')


    def example_two(self):
        self.page('مثال 2 — إيجاد معكوس مصفوفة بالتعريف')
        a,ac=self.labelled(sm(14),'A',(-3.2,.65,0),36)
        b,bc=self.labelled([['a','b'],['c','d']],r'A^{-1}',(3.2,.65,0),36)
        self.show(a,ac);self.hold('E02_given');self.show(b,bc);self.hold('E02_unknown_inverse')
        ca=matrix(sm(14),size=31,h_buff=.3,v_buff=.22)
        cb=matrix([['a','b'],['c','d']],size=31,h_buff=.3,v_buff=.22)
        identity=matrix(ident(2),size=31,h_buff=.3,v_buff=.22);equal=math('=',31)
        expression=VGroup(ca,cb,equal,identity).arrange(RIGHT,buff=.4).move_to([0,-1.2,0])
        self.play(TransformFromCopy(a,ca),run_time=.65);self.hold('E02_copy_A')
        self.play(TransformFromCopy(b,cb),FadeIn(equal),FadeIn(identity),run_time=.7);self.hold('E02_product_factors')
        prod=matrix([['a+2c','b+2d'],['a+3c','b+3d']],size=30,h_buff=.38,v_buff=.22)
        target=VGroup(prod,equal.copy(),identity.copy()).arrange(RIGHT,buff=.4).move_to([0,-1.2,0])
        self.play(ReplacementTransform(VGroup(ca,cb),prod),Transform(equal,target[1]),Transform(identity,target[2]),run_time=.95)
        expanded=VGroup(prod,equal,identity);self.remove(*expanded.get_family());self.add(expanded);self.hold('E02_product')
        self.clean(keep=(self.header,self.heading,expanded));self.play(expanded.animate.move_to([0,.85,0]),run_time=.65)
        systems=[]
        for col,(variables,rhs,x) in enumerate([(['a','c'],[1,0],-3.25),(['b','d'],[0,1],3.25)]):
            system=EquationSystem([[1,2],[1,3]],rhs,variables=variables,size=31,row_gap=.16).move_to([x,-1.25,0]);systems.append(system)
            guides=VGroup(self.box(prod.col(col),ACCENT if col==0 else WARM),self.box(identity.col(col),ACCENT if col==0 else WARM))
            self.play(Create(guides),GrowFromCenter(system.left_brace),run_time=.35)
            for row in range(2):self.play(TransformFromCopy(VGroup(prod.cell(row,col),identity.cell(row,col)),system.equations[row]),run_time=.6)
            self.remove(*system.get_family());self.add(system)
            self.hold('E02_system_'+str(col+1));self.play(FadeOut(guides),run_time=.2)
        self.clean(keep=(self.header,self.heading,*systems))
        self.play(systems[0].animate.move_to([-4.45,1.05,0]),systems[1].animate.move_to([-4.45,-1.30,0]),run_time=.7)
        self.tracked_layout_units.extend([(f'E02_system_{i+1}',system) for i,system in enumerate(systems)])
        values=[]
        for k,(system,u,v,delta,result,substitution,answer,y) in enumerate([
            (systems[0],'a','c','0-1','c=-1',r'a+2(-1)=1','a=3',1.38),
            (systems[1],'b','d','1-0','d=1',r'b+2(1)=0','b=-2',-.97)],1):
            calc=math_parts('(',u,'+3'+v,')','-','(',u,'+2'+v,')','=',delta,font_size=26).move_to([.55,y,0]);self.fit_width(calc,6.1)
            self.play(TransformFromCopy(system.equations,calc),run_time=.7);self.hold(f'E02_subtract_{k}')
            marks=VGroup(*[Line(calc[j].get_corner(DL),calc[j].get_corner(UR),color=DELETE,stroke_width=2.3) for j in [1,6]])
            self.play(Create(marks),run_time=.4);self.hold(f'E02_cancel_{k}')
            reduced=math(v+'='+delta,30).move_to(calc)
            self.play(ReplacementTransform(calc,reduced),FadeOut(marks),run_time=.55);self.hold(f'E02_difference_{k}')
            free=math_parts(v,'=',result.split('=')[1],font_size=34,color=ACCENT).set_y(y);free.shift(RIGHT*(4.85-free[1].get_x()));self.play(TransformFromCopy(reduced,free),run_time=.5);self.hold(f'E02_first_value_{k}')
            equation=system.equations[0].copy().move_to([.2,y-.9,0]);self.play(TransformFromCopy(system.equations[0],equation),run_time=.6);self.hold(f'E02_copy_equation_{k}')
            substituted=math(substitution,30).move_to(equation);self.play(ReplacementTransform(equation,substituted),run_time=.65);self.hold(f'E02_substitution_{k}')
            other=math_parts(u,'=',answer.split('=')[1],font_size=34,color=ACCENT).set_y(y-.9);other.shift(RIGHT*(4.85-other[1].get_x()));self.play(TransformFromCopy(substituted,other),run_time=.6);self.hold(f'E02_values_{k}')
            values.append((other,free))
        symbolic=matrix([['a','b'],['c','d']],size=28,h_buff=.28,v_buff=.18)
        inv=matrix(sm(23),size=28,h_buff=.28,v_buff=.18)
        cap=math(r'A^{-1}=',29);equal=math('=',29)
        unit=VGroup(cap,symbolic,equal,inv).arrange(RIGHT,buff=.25).move_to([0,-3.05,0])
        self.show(cap,symbolic);self.hold('E02_symbolic_answer')
        self.show(equal);self.play(Create(inv.brackets),run_time=.25)
        self.play(*[TransformFromCopy(values[c][r],inv.cell(r,c)) for r in range(2) for c in range(2)],run_time=.8)
        self.remove(*unit.get_family());self.add(unit)
        self.play(Create(self.box(unit,buff=.12)),run_time=.3);self.hold('E02_inverse')



    def reduction_principle(self):
        self.page('إيجاد المعكوس باستخدام الاختزال')
        self.prompt('يمكن إيجاد معكوس المصفوفة المربعة A باستخدام عمليات الصف الأولية، بشرط أن تكون المصفوفة كاملة الرتبة، أي أن:')
        self.boxed_formula(r'\operatorname{rank}(A)=n',(0,.20,0),38);self.hold('R01_rank_condition')
        self.clean(keep=(self.header,self.heading));self.active_definition=None
        note=self.definition_text('إذا أمكن تحويل المصفوفة A إلى مصفوفة الوحدة I باستخدام سلسلة من عمليات الصف الأولية، فإن حاصل ضرب المصفوفات الأولية الناتجة من نفس العمليات يمثل معكوس المصفوفة A.')
        self.show(note);self.hold('R02_note_raised')
        chain=math_parts('A',r'\xrightarrow{E_1}','A_1',r'\xrightarrow{E_2}','A_2',r'\xrightarrow{E_3}',r'\cdots',r'\xrightarrow{E_k}','I',font_size=32)
        self.fit_width(chain,11.6);chain.next_to(note,DOWN,buff=.46).set_x(0)
        self.show(chain[0],time=.2)
        for i in [1,3,5,7]:self.show(chain[i:i+2],time=.4)
        self.hold('R02_elementary_chain')
        prod=math_parts('E_k',r'E_{k-1}',r'\cdots','E_2','E_1','A','=','I',font_size=36).move_to([0,-2.10,0])
        self.show(prod,time=.7);self.hold('R03_left_multiplication')
        brace=Brace(prod[:5],UP,buff=.13,color=ACCENT)
        inverse_label=math(r'A^{-1}',32,ACCENT).next_to(brace,UP,buff=.10)
        self.play(GrowFromCenter(brace),FadeIn(inverse_label),run_time=.5);self.hold('R03_inverse_brace')
        result=math_parts(r'A^{-1}','=','E_k',r'E_{k-1}',r'\cdots','E_2','E_1',font_size=37).move_to([0,-3.18,0])
        self.play(TransformFromCopy(inverse_label,result[0]),FadeIn(result[1]),*[TransformFromCopy(prod[i],result[i+2]) for i in range(5)],run_time=.75)
        self.play(Create(self.box(result)),run_time=.3);self.hold('R04_inverse_product')


    def standard_method_arrow(self,y):
        arrow=Arrow([-.9,y,0],[.9,y,0],buff=0,stroke_width=1.4,max_tip_length_to_length_ratio=.12)
        caption=ar('عمليات صف أولية',21).next_to(arrow,UP,buff=.18)
        return arrow,caption

    def row_operations_transition(self,source,target,prefix):
        arrow,caption=self.standard_method_arrow(source.get_y())
        copied=source.copy().move_to(target)
        self.play(TransformFromCopy(source,copied),run_time=.8);self.hold(prefix+'_copied')
        self.show(arrow,caption)
        self.play(Transform(copied,target),run_time=.9)
        self.remove(*copied.get_family());self.add(target)
        return arrow,caption


    def augmented_method(self):
        self.page('إيجاد المعكوس باستخدام الاختزال')
        self.allow_extended_definition=True
        self.prompt('لإيجاد المعكوس نكتب مصفوفة الوحدة يمين المصفوفة، ونختزل الموسعة بطريقة جاوس جوردن؛ عندما يصبح الجزء الأيسر مصفوفة الوحدة، يكون الجزء الأيمن هو المعكوس.');self.allow_extended_definition=False
        a=[[rf'a_{{{r+1}{c+1}}}' for c in range(3)] for r in range(3)]
        source=inverse_augmented_matrix([r+i for r,i in zip(a,ident(3))],size=27,h_buff=.25,v_buff=.23).move_to([-3.9,-1.88,0])
        target=inverse_augmented_matrix([i+[rf'b_{{{r+1}{c+1}}}' for c in range(3)] for r,i in enumerate(ident(3))],size=27,h_buff=.25,v_buff=.23).move_to([3.9,-1.88,0])
        for m in [source,target]:self.fit_width(m,5.1)
        self.show(source);self.reveal_matrix_caption(source,r'[A\mid I_n]',size=27);self.hold('R05_augmented_start')
        self.row_operations_transition(source,target,'R06_augmented')
        self.reveal_matrix_caption(target,r'[I_n\mid A^{-1}]',size=27);self.hold('R06_augmented_result')
        for block,color in [(0,ACCENT),(1,WARM)]:
            g=self.box(target.block(block),color);self.play(Create(g),run_time=.3);self.hold('R07_block_'+str(block));self.play(FadeOut(g),run_time=.2)
        self.boxed_formula(r'[A\mid I_n]\ \longrightarrow\ [I_n\mid A^{-1}]',(0,-3.12,0),31);self.hold('R08_method')


    def singular_method(self):
        self.page('إيجاد المعكوس باستخدام الاختزال');self.prompt(SOURCE['37']['text'])
        src=inverse_augmented_matrix([[rf'a_{{{r+1}{c+1}}}' for c in range(3)]+ident(3)[r] for r in range(3)],size=27,h_buff=.25,v_buff=.24).move_to([-3.9,-1.1,0])
        dst=inverse_augmented_matrix([['1','0','0','*','*','*'],['0','1','0','*','*','*'],['0','0','0','*','*','*']],size=27,h_buff=.25,v_buff=.24).move_to([3.9,-1.1,0]);self.fit_width(src,5.1);self.fit_width(dst,5.1)
        self.show(src);self.reveal_matrix_caption(src,r'[A\mid I_n]',size=26)
        self.row_operations_transition(src,dst,'R09_singular')
        self.play(Create(self.box(VGroup(*[dst.cell(2,c) for c in range(3)]),DELETE)),run_time=.35);self.hold('R09_zero_left_row')
        self.boxed_formula(r'\operatorname{rank}(A)=2<3',(0,-2.35,0),36,DELETE)
        message=VGroup(ar('ليس لها معكوس (منفردة)',29,DELETE,WEIGHT_BOLD),math('A',32,DELETE)).arrange(RIGHT,buff=.18).move_to([0,-3.2,0]);self.show(message);self.hold('R10_singular')



    def worked_inverse(self,pid,ops,prefix,title,groups,*,application=False):
        self.page(title);a=sm(pid);n=len(a);keep=()
        if application:self.prompt('أوجد المعكوس الضربي للمصفوفة A.')
        given=matrix(a,size=39,h_buff=.32,v_buff=.26);cap=math('A=',37)
        question=VGroup(cap,given).arrange(RIGHT,buff=.25).move_to([0,-.15,0]);self.show(question);self.hold(prefix+'_question' if application else prefix+'_given')
        if application:self.countdown(center=np.array([0,-2.65,0]))
        self.clean(keep=(self.header,self.heading,question));self.active_definition=None
        if application:
            solution=self.solution_heading(1.72);self.remove(*solution.get_family());self.add(solution)
            self.play(question.animate.scale(.82).move_to([-3.8,-1.3,0]),run_time=.7)
            self.app_solution_heading=solution;keep=(solution,);self.hold(prefix+'_solution_start')
        else:self.play(question.animate.scale(.87).move_to([-3.8,-.8,0]),run_time=.7)
        y=-1.3 if application else -.8
        prepared=inverse_augmented_matrix(augment(a),size=32,h_buff=.3,v_buff=.25).move_to([3.1,y,0]);self.fit_width(prepared,5.2)
        self.play(Create(prepared.brackets),run_time=.3)
        self.play(TransformFromCopy(given.entries,prepared.block(0)),run_time=.85);self.hold(prefix+'_augment_A')
        self.show(prepared.block(1));self.remove(*prepared.get_family());self.add(prepared)
        self.reveal_matrix_caption(prepared,rf'[A\mid I_{n}]',size=26);self.hold(prefix+'_augmented_ready')
        self.clean(keep=(self.header,self.heading,prepared,*keep))
        result,states,_=self.reduction_run(augment(a),ops,prefix,application=application,groups=groups,keep=keep,prepared_matrix=prepared,
            initial_name=rf'[A\mid I_{n}]',result_name=rf'[I_{n}\mid A^{{-1}}]' if prefix!='E04' else None)
        if prefix=='E04':
            red=self.singular_row_marker
            self.clean(keep=(self.header,self.heading,result,red));unit=VGroup(result,red);self.remove(*unit.get_family());self.add(unit)
            self.play(unit.animate.move_to([0,-.35,0]),run_time=.7);self.hold(prefix+'_zero_left_block')
            self.boxed_formula(r'\operatorname{rank}(A)=2\ne3',(0,-2.0,0),37,DELETE)
            message=VGroup(ar('ليس لها معكوس (منفردة أو شاذة)',29,DELETE,WEIGHT_BOLD),math('A',32,DELETE)).arrange(RIGHT,buff=.18).move_to([0,-3.0,0]);self.show(message);self.hold(prefix+'_singular');return
        inv=self.extract_inverse(result,prefix,keep=keep);unit=inv.answer_unit
        self.clean(keep=(self.header,self.heading,unit,*keep));self.play(unit.animate.move_to([3.4,-.35,0]),run_time=.7)
        original,label=self.labelled(a,'A',(-3.4,-.35,0),35);self.show(original,label)
        original_unit=VGroup(label,original);self.remove(*original_unit.get_family());self.add(original_unit);self.latest_original_unit=original_unit
        check=math(rf'AA^{{-1}}=A^{{-1}}A=I_{n}',35).move_to([0,-2.45,0]);self.show(check);self.play(Create(self.box(check)),run_time=.35)
        self.hold(prefix+'_verified_both_orders');return inv

    def example_three(self):self.worked_inverse(41,E3_OPS,'E03','مثال 3 — إيجاد معكوس مصفوفة بالاختزال',[2,1,1,2,1])
    def application_one(self):self.worked_inverse(51,APP1_OPS,'APP01','تطبيق 1',[1,1,1],application=True)
    def example_four(self):self.worked_inverse(64,E4_OPS,'E04','مثال 4 — مصفوفة ليس لها معكوس',[2,1])


    def special_transition(self,a,b,prefix,operations=None):
        n=len(a)
        src=inverse_augmented_matrix([r+i for r,i in zip(a,ident(n))],size=29,h_buff=.27,v_buff=.25).move_to([-3.75,-.9,0])
        dst=inverse_augmented_matrix([i+r for i,r in zip(ident(n),b)],size=29,h_buff=.27,v_buff=.25).move_to([3.75,-.9,0])
        for m in [src,dst]:self.fit_width(m,5.1)
        obstacles=[m for m in self.mobjects if m is not self.header and m is not self.heading]
        ceiling=min([m.get_bottom()[1] for m in obstacles]+[1.1])-.34
        tops=[self.matrix_caption(m,rf'[I_{n}\mid A^{{-1}}]',size=25).get_top()[1] for m in [src,dst]]
        for m in [src,dst]:m.shift(UP*(ceiling-max(tops)))
        self.show(src);self.reveal_matrix_caption(src,rf'[A\mid I_{n}]',size=25);self.hold(prefix+'_source')
        copied=src.copy().move_to(dst);self.play(TransformFromCopy(src,copied),run_time=.8);self.hold(prefix+'_copied')
        if operations:
            arrows=VGroup(*[self.operation_arrow(tex,-1.15,1.15,src.get_y()+.72*(len(operations)-1)/2-.72*i) for i,tex in enumerate(operations)])
            for item in arrows:item[1].set_color(COEFFICIENT)
            self.show(arrows)
            colors=[ACCENT,WARM,VARIABLE]
            guides=VGroup(*[self.operation_box(m,r,colors[r%3]) for m in [src,copied] for r in range(n)])
            self.play(Create(guides),run_time=.3)
            target_guides=VGroup(*[self.operation_box(m,r,colors[r%3]) for m in [src,dst] for r in range(n)])
            self.play(Transform(copied,dst),Transform(guides,target_guides),run_time=1.)
            self.remove(*copied.get_family());self.add(dst)
            self.play(FadeOut(guides),run_time=.25)
        else:
            arrow,caption=self.standard_method_arrow(src.get_y());self.show(arrow,caption)
            self.play(Transform(copied,dst),run_time=.9);self.remove(*copied.get_family());self.add(dst)
        self.reveal_matrix_caption(dst,rf'[I_{n}\mid A^{{-1}}]',size=25)
        if operations:self.play(Create(self.box(dst.block(1),ACCENT,buff=.10)),run_time=.3)
        self.hold(prefix+'_result');return src,dst


    def identity_scalar(self):
        self.page('معكوس مصفوفة الوحدة');self.prompt('مصفوفة الوحدة معكوس نفسها، أي أن:')
        f,b=self.boxed_formula(r'I_n^{-1}=I_n',(0,.75,0),40);self.hold('S01_identity_rule')
        m=inverse_augmented_matrix([r+r for r in ident(3)],size=33,h_buff=.32,v_buff=.25).move_to([0,-1.6,0])
        cap=self.matrix_caption(m,r'[A\mid I_n]=[I_n\mid A^{-1}]',size=28)
        dy=min(0,b.get_bottom()[1]-.38-cap.get_top()[1]);m.shift(UP*dy);cap.shift(UP*dy)
        self.show(m,cap)
        for k in [0,1]:self.play(Create(self.box(m.block(k),ACCENT if k==0 else WARM)),run_time=.35)
        self.hold('S02_identity_blocks')
        self.page('معكوس المصفوفة القياسية');self.prompt(SOURCE['75']['text'])
        self.boxed_formula(r'(kI_n)^{-1}=\frac1k I_n,\qquad k\ne0',(0,.65,0),36);self.hold('S03_scalar_rule')
        self.special_transition([['k',0,0],[0,'k',0],[0,0,'k']],[[r'\frac1k',0,0],[0,r'\frac1k',0],[0,0,r'\frac1k']],'S04',[rf'R_{i}\to\frac1kR_{i}' for i in [1,2,3]])


    def diagonal(self):
        self.page('معكوس المصفوفة القطرية');definition=self.prompt(SOURCE['79']['text'])
        self.boxed_formula(r'(A^{-1})_{ii}=\frac1{a_{ii}},\qquad a_{ii}\ne0',(0,definition.get_bottom()[1]-.62,0),35);self.hold('S05_diagonal_rule')
        self.special_transition([['a',0,0],[0,'b',0],[0,0,'c']],[[r'\frac1a',0,0],[0,r'\frac1b',0],[0,0,r'\frac1c']],'S06',[rf'R_{i}\to\frac1{letter}R_{i}' for i,letter in zip([1,2,3],'abc')])


    def triangular(self):
        self.page('معكوس المصفوفة المثلثية');self.allow_extended_definition=True
        definition=self.definition_text('المصفوفة المثلثية قابلة للعكس إذا وفقط إذا كانت جميع عناصر قطرها الرئيسي غير صفرية، ويكون معكوس المصفوفة المثلثية مصفوفة مثلثية من النوع نفسه.')
        self.allow_extended_definition=False
        self.show(definition)
        self.boxed_formula(r'a_{11},a_{22},\ldots,a_{nn}\ne0',(0,definition.get_bottom()[1]-.62,0),34);self.hold('S07_triangular_condition')
        a=[[r'a_{11}',r'a_{12}',r'a_{13}'],[0,r'a_{22}',r'a_{23}'],[0,0,r'a_{33}']]
        b=[[r'b_{11}',r'b_{12}',r'b_{13}'],[0,r'b_{22}',r'b_{23}'],[0,0,r'b_{33}']]
        src,dst=self.special_transition(a,b,'S08_upper')
        guides=VGroup(*[self.box(dst.cell(r,c),ACCENT,buff=.06) for r,c in [(1,0),(2,0),(2,1),(1,3),(2,3),(2,4)]])
        self.play(Create(guides),run_time=.4);self.hold('S08_upper_zeros')

    def example_five(self):self.worked_inverse(87,E5_OPS,'E05','مثال 5 — معكوس مصفوفة مثلثية',[2,1])


    def property_page(self,description,formula,prefix,size=38):
        self.page('خواص المعكوس الضربي')
        self.show(self.text(description,1.35,29))
        f,b=self.boxed_formula(formula,(0,.45,0),size);self.hold(prefix+'_rule');return f,b

    def paired_proof(self,left,right,prefix,ys=None,size=29):
        ys=ys or [-.55,-1.35,-2.15,-2.9]
        previous=[None,None]
        for col,steps in enumerate([left,right]):
            x=-3.25 if col==0 else 3.25
            for i,tex in enumerate(steps):
                line=math(tex,size).move_to([x,ys[i],0]);self.fit_width(line,5.85)
                if previous[col] is None:self.show(line)
                else:self.play(TransformFromCopy(previous[col],line),run_time=.6)
                self.hold(prefix+f'_proof_{col+1}_{i+1}');previous[col]=line
        return previous


    def compact_property(self,number,description,formula,y,size=36):
        label=self.text(f'{number}. '+description,0,29)
        label.set_y(y);self.show(label)
        f,b=self.boxed_formula(formula,(0,label.get_bottom()[1]-.58,0),size)
        self.hold(f'P{number:02d}_rule');return f,b

    def properties_product(self):
        self.page('خواص المعكوس الضربي')
        self.compact_property(1,SOURCE['94']['text'],r'(A^{-1})^{-1}=A',1.45)
        self.compact_property(2,SOURCE['96']['text'],r'(AB)^{-1}=B^{-1}A^{-1}',-.55)
        self.boxed_formula(r'(A_1A_2\cdots A_k)^{-1}=A_k^{-1}\cdots A_2^{-1}A_1^{-1}',(0,-2.60,0),31)
        self.hold('P02_general_product')

    def properties_transpose(self):
        self.page('خواص المعكوس الضربي')
        self.compact_property(3,SOURCE['102']['text'],r'(kA)^{-1}=\frac1k A^{-1},\qquad k\ne0',1.45,36)
        self.compact_property(4,SOURCE['104']['text'],r'(A^T)^{-1}=(A^{-1})^T',-.85)

    def properties_powers(self):
        self.page('خواص المعكوس الضربي')
        self.compact_property(5,SOURCE['107']['text'],r'(A^m)^{-1}=(A^{-1})^m,\qquad m=1,2,3,\ldots',1.45,34)
        self.compact_property(6,SOURCE['109']['text'],r'A^{-m}=(A^{-1})^m,\qquad A^0=I_n',-.60,35)
        self.boxed_formula(r'A^rA^s=A^{r+s},\qquad (A^r)^s=A^{rs},\qquad r,s\in\mathbb Z',(0,-2.65,0),32)
        self.hold('P06_power_laws')

    def numeric_power_example(self,kind):
        if kind=='multiply':
            values=[sm(146),sm(144)];out=sm(143);left_tex=r'A^2A^{-1}';right_tex=r'A^{2-1}=A';prefix='P06_multiply'
        else:
            values=[sm(144),sm(144)];out=sm(145,2);left_tex=r'(A^{-1})^2';right_tex=r'A^{(-1)2}=A^{-2}';prefix='P06_nested'
        given,cap=self.labelled(sm(143),'A',(0,-.65,0),30);self.show(given,cap);self.hold(prefix+'_given')
        self.play(VGroup(given,cap).animate.scale(.8).move_to([0,-.65,0]),run_time=.4)
        l=math(left_tex,31).move_to([-3.3,-1.25,0]);r=math(right_tex,31).move_to([3.3,-1.25,0]);self.show(l,r)
        factors=[matrix(v,size=26,h_buff=.25,v_buff=.2) for v in values]
        VGroup(*factors).arrange(RIGHT,buff=.25).move_to([-3.3,-2.2,0])
        self.play(TransformFromCopy(given,factors[0]),run_time=.55);self.hold(prefix+'_first_factor')
        self.play(TransformFromCopy(given,factors[1]),run_time=.55);self.hold(prefix+'_second_factor')
        result=matrix(out,size=29,h_buff=.27,v_buff=.21).move_to([-3.3,-2.2,0])
        self.play(ReplacementTransform(VGroup(*factors),result),run_time=.65);self.hold(prefix+'_left_result')
        answer=matrix(out,size=29,h_buff=.27,v_buff=.21).move_to([3.3,-2.2,0]);self.play(TransformFromCopy(given,answer),run_time=.6)
        equals=math('=',35).move_to([0,-2.2,0]);self.show(equals);self.play(Create(self.box(result)),Create(self.box(answer)),run_time=.3);self.hold(prefix+'_equal_sides')


    def cancellation(self):
        self.property_page('خاصية الاختزال للمصفوفة القابلة للعكس:',r'AX=AY\Rightarrow X=Y,\qquad XA=YA\Rightarrow X=Y','P07',33)
        self.paired_proof([r'AX=AY',r'A^{-1}(AX)=A^{-1}(AY)',r'(A^{-1}A)X=(A^{-1}A)Y',r'X=Y'],
                          [r'XA=YA',r'(XA)A^{-1}=(YA)A^{-1}',r'X(AA^{-1})=Y(AA^{-1})',r'X=Y'],'P07',ys=[-.35,-1.05,-1.75,-2.45],size=27)
        self.hold('P07_condition')


    def orthogonal(self):
        self.page('المصفوفة المتعامدة');self.allow_extended_definition=True
        definition=self.prompt('إذا كانت محورة المصفوفة تساوي معكوسها فإن المصفوفة تسمى مصفوفة متعامدة.');self.allow_extended_definition=False
        f,b=self.boxed_formula(r'A^TA=AA^T=I_n\quad\Longrightarrow\quad A^{-1}=A^T',(0,.45,0),35);self.hold('P08_orthogonal')
        a=[[0,-1],[1,0]];t=[[0,1],[-1,0]]
        q,qcap=self.labelled(a,'A',(0,-1.6,0),35);self.show(q,qcap);self.hold('P08_numeric_given')
        aug=inverse_augmented_matrix(augment(a),size=31,h_buff=.3,v_buff=.25).move_to([-3.2,-1.6,0]);self.play(TransformFromCopy(q,aug),FadeOut(qcap),FadeOut(q),run_time=.7)
        states,ops=row_operation_states(augment(a),[swap(1,2),scale(2,-1)])
        work=aug
        for i,(v,op) in enumerate(zip(states[1:],ops),1):
            arrow=self.operation_arrow(op[0],-.9,.9,-1.6);self.show(arrow)
            target=inverse_augmented_matrix(v,size=31,h_buff=.3,v_buff=.25).move_to([3.2,-1.6,0])
            work,guides=self.copy_and_operate(work,target,op,f'P08_inverse_step_{i}',show_arrow=False,active_arrow=arrow,copy_source=i==1,work_indices=self.latest_result_indices if i>1 else None)
            self.hold(f'P08_inverse_step_{i}');self.play(FadeOut(guides),FadeOut(arrow),run_time=.2)
        inv,ic=self.labelled(t,r'A^{-1}',(0,-1.6,0),31);self.play(TransformFromCopy(work.block(1),inv),run_time=.65);self.show(ic);self.hold('P08_inverse_found')
        self.clean(keep=(self.header,self.heading,definition,f,b,inv,ic));unit=VGroup(ic,inv);self.remove(*unit.get_family());self.add(unit)
        self.play(unit.animate.move_to([0,-1.55,0]),run_time=.4)
        q,qc=self.labelled(a,'A',(-4.15,-1.55,0),31);self.show(q,qc)
        trans,tc=self.labelled(t,r'A^T',(4.15,-1.55,0),31);self.transpose_copy(q,trans);self.show(tc);self.hold('P08_transpose_found')
        same=math(r'A^{-1}=A^T',34).move_to([0,-2.85,0]);self.show(same);self.play(Create(self.box(inv)),Create(self.box(trans)),run_time=.3);self.hold('P08_equal_inverse_transpose')
        self.clean(keep=(self.header,self.heading,definition,f,b,q,trans));self.active_definition=definition
        left=matrix(a,size=31,h_buff=.3,v_buff=.25);right=matrix(t,size=31,h_buff=.3,v_buff=.25);left.operand_name='A';right.operand_name=r'A^T'
        self.product_grid(left,right,ident(2),(0,-1.5,0),-2.95,'P08_AAT',sources=(q,trans),transition='move')
        self.hold('P08_rotation_inverse')

    def zero_matrix(self):
        self.page('خواص المعكوس الضربي');self.prompt(SOURCE['123']['text'])
        self.boxed_formula(r'\nexists\ O^{-1}',(0,.15,0),43,DELETE);self.hold('P09_no_inverse')
        f=math_parts('O','B','=','O',r'\ne','I_n',font_size=43).move_to([0,-1.2,0]);self.show(f[:3]);self.play(TransformFromCopy(f[:2],f[3]),run_time=.6);self.show(f[4:]);self.hold('P09_zero_counterexample')
        g=math_parts('B','O','=','O',r'\ne','I_n',font_size=43).move_to([0,-2.4,0]);self.show(g[:3]);self.play(TransformFromCopy(g[:2],g[3]),run_time=.6);self.show(g[4:]);self.hold('P09_both_orders')


    def example_six(self):
        self.page('مثال 6 — تبسيط عبارة تحتوي على معكوسات')
        original=math_parts('(AB)^{-1}',r'(AC^{-1})',r'(D^{-1}C^{-1})^{-1}',r'D^{-1}',font_size=36).move_to([0,1.25,0]);self.show(original);self.hold('E06_expression')
        expanded=VGroup(math('=',37),math(r'B^{-1}',37),math_parts(r'A^{-1}','A',font_size=37),math_parts(r'C^{-1}','C',font_size=37),math_parts('D',r'D^{-1}',font_size=37)).arrange(RIGHT,buff=.30).move_to([0,.05,0]);self.show(expanded[0])
        sequence=[(0,VGroup(expanded[1],expanded[2][0])),(1,VGroup(expanded[2][1],expanded[3][0])),(2,VGroup(expanded[3][1],expanded[4][0])),(3,expanded[4][1])]
        guide=None
        for i,(source,target) in enumerate(sequence,1):
            g=self.box(original[source],COEFFICIENT,buff=.08)
            if guide is None:guide=g;self.play(Create(guide),run_time=.2)
            else:self.play(Transform(guide,g),run_time=.2)
            copied=original[source].copy().move_to(target).align_to(target,LEFT)
            self.play(TransformFromCopy(original[source],copied),run_time=.45);self.hold(f'E06_factor_{i}_copied')
            self.play(ReplacementTransform(copied,target),run_time=.55);self.hold(f'E06_factor_{i}')
        self.play(FadeOut(guide),run_time=.2);self.hold('E06_expand_reverse')
        self.show(math('=',37).move_to([expanded[0].get_x(),-.90,0]));self.play(TransformFromCopy(expanded[1],math(r'B^{-1}',37).move_to([expanded[1].get_x(),-.90,0])),run_time=.4)
        for i,pair in enumerate([expanded[2],expanded[3],expanded[4]],1):
            g=self.box(pair,[ACCENT,WARM,VARIABLE][i-1],buff=.09);self.play(Create(g),run_time=.3)
            one=math('I',35,[ACCENT,WARM,VARIABLE][i-1]).move_to([pair.get_x(),-.90,0])
            copied=pair.copy().move_to(one);self.play(TransformFromCopy(pair,copied),run_time=.45);self.hold(f'E06_adjacent_pair_{i}_copied')
            self.play(ReplacementTransform(copied,one),run_time=.5);self.hold('E06_adjacent_pair_'+str(i))
        self.boxed_formula(r'=B^{-1}',(0,-2.00,0),43);self.hold('E06_simplified')
        self.clean(keep=(self.header,self.heading));self.active_definition=None
        original2=math_parts('(','2','A',r'B^T',r')^{-1}',font_size=41).move_to([0,1.25,0]);self.show(original2);self.hold('E06_transpose_step_1')
        scalar=math_parts('=',r'\frac12',r'(AB^T)^{-1}',font_size=39).move_to([0,.10,0])
        guide=self.box(original2,COEFFICIENT,buff=.08);self.play(Create(guide),run_time=.25)
        copied=original2.copy().move_to(scalar[1:]);self.play(TransformFromCopy(original2,copied),run_time=.5);self.hold('E06_scalar_copied')
        self.play(ReplacementTransform(copied,scalar[1:]),FadeIn(scalar[0]),FadeOut(guide),run_time=.65);self.hold('E06_scalar_inverse')
        middle=math_parts('=',r'\frac12',r'(B^T)^{-1}',r'A^{-1}',font_size=39).move_to([0,-1.15,0]);self.show(middle[0])
        self.play(TransformFromCopy(scalar[1],middle[1]),run_time=.4)
        guide=self.box(scalar[2],COEFFICIENT,buff=.08);self.play(Create(guide),run_time=.25)
        copied=scalar[2].copy().move_to(middle[2:]);self.play(TransformFromCopy(scalar[2],copied),run_time=.5);self.hold('E06_second_product_copied')
        self.play(ReplacementTransform(copied,middle[2:]),FadeOut(guide),run_time=.65)
        self.hold('E06_transpose_step_2')
        final=math_parts('=',r'\frac12',r'(B^{-1})^T',r'A^{-1}',font_size=39).move_to([0,-2.5,0]);self.show(final[0])
        for i in range(1,4):
            guide=self.box(middle[i],COEFFICIENT,buff=.08);self.play(Create(guide),run_time=.2)
            copied=middle[i].copy().move_to(final[i]);self.play(TransformFromCopy(middle[i],copied),run_time=.4);self.hold(f'E06_transpose_final_factor_{i}_copied')
            self.play(ReplacementTransform(copied,final[i]),FadeOut(guide),run_time=.5);self.hold(f'E06_transpose_final_factor_{i}')
        self.play(Create(self.box(final)),run_time=.3);self.hold('E06_transpose_step_3')


    def application_two(self):
        self.page('تطبيق 2');self.prompt('إذا كان المعكوس المعطى كما يأتي، فأوجد معكوس المصفوفة A.')
        rhs=matrix(sm(135),size=36,h_buff=.4,v_buff=.3);lhs=math_parts('(','5',r'A^T',r')^{-1}','=',font_size=38)
        question=VGroup(lhs,rhs).arrange(RIGHT,buff=.3).move_to([0,-.15,0]);self.show(question);self.hold('APP02_question');self.countdown(center=np.array([0,-2.6,0]))
        self.clean(keep=(self.header,self.heading,question));self.active_definition=None
        self.play(question.animate.scale(.85).move_to([0,1.05,0]),run_time=.7);solution=self.solution_heading(.05)
        self.remove(*solution.get_family());self.add(solution);self.app_solution_heading=solution;self.hold('APP02_solution_start')
        rule=math_parts(r'(5A^T)^{-1}','=',r'\frac15',r'(A^{-1})^T',font_size=34).move_to([0,-.75,0])
        self.play(TransformFromCopy(lhs[:-1],rule[0]),FadeIn(rule[1]),run_time=.6)
        self.play(TransformFromCopy(lhs[1],rule[2]),run_time=.6);self.hold('APP02_reciprocal_five')
        self.show(rule[3]);self.hold('APP02_property')
        m=matrix(sm(135),size=31,h_buff=.32,v_buff=.25);left=math_parts(r'\frac15',r'(A^{-1})^T','=',font_size=32)
        equation=VGroup(left,m).arrange(RIGHT,buff=.3).move_to([0,-1.85,0]);self.play(TransformFromCopy(rule[2:],left[:2]),FadeIn(left[2]),TransformFromCopy(rhs,m),run_time=.7);self.hold('APP02_equate')
        multiplied=math_parts('5',r'\cdot',r'\frac15',r'(A^{-1})^T','=',font_size=32)
        factor=math_parts('5',r'\cdot',font_size=32)
        target_layout=VGroup(multiplied,factor,m.copy()).arrange(RIGHT,buff=.22).move_to([0,-1.85,0])
        self.play(ReplacementTransform(left,multiplied),m.animate.move_to(target_layout[2]),FadeIn(factor),run_time=.65);self.hold('APP02_multiply_both_sides_five')
        cross=VGroup(*[Line(multiplied[j].get_corner(DL),multiplied[j].get_corner(UR),color=DELETE,stroke_width=2) for j in [0,2]])
        self.play(Create(cross),run_time=.3);self.hold('APP02_cancel_five')
        scaled=matrix(sm(139,0),size=31,h_buff=.32,v_buff=.25);label=math_parts(r'(A^{-1})^T','=',font_size=32)
        unit=VGroup(label,scaled).arrange(RIGHT,buff=.3).move_to([0,-1.85,0])
        self.play(FadeOut(multiplied[:3]),FadeOut(cross),ReplacementTransform(multiplied[3:],label),factor.animate.move_to(scaled.get_center()).set_opacity(0),ReplacementTransform(m,scaled),run_time=.85)
        self.remove(*multiplied.get_family(),*factor.get_family());self.add(label)
        self.remove(*scaled.get_family());self.add(scaled);self.hold('APP02_scale_five')
        self.clean(keep=(self.header,self.heading,question,solution,scaled,label));self.remove(*unit.get_family());self.add(unit)
        self.play(unit.animate.move_to([-3.25,-1.85,0]),run_time=.65)
        inv=matrix(sm(139,1),size=31,h_buff=.32,v_buff=.25).move_to([3.25,-1.85,0]);self.transpose_copy(scaled,inv,time=.9);self.hold('APP02_transpose_flip')
        cap=self.reveal_matrix_tag(inv,r'A^{-1}',size=31,style='inline');self.play(Create(self.box(VGroup(cap,inv))),run_time=.3);self.hold('APP02_answer')


    def example_seven(self):
        inv=self.worked_inverse(143,E7_OPS,'E07_inv','مثال 7 — القوى السالبة',[1,1])
        unit=inv.answer_unit;original=self.latest_original_unit
        self.clean(keep=(self.header,self.heading,unit,original))
        self.play(unit.animate.move_to([3.3,.85,0]),original.animate.move_to([-3.3,.85,0]),run_time=.65);self.hold('E07_given')
        f=math(r'A^{-2}=(A^{-1})^2',37).move_to([0,-.35,0]);self.show(f);self.hold('E07_negative_power')
        left=matrix(sm(144),size=30,h_buff=.30,v_buff=.25);right=matrix(sm(144),size=30,h_buff=.30,v_buff=.25)
        product,c=self.product_grid(left,right,sm(145,2),(0,-1.55,0),-2.95,'E07_square',sources=(inv,inv))
        self.remove(*product.get_family());self.add(*product);self.tracked_layout_units=[('E07_retained_result',c)]
        self.play(Create(self.box(c)),run_time=.3);self.hold('E07_inverse_square')
        self.clean(keep=(self.header,self.heading,c));self.play(c.animate.move_to([3.25,-.45,0]),run_time=.65)
        cap=self.matrix_tag(c,r'A^{-2}',size=31,style='inline');a2,cap2=self.labelled(sm(146),'A^2',(-3.25,-.45,0),35);self.show(cap,a2,cap2)
        self.boxed_formula(r'A^2A^{-2}=I_2',(0,-2.6,0),42);self.hold('E07_check_powers')
