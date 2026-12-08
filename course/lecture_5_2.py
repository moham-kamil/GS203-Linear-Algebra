"""GS203 5-2 — Applications of Determinants. Scientific source: supplied Word."""
from pathlib import Path
import json,os
from manim import *
from lecture_framework.visual_system import ar,math,math_parts,ACCENT,COEFFICIENT,MUTED,WEIGHT_BOLD
from lecture_framework.matrix_components import matrix
from lecture_framework.determinant_teaching import determinant,det_tex
from lecture_framework.adjugate_teaching import exact_det
from lecture_framework.adjugate_revision import AdjugateRevisionBase
from lecture_framework.reduction import fraction_tex
ROOT=Path(__file__).resolve().parent
SOURCE=json.loads((ROOT/'source_sheets/Lecture_5_2_content.json').read_text())
def sm(p,k=0):return SOURCE[str(p)]['matrices'][k]
def wt(p):return SOURCE[str(p)]['text'].strip()
E1=sm(15);E2=sm(22);APP1=sm(27)
CR_A=[[1,0,2],[-3,4,6],[-1,-2,3]];CR_B=[[6],[30],[8]]
SYSTEM=r'\begin{cases}x+2z=6\\-3x+4y+6z=30\\-x-2y+3z=8\end{cases}'
RECIPROCAL=r'\begin{cases}\frac{2}{x_1}+\frac{3}{x_2}-\frac{1}{x_3}=5\\-\frac{1}{x_1}-\frac{1}{x_2}+\frac{4}{x_3}=9\\-\frac{1}{x_1}+\frac{1}{x_2}+\frac{1}{x_3}=4\end{cases}'
PARAMETER=r'\begin{cases}x+y-z=1\\2x+3y+az=3\\x+ay+3z=0\end{cases}'
HW_SYSTEMS=[r'\begin{cases}x-2y=3\\3x+y=2\end{cases}',r'\begin{cases}x-4y+z=6\\4x-y+2z=-1\\2x+2y-3z=-20\end{cases}']

class DeterminantApplicationsLecture(AdjugateRevisionBase):
    CHAPTER_AR='الباب الخامس — المحددات'
    LECTURE_AR='المحاضرة \u200e5-2\u200e';LECTURE_EN='Lecture 5-2'
    TITLE_AR='تطبيقات المحددات';TITLE_EN='Applications of Determinants'
    TITLE_AR_LINES=['تطبيقات','المحددات'];TITLE_EN_LINES=['Applications of','Determinants']
    SECTIONS=[('Introduction','formal_intro'),('Adjugate definition','adjugate_definition'),('Adjugate construction','adjugate_construction'),('Inverse formula','inverse_formula'),('Two by two inverse','two_by_two'),('Example 1','example_one'),('Example 2','example_two'),('Application 1','application_one'),('Cramer rule','cramer_rule'),('Cramer column replacement','cramer_diagram'),('Example 3','example_three'),('Methods comparison','methods_comparison'),('Exercises','exercises'),('Homework','homework')]
    def construct(self):
        self.persistent_inverse_rule=None;self.app_solution_heading=None;self.board_prompt=None
        selected=set(os.getenv('LECTURE_SECTION','').split(','))-{''}
        if selected and 'formal_intro' not in selected:self.header=self.header_template();self.add(self.header)
        for name,method in self.SECTIONS:
            if selected and method not in selected:continue
            self.next_section(name);getattr(self,method)()

    def statement(self,text,stage,y=1.45,size=29):
        p=self.text(text,y,size);self.show(p);self.hold(stage);return p

    def adjugate_definition(self):
        self.page('المصفوفة المرافقة')
        d=self.definition_text('لأي مصفوفة مربعة، المصفوفة المرافقة هي المصفوفة الناتجة عن أخذ محورة مصفوفة العوامل المرافقة لعناصرها.')
        self.show(d);self.hold('ADJ_definition')
        a=self.formula_line(r'A=[a_{ij}]_{n\times n}',.05,37);self.show(a);self.hold('ADJ_matrix_A')
        row=math_parts(r'C=[C_{ij}]',',',r'C_{ij}=(-1)^{i+j}M_{ij}',font_size=37).arrange(RIGHT,buff=.3).move_to([0,-1.05,0]);self.fit_width(row,12)
        self.show(row[0]);self.hold('ADJ_cofactor_matrix');self.show(row[1],row[2]);self.hold('ADJ_cofactor_formula')
        self.answer(r'\operatorname{adj}(A)=C^T','ADJ_formula',y=-2.4,size=42)

    def adjugate_construction(self):
        self.page('المصفوفة المرافقة')
        f=self.formula_line(r'C_{ij}=(-1)^{i+j}M_{ij}',1.55,32);self.show(f)
        a=matrix(sm(4),size=35,h_buff=.43,v_buff=.33).move_to([-3.8,-.1,0]);self.show(a);self.hold('ADJ_symbolic_given')
        c,cap=self.cofactor_matrix(a,'ADJ_symbolic',numeric=False,keep=(f,))
        adj,tag=self.adjugate_from_cofactors(c,'ADJ_symbolic',keep=(f,))
        self.answer(r'\operatorname{adj}(A)=[C_{ij}]^T','ADJ_symbolic_answer',y=-2.55,size=39)

    def inverse_formula(self):
        self.page('إيجاد المعكوس باستخدام المصفوفة المرافقة')
        d=self.definition_text('إذا كانت المصفوفة مربعة، فإنها تكون قابلة للعكس إذا وفقط إذا كان محددها لا يساوي صفرًا، وفي هذه الحالة يُعطى معكوسها بالعلاقة:')
        self.show(d);self.hold('INV_condition')
        self.answer(r'A^{-1}=\frac{1}{\det(A)}\operatorname{adj}(A),\qquad\det(A)\ne0','INV_formula',y=-.65,size=42)

    def two_by_two(self):
        self.page('معكوس مصفوفة من الدرجة الثانية')
        d=self.definition_text('إذا كانت المصفوفة من الدرجة الثانية قابلة للعكس، فإن معكوسها يُعطى مباشرة بالعلاقة:');self.show(d)
        a=matrix([['a','b'],['c','d']],size=42,h_buff=.55,v_buff=.45).move_to([-3.6,-.4,0]);tag=math('A=',34).next_to(a,LEFT,buff=.2)
        self.show(tag,a);self.hold('INV2_given');adj,label=self.shortcut_adjugate(a,'INV2',center=(3.6,-.4,0))
        guides=self.diagonal_guides(a);f=self.formula_line(r'\det(A)=ad-bc',-1.95,35);self.show(f);self.hold('INV2_determinant');self.play(FadeOut(guides),run_time=.2)
        self.answer(r'A^{-1}=\frac{1}{ad-bc}\begin{bmatrix}d&-b\\-c&a\end{bmatrix},\quad ad-bc\ne0','INV2_formula',y=-3.0,size=37)

    def worked_adjugate(self,values,prefix,det_calc,*,application=False,simplified=None):
        if application:
            self.page('تطبيق 1');q=self.question_line([('a','أوجد المعكوس الضربي للمصفوفة'),('m','A'),('a','باستخدام المصفوفة المرافقة.')]);unit,a=self.det_data(values,'A',(0,-.35,0),38)
            self.show(q,unit);self.hold(prefix+'_question');self.countdown(center=(0,-2.8,0))
            self.reframe(a);self.app_solution_heading=self.solution_heading(1.72)
        else:
            self.page('مثال 1 — إيجاد المعكوس بالمصفوفة المرافقة');unit,a=self.det_data(values,'A',(0,-.35,0),38);self.show(unit);self.hold(prefix+'_given')
        solution=self.app_solution_heading
        if not application:self.reframe(a)
        self.play(a.animate.move_to([-3.6,-.1,0]),run_time=.6)
        _,calculation,detval=self.evaluate_determinant(values,prefix+'_det',keep=tuple(x for x in (solution,) if x is not None))
        self.hold(prefix+'_det_calculation')
        condition=self.formula_line(r'\det(A)='+fraction_tex(detval)+r'\ne0',1.05 if application else 1.6,35)
        self.reframe(*([solution] if solution is not None else []),calculation)
        self.play(TransformFromCopy(calculation,condition),run_time=.6);self.hold(prefix+'_invertible')
        self.reframe(*([solution] if solution is not None else []),condition);self.show(a)
        c,cap=self.cofactor_matrix(a,prefix)
        adj,tag=self.adjugate_from_cofactors(c,prefix,keep=tuple(x for x in (solution,condition) if x is not None))
        inv=matrix(adj.values,size=33,h_buff=.40,v_buff=.30)
        name=math(r'A^{-1}=\frac{1}{'+fraction_tex(detval)+'}',34)
        row=VGroup(name,inv).arrange(RIGHT,buff=.20).move_to([0,-2.5,0]);self.fit_width(row,11.5)
        self.play(TransformFromCopy(adj,inv),FadeIn(name),run_time=.75);self.hold(prefix+'_inverse_substitution')
        if simplified is not None:
            result=matrix(simplified,size=34,h_buff=.44,v_buff=.30);label=math(r'A^{-1}=',34)
            final=VGroup(label,result).arrange(RIGHT,buff=.2).move_to(row)
            self.play(ReplacementTransform(row,final),run_time=.7);row=final
        self.play(Create(self.box(row)),run_time=.3);self.hold(prefix+'_answer');self.app_solution_heading=None

    def example_one(self):
        self.worked_adjugate(E1,'E01',r'\det(A)=2(6+6)+4(9+1)=24+40=64')

    def example_two(self):
        self.page('مثال 2 — إيجاد المعكوس بالمصفوفة المرافقة')
        unit,a=self.det_data(E2,'A',(-3.5,-.25,0),42);self.show(unit);self.hold('E02_given')
        guides=self.diagonal_guides(a)
        f,parts=self.progressive_line([r'\det(A)=',r'3(4)-5(-2)'],'E02_products',y=-1.85,size=37)
        f,parts=self.replace_line_part(f,parts,1,'22','E02_determinant',size=37);self.play(FadeOut(guides),run_time=.2)
        adj,label=self.shortcut_adjugate(a,'E02');self.hold('E02_adjugate')
        self.answer(r'A^{-1}=\frac1{22}\begin{bmatrix}4&-5\\2&3\end{bmatrix}','E02_answer',y=-2.95,size=37)

    def application_one(self):
        self.worked_adjugate(APP1,'APP01',r'\det(A)=(16+2)-6(8-1)+4(4+4)=8',application=True,simplified=[[r'\frac94',-2,r'-\frac{11}4'],[r'-\frac78',1,r'\frac98'],[1,-1,-1]])

    def cramer_rule(self):
        self.page('قاعدة كرامر لحل المنظومات الخطية')
        d=self.definition_text(wt(37));self.show(d);self.hold('CR_definition')
        self.answer(r'x_i=\frac{\det(A_i)}{\det(A)}=\frac{\Delta_i}{\Delta},\quad\det(A)\ne0,\quad i=1,\ldots,n','CR_formula',y=-.25,size=37)
        a=self.inline_question([('m',r'\det(A)'),('a','محدد مصفوفة المعاملات.')],27,31).to_edge(RIGHT,buff=.7).set_y(-1.6)
        b=self.inline_question([('m',r'\det(A_i)'),('a','محدد المصفوفة الناتجة عن استبدال العمود'),('m','i'),('a','بعمود الحدود المطلقة'),('m','B')],26,30).to_edge(RIGHT,buff=.7).set_y(-2.65)
        self.show(a);self.hold('CR_denominator');self.show(b);self.hold('CR_replacement_definition')

    def cramer_diagram(self):
        self.page('قاعدة كرامر لحل المنظومات الخطية')
        avalues=[[rf'a_{{{r+1}{c+1}}}' for c in range(3)] for r in range(3)];bvalues=[[rf'b_{{{r+1}}}'] for r in range(3)]
        a=determinant(avalues,size=32,h_buff=.45,v_buff=.32).move_to([-3.5,.25,0]);b=matrix(bvalues,size=32,h_buff=.4,v_buff=.32).move_to([3.65,.25,0])
        names=VGroup(math(r'\Delta=\det(A)',29).next_to(a,UP,buff=.15),math('B=',29).next_to(b,LEFT,buff=.2))
        self.show(a,b,names);self.hold('CR_diagram_given')
        for i in range(3):
            target=self.replaced_column(a,b,i,f'CR_D{i+1}',center=(-1.5,-2.1,0),size=32)
            name=math(rf'\Delta_{i+1}=',29).next_to(target,LEFT,buff=.2)
            ratio=math(rf'x_{i+1}=\frac{{\Delta_{i+1}}}{{\Delta}}',35).move_to([3.8,-2.1,0]);self.show(name,ratio);self.hold(f'CR_D{i+1}_ratio')
            self.play(FadeOut(target),FadeOut(name),FadeOut(ratio),run_time=.3)

    def example_three(self):
        self.page('مثال 3 — حل منظومة باستخدام قاعدة كرامر')
        system=math(SYSTEM,36).move_to([-3.7,-.1,0]);self.show(system);self.hold('E03_system')
        a=determinant(CR_A,size=35,h_buff=.4,v_buff=.32).move_to([3.2,-.1,0]);label=math(r'\Delta=',31).next_to(a,LEFT,buff=.2)
        pristine=a.copy();self.play(TransformFromCopy(system,a),FadeIn(label),run_time=.7);self.remove(*a.get_family());a=pristine;self.add(a);self.hold('E03_coefficient_determinant')
        _,result,value=self.evaluate_determinant(CR_A,'E03_D',lhs=r'\Delta',given=a)
        bank=[];positions=[-4.8,-1.6,1.6,4.8]
        top=math_parts(r'\Delta=','44',font_size=31).move_to([positions[0],1.55,0]);top=self.copy_pristine(result,top);bank.append(top);self.cramer_bank=bank;self.hold('E03_delta')
        for i,unknown in enumerate(['x','y','z']):
            self.reframe(*bank)
            source=determinant(CR_A,size=35,h_buff=.4,v_buff=.32).move_to([-3.5,-.1,0]);b=matrix(CR_B,size=33,h_buff=.4,v_buff=.3).move_to([3.65,-.1,0])
            names=VGroup(math(r'\Delta=',30).next_to(source,LEFT,buff=.2),math('B=',30).next_to(b,LEFT,buff=.2));self.show(source,b,names)
            target=self.replaced_column(source,b,i,f'E03_D{unknown}',center=(0,-1.85,0),size=35)
            _,result,value=self.evaluate_determinant(target.values,f'E03_D{unknown}',lhs=r'\Delta_'+unknown,keep=tuple(bank),given=target)
            top=math_parts(r'\Delta_'+unknown+'=',fraction_tex(value),font_size=31).move_to([positions[i+1],1.55,0])
            top=self.copy_pristine(result,top);bank.append(top);self.cramer_bank=bank;self.hold(f'E03_D{unknown}_calculation')
        self.reframe(*bank);answers=[r'-\frac{10}{11}',r'\frac{18}{11}',r'\frac{38}{11}'];numbers=['-40','72','152']
        for i,unknown in enumerate(['x','y','z']):
            y=.35-i*1.3
            symbolic=math(unknown+r'=\frac{\Delta_'+unknown+r'}{\Delta}=',35)
            numerator=math(numbers[i],34);denominator=math('44',34)
            fraction=VGroup(numerator,denominator).arrange(DOWN,buff=.13)
            bar=Line(LEFT*(fraction.width/2+.07),RIGHT*(fraction.width/2+.07),stroke_width=1.5).move_to(fraction.get_center());fraction.add(bar)
            answer=math('='+answers[i],35)
            row=VGroup(symbolic,fraction,answer).arrange(RIGHT,buff=.2).move_to([0,y,0])
            self.show(symbolic,bar);self.play(TransformFromCopy(bank[i+1][1],numerator),TransformFromCopy(bank[0][1],denominator),run_time=.75);self.hold(f'E03_ratio_{i+1}_substitution')
            self.show(answer);self.play(Create(self.box(answer)),run_time=.3);self.hold(f'E03_ratio_{i+1}')
        self.hold('E03_answer')

    def methods_comparison(self):
        self.page('مقارنة بين طرق حل المنظومات الخطية')
        for title,x in [('الطريقة',4.7),('الشروط',0),('حالات الحل',-4.7)]:self.show(ar(title,29,ACCENT,WEIGHT_BOLD).move_to([x,1.5,0]));self.hold('CMP_header_'+str(x))
        line=Line([-6.3,1.1,0],[6.3,1.1,0],color=MUTED,stroke_opacity=.5);self.show(line)
        for i,(method,condition,kind) in enumerate([('الاختزال',r'm\times n','جميع الحالات'),('المعكوس الضربي',r'n\times n','حل وحيد'),('قاعدة كرامر',r'n\times n','حل وحيد')]):
            y=.4-i*1.25
            method_label=ar(method,27).move_to([4.7,y,0]);kind_label=ar(kind,27).move_to([-4.7,y,0])
            self.show(method_label);self.show(kind_label)
            c=math(condition,31).move_to([0,y,0]);self.show(c)
            if i:
                f=math(r'\det(A)\ne0\ \Longleftrightarrow\ \operatorname{rank}(A)=n',25).move_to([0,y-.4,0]);self.show(f)
            self.hold(f'CMP_row_{i+1}')

    def exercises(self):
        self.board_intro()
        self.manual_question('تمرين 1','أوجد المعكوس بالمصفوفة المرافقة:','EX01_question',lambda q:self.under_question(q,self.det_data(sm(60),'A',size=35)[0]))
        self.manual_question('تمرين 2','حل المنظومة الآتية باستخدام قاعدة كرامر:','EX02_question',lambda q:self.under_question(q,math(RECIPROCAL,34),buff=.28))
        self.manual_question('تمرين 3',[('a','حدد قيم'),('m','a'),('a','التي تكون عندها المنظومة ذات حل وحيد، أو أكثر من حل، أو بلا حل:')],'EX03_question',lambda q:self.under_question(q,math(PARAMETER,34),buff=.3))

    def homework(self):
        self.restore_header();self.page('الواجب المنزلي');self.hold('HW_heading')
        lam=[[r'\lambda-4',0,0],[0,r'\lambda',2],[0,3,r'\lambda-1']]
        self.manual_question('واجب 1',[('a','حدد قيم'),('m',r'\lambda'),('a','التي تكون عندها المصفوفة قابلة للعكس:')],'HW01_question',lambda q:self.under_question(q,self.det_data(lam,'A',size=35)[0]),simultaneous=True)
        self.manual_question('واجب 2','أوجد المعكوس باستخدام المصفوفة المرافقة:','HW02_question',lambda q:self.under_question(q,self.det_data(sm(116,0),'A',size=35)[0],math(',',32),self.det_data(sm(116,1),'B',size=35)[0]),simultaneous=True)
        self.manual_question('واجب 3','حل المنظومات الآتية باستخدام قاعدة كرامر:','HW03_question',lambda q:self.under_question(q,math(HW_SYSTEMS[0],34),math(',',32),math(HW_SYSTEMS[1],34)),simultaneous=True)
