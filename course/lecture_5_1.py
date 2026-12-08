"""GS203 5-1 — Determinants and Their Properties.
Scientific authority: source_sheets/Lecture_5_1.docx. Prior lectures unchanged.
"""
from pathlib import Path
import os,json
from fractions import Fraction
from manim import *
from lecture_framework.visual_system import ar,math,math_parts,ACCENT,WARM,COEFFICIENT,MUTED,DELETE,WEIGHT_BOLD
from lecture_framework.matrix_components import matrix
from lecture_framework.determinant_teaching import determinant,det_tex,EntryDeterminant
from lecture_framework.determinant_revision_r3 import DeterminantRevisionR3Base

ROOT=Path(__file__).resolve().parent
SOURCE=json.loads((ROOT/'source_sheets/Lecture_5_1_content.json').read_text())
def sm(p,k=0):return SOURCE[str(p)]['matrices'][k]
def wt(p):return SOURCE[str(p)]['text'].strip()
SYMBOLIC=[['a','b','c'],['d','e','f'],['g','h','i']]
EX2=sm(24);APP1=sm(54);EX5=sm(120);APP3=sm(125)

class DeterminantsLecture(DeterminantRevisionR3Base):
    CHAPTER_AR='الباب الخامس — المحددات'
    LECTURE_AR='المحاضرة \u200e5-1\u200e';LECTURE_EN='Lecture 5-1'
    TITLE_AR='المحددات وخواصها';TITLE_EN='Determinants'
    TITLE_AR_LINES=['المحددات وخواصها'];TITLE_EN_LINES=['Determinants']
    SECTIONS=[('Introduction','formal_intro'),('Definition','definition'),('Second order','second_order'),('Example 1','example_one'),
        ('Sarrus rule','sarrus_rule'),('Example 2','example_two'),('Cofactors','cofactors'),('Cofactor diagram','cofactor_diagram'),
        ('Example 3','example_three'),('Application 1','application_one'),('Determinant properties','properties'),
        ('Zero determinant','zero_properties'),('Example 4','example_four'),('Application 2','application_two'),
        ('Elementary operations','elementary_method'),('Example 5','example_five'),('Application 3','application_three'),
        ('Exercises','exercises'),('Homework','homework')]

    def construct(self):
        self.persistent_inverse_rule=None;self.app_solution_heading=None;self.board_prompt=None
        section=os.getenv('LECTURE_SECTION','');selected=set(section.split(',')) if section else set()
        if selected and 'formal_intro' not in selected:self.header=self.header_template();self.add(self.header)
        for title,method in self.SECTIONS:
            if selected and method not in selected:continue
            self.next_section(title);getattr(self,method)()

    def statement(self,text,stage,y=1.5,size=29):
        p=self.text(text,y,size);self.show(p);self.hold(stage);return p

    def definition(self):
        self.page('تعريف المحدد')
        definition=self.definition_text('المحدد هو كمية قياسية ترتبط بالمصفوفة المربعة.');self.show(definition);self.hold('DEF_scalar')
        values=[[r'a_{11}',r'a_{12}',r'\cdots',r'a_{1n}'],[r'a_{21}',r'a_{22}',r'\cdots',r'a_{2n}'],[r'\vdots',r'\vdots',r'\ddots',r'\vdots'],[r'a_{n1}',r'a_{n2}',r'\cdots',r'a_{nn}']]
        a=matrix(values,size=31,h_buff=.37,v_buff=.27).move_to([.5,-.65,0]);cap=math('A=',34).next_to(a,LEFT,buff=.2)
        order=math(r'n\times n',24).next_to(a,DOWN,buff=.2);self.show(cap,a,order);self.hold('DEF_matrix_A')
        d=determinant(values,size=31,h_buff=.37,v_buff=.27).move_to(a);newcap=math(r'\det(A)=|A|=',34).next_to(d,LEFT,buff=.2)
        self.play(ReplacementTransform(a,d),ReplacementTransform(cap,newcap),run_time=.75);self.hold('DEF_general');self.hold('DEF_notation')
        self.page('تعريف المحدد');self.statement(wt(4),'DEF_methods_intro',1.45,28)
        data=[[['a','b'],['c','d']],SYMBOLIC,values]
        for k,(vals,x,label) in enumerate(zip(data,[-4.35,0,4.35],['','طريقة الأقطار','مفكوك العوامل المرافقة'])):
            det=determinant(vals,size=32 if k<2 else 26,h_buff=.30,v_buff=.24).move_to([x,-.5,0]);self.show(det)
            if label:self.show(ar(label,25,ACCENT,WEIGHT_BOLD).move_to([x,-2.45,0]))
            self.hold(f'DEF_method_{k+1}')


    def second_order(self):
        self.page('محدد مصفوفة من الدرجة الثانية')
        d=self.definition_text(wt(9));self.show(d);self.hold('D2_definition')
        values=[['a','b'],['c','d']];group,m=self.det_data(values,center=(-3.5,-.3,0),size=43)
        det=determinant(values,size=43,h_buff=.6,v_buff=.48).move_to([3,-.3,0])
        self.show(group);self.play(TransformFromCopy(m,det),run_time=.7);self.hold('D2_matrix_to_det')
        f=math_parts(r'\det(A)=','a','d','-','b','c',font_size=40).move_to([0,-2.2,0]);self.show(f[0])
        for k,indices,color in [(0,[(0,0),(1,1)],ACCENT),(1,[(0,1),(1,0)],WARM)]:
            cells=[det.cell(*x) for x in indices];guide=Line(cells[0].get_center(),cells[1].get_center(),color=color,stroke_width=3).set_z_index(-1)
            self.play(Create(guide),run_time=.3)
            targets=f[1:3] if k==0 else f[4:6]
            self.play(*[TransformFromCopy(a,b) for a,b in zip(cells,targets)],*([FadeIn(f[3])] if k else []),run_time=.65)
            self.hold(f'D2_diagonal_{k+1}');self.play(FadeOut(guide),run_time=.2)
        self.play(Create(self.box(f)),run_time=.3);self.hold('D2_formula')

    def example_one(self):
        self.page('مثال 1 — حساب محدد من الدرجة الثانية')
        for k,(name,result) in enumerate([('A',14),('B',0),('C',-6)]):
            self.page('مثال 1 — حساب محدد من الدرجة الثانية')
            values=sm(13,k);group,m=self.det_data(values,name,(-3.5,-.4,0),40)
            det=determinant(values,size=40,h_buff=.5,v_buff=.4).move_to([3.0,-.4,0]);self.show(group)
            self.play(TransformFromCopy(m,det),run_time=.65);self.hold(f'E01_{name}_given')
            f=self.formula_line(r'\det('+name+')='+str(values[0][0])+'('+str(values[1][1])+')-('+str(values[0][1])+')('+str(values[1][0])+')',-2.0,36)
            main=Line(det.cell(0,0).get_center(),det.cell(1,1).get_center(),color=ACCENT,stroke_width=3).set_z_index(-1)
            cross=Line(det.cell(0,1).get_center(),det.cell(1,0).get_center(),color=WARM,stroke_width=3).set_z_index(-1)
            self.play(Create(main),Create(cross),TransformFromCopy(det.entries,f),run_time=.75);self.hold(f'E01_{name}_products')
            self.play(FadeOut(main),FadeOut(cross),run_time=.2)
            self.answer(r'\det('+name+')='+str(result),f'E01_{name}_answer')

    def sarrus_rule(self):
        self.page('محدد مصفوفة من الدرجة الثالثة — طريقة الأقطار')
        self.statement(wt(18),'SAR_definition',1.45,28)
        self.sarrus(SYMBOLIC,'SAR',center=(-2.8,-.95,0))
        self.hold('SAR_method_complete')

    def example_two(self):
        self.page('مثال 2 — حساب محدد من الدرجة الثالثة')
        group,m=self.det_data(EX2,'A',(0,.1,0),38);self.show(group);self.hold('E02_given')
        self.reframe(m);self.sarrus(EX2,'E02_SAR',numeric=True,center=(-2.8,-.1,0),result=-1,given=m)


    def cofactors(self):
        self.page('مفكوك العوامل المرافقة');definition=self.statement(wt(33),'COF_definition',1.35,28)
        d=determinant(SYMBOLIC,size=37,h_buff=.4,v_buff=.32).move_to([0,-.5,0]);self.show(d);self.hold('COF_start_determinant')
        self.reframe(d);self.play(d.animate.move_to([-3.6,-.25,0]),run_time=.6)
        f=math_parts(r'C_{ij}','=',r'(-1)^{i+j}',r'M_{ij}',font_size=39).move_to([2.5,.8,0]);self.show(f);self.hold('COF_cofactor')
        captions=['العامل المرافق للعنصر','إشارة موضع العنصر','المحدد الأصغر بعد حذف الصف والعمود']
        for k,(index,label) in enumerate(zip([0,2,3],captions)):
            guide=self.box(f[index],COEFFICIENT,buff=.1);caption=ar(label,26,ACCENT).move_to([2.3,-.25,0]);self.fit_width(caption,6.7)
            self.play(Create(guide),FadeIn(caption),run_time=.3);self.hold(f'COF_part_{k+1}')
            if k==1:
                originals=[cell.copy() for cell in d.entries]
                signs=[math('+' if (r+c)%2==0 else '-',31,COEFFICIENT).move_to(d.cell(r,c)) for r in range(3) for c in range(3)]
                self.play(*[Transform(cell,sign) for cell,sign in zip(d.entries,signs)],run_time=.55);self.hold('COF_checkerboard')
                self.play(*[Transform(cell,old) for cell,old in zip(d.entries,originals)],run_time=.5)
            if k==2:
                minor,unit,guides=self.minor_copy(d,0,1,'COF_demo',center=(2.8,-2.0,0));self.hold('COF_minor_definition');self.play(FadeOut(unit),FadeOut(guides),run_time=.25)
            self.play(FadeOut(guide),FadeOut(caption),run_time=.2)
        self.end_selection()
        self.play(f.animate.move_to([0,1.45,0]),run_time=.6);self.hold('COF_rule_ready')
        self.cofactor_example=d;self.cofactor_rule=f


    def cofactor_diagram(self):
        if not hasattr(self,'cofactor_example'):
            self.page('مفكوك العوامل المرافقة');self.cofactor_rule=self.formula_line(r'C_{ij}=(-1)^{i+j}M_{ij}',1.45,36);self.show(self.cofactor_rule)
            self.cofactor_example=determinant(SYMBOLIC,size=37,h_buff=.4,v_buff=.32).move_to([-3.6,-.25,0]);self.show(self.cofactor_example)
        self.expansion(SYMBOLIC,'row',0,'CG',given=self.cofactor_example,keep=(self.cofactor_rule,))
        self.page('مفكوك العوامل المرافقة')
        law=math_parts(r'C_{ij}','=',r'(-1)^{i+j}',r'M_{ij}',font_size=38).move_to([0,1.15,0]);self.show(law);self.play(Create(self.box(law)),run_time=.3);self.hold('COF_summary_cofactor')
        seed=math(r'(-1)^{i+j}',38,COEFFICIENT).move_to([0,-.3,0]);self.play(TransformFromCopy(law[2],seed),run_time=.6);self.hold('COF_sign_seed')
        signs=[['+','-','+','-',r'\cdots'],['-','+','-','+',r'\cdots'],['+','-','+','-',r'\cdots'],['-','+','-','+',r'\cdots'],[r'\vdots',r'\vdots',r'\vdots',r'\vdots',r'\ddots']]
        board=determinant(signs,size=28,h_buff=.35,v_buff=.18).move_to([0,-1.4,0]);self.play(ReplacementTransform(seed,board),run_time=.7);self.hold('COF_sign_table');self.play(FadeOut(board),run_time=.35)
        for tex,caption,y,stage in [(r'\det(A)=\sum_{j=1}^{n}a_{ij}C_{ij}','الفك بالنسبة إلى صف',-.7,'COF_row_formula'),(r'\det(A)=\sum_{i=1}^{n}a_{ij}C_{ij}','الفك بالنسبة إلى عمود',-2.3,'COF_column_formula')]:
            f=math(tex,37).move_to([-1.4,y,0]);box=self.box(f);label=ar(caption,26,ACCENT).move_to([3.4,y,0])
            self.show(f,label);self.play(Create(box),run_time=.3);self.hold(stage)


    def example_three(self):
        self.page('مثال 3 — حساب محدد بمفكوك العوامل المرافقة')
        rule=self.formula_line(r'C_{ij}=(-1)^{i+j}M_{ij}',1.45,33);self.show(rule)
        self.expansion(EX2,'row',0,'E03',numeric=True,keep=(rule,),arithmetic_tex=r'3(8-12)-(4-15)=-12+11=-1',answer_tex=r'\det(A)=-1')


    def application_one(self):
        self.page('تطبيق 1');q=self.text(wt(53),1.65,29)
        d=determinant(APP1,size=36,h_buff=.43,v_buff=.30).move_to([0,-.45,0]);self.show(q,d);self.hold('APP01_question');self.countdown(center=(0,-2.8,0))
        self.reframe(d);solution=self.solution_heading(1.72);self.app_solution_heading=solution
        self.play(d.animate.move_to([-3.8,-.45,0]),run_time=.6)
        self.begin_selection(d,'column',1,'APP01_first');self.hold('APP01_selected_column')
        minor,unit,guides=self.minor_copy(d,1,1,'APP01_first',center=(3.1,-.45,0))
        relation=self.formula_line(r'\det(A)=1'+det_tex(minor.values),-2.65,32);self.play(TransformFromCopy(unit,relation),run_time=.65);self.hold('APP01_first_expansion')
        self.reframe(solution,minor);self.play(minor.animate.move_to([-3.8,-.45,0]),run_time=.6)
        self.begin_selection(minor,'column',1,'APP01_second');self.hold('APP01_second_column')
        small,small_unit,guides=self.minor_copy(minor,1,1,'APP01_second',center=(3.1,-.45,0))
        self.staged_small_result(small,'APP01',[r'\det(A)=','(-2)',det_tex(small.values)],'(1+2)','3',r'\det(A)=-6')
        self.end_selection();self.app_solution_heading=None


    def property_intro(self,number,text):
        self.page('خواص المحددات')
        return self.statement(str(number)+' — '+text,f'P{number:02d}_statement',1.4,28)

    def properties(self):
        d=self.property_intro(1,wt(63))
        a=matrix([['a','b'],['c','d']],size=39,h_buff=.55,v_buff=.42).move_to([-3.2,-.5,0]);at=matrix([['a','c'],['b','d']],size=39,h_buff=.55,v_buff=.42).move_to([3.2,-.5,0])
        self.show(a);self.transpose_copy(a,at);self.hold('P01_transpose')
        guides=VGroup(self.diagonal_guides(a),self.diagonal_guides(at))
        left=self.formula_line(r'\det(A)=ad-bc',-1.7,32).set_x(-3.2);right=self.formula_line(r'\det(A^T)=ad-bc',-1.7,32).set_x(3.2)
        self.show(left,right);self.hold('P01_diagonal_products');self.play(FadeOut(guides),run_time=.2);self.answer(r'\det(A^T)=\det(A)','P01_result')
        self.property_operation(2,wt(65),[['a','b'],['c','d']],[['a','b'],['c+2a','d+2b']],(r'R_2\to R_2+2R_1','add',1,0,None),r'\det(B)=a(d+2b)-b(c+2a)=ad-bc',r'\det(A)=\det(B)')
        self.property_operation(3,wt(67),[['a','b'],['c','d']],[['c','d'],['a','b']],(r'R_1\leftrightarrow R_2','swap',0,1,None),r'\det(B)=bc-ad=-(ad-bc)',r'\det(A)=-\det(B)')
        definition=self.property_intro(4,wt(69))
        types=[[[r'a_{11}',0,0],[0,r'a_{22}',0],[0,0,r'a_{33}']],[[r'a_{11}',r'a_{12}',r'a_{13}'],[0,r'a_{22}',r'a_{23}'],[0,0,r'a_{33}']],[[r'a_{11}',0,0],[r'a_{21}',r'a_{22}',0],[r'a_{31}',r'a_{32}',r'a_{33}']]]
        matrices=VGroup(*[determinant(v,size=30,h_buff=.28,v_buff=.25) for v in types]).arrange(RIGHT,buff=1).move_to([0,-.65,0]);self.show(matrices)
        zeros=VGroup(*[self.box(m.cell(r,c),DELETE,buff=.055) for m in matrices for r in range(3) for c in range(3) if m.values[r][c]=='0'])
        self.play(Create(zeros),run_time=.4);self.hold('P04_zero_triangles')
        diagonals=VGroup(*[self.box(m.cell(i,i),ACCENT,buff=.055) for m in matrices for i in range(3)])
        self.play(Create(diagonals),run_time=.35);self.hold('P04_diagonals')
        f,box=self.answer(r'\det(A)=a_{11}a_{22}\cdots a_{nn}','P04_product',y=-2.45,size=36)
        self.reframe(definition)
        specials=[[[1,0,0],[0,1,0],[0,0,1]],[[0,0,0],[0,0,0],[0,0,0]],[['c',0,0],[0,'c',0],[0,0,'c']]]
        ms=VGroup(*[determinant(v,size=33,h_buff=.35,v_buff=.28) for v in specials]).arrange(RIGHT,buff=1.5).move_to([0,-.45,0]);self.show(ms)
        markers=VGroup(*[self.box(m.cell(i,i),ACCENT,buff=.06) for m in ms for i in range(3)]);self.play(Create(markers),run_time=.35)
        for m,tex in zip(ms,[r'\det(I_3)=1',r'\det(O_3)=0',r'\det(cI_3)=c^3']):self.show(math(tex,31).next_to(m,DOWN,buff=.35))
        self.hold('P04_special_examples');self.answer(r'\det(I_n)=1,\quad\det(O_n)=0,\quad\det(cI_n)=c^n','P04_special',y=-3.15,size=32)
        self.scalar_properties()
        self.property_intro(7,wt(76));f=self.formula_line(r'\det(AB)=\det(A)\det(B)',.55,36);self.show(f);self.play(Create(self.box(f)),run_time=.3);self.hold('P07_product')
        product=math_parts(r'\det(\underbrace{AA\cdots A}_{k})','=',r'\det(A)',r'\cdot',r'\det(A)',r'\cdots',r'\det(A)',font_size=36).move_to([0,-1.0,0]);self.fit_width(product,12)
        self.show(product[0]);self.hold('P07_repeated_product')
        for i in range(1,len(product)):
            self.play(TransformFromCopy(product[0],product[i]),run_time=.35)
        self.hold('P07_distribute_repeated')
        result=math_parts(r'\det(A^k)','=',r'[\det(A)]^k',font_size=36).move_to([0,-2.6,0])
        left=self.box(product[0],COEFFICIENT,buff=.08);right=self.box(product[2:],ACCENT,buff=.08);self.play(Create(left),Create(right),run_time=.3)
        self.play(TransformFromCopy(product[0],result[0]),TransformFromCopy(product[1],result[1]),TransformFromCopy(product[2:],result[2]),run_time=.7)
        self.play(Create(self.box(result)),run_time=.3);self.hold('P07_power');self.play(FadeOut(left),FadeOut(right),run_time=.2)
        self.property_intro(8,'إذا كانت المصفوفة قابلة للعكس، فإن:')
        formula=self.formula_line(r'\det(A^{-1})=\frac{1}{\det(A)}',.3,39);self.show(formula);self.play(Create(self.box(formula)),run_time=.3);self.hold('P08_inverse')
        proof=math_parts(r'\det(A)\det(A^{-1})','=',r'\det(AA^{-1})','=',r'\det(I_n)','=','1',font_size=31).move_to([0,-1.4,0]);self.fit_width(proof,12)
        self.show(proof[:3]);self.hold('P08_product_proof');self.play(TransformFromCopy(proof[2],proof[4]),FadeIn(proof[3]),run_time=.55);self.hold('P08_identity_proof');self.show(proof[5:]);self.hold('P08_one')
        self.property_intro(9,wt(81))
        for k,(original_values,first_values,second_values,row,y) in enumerate([([['a+u','b+v'],['c','d']],[['a','b'],['c','d']],[['u','v'],['c','d']],0,-.35),([['a','b'],['c+u','d+v']],[['a','b'],['c','d']],[['a','b'],['u','v']],1,-2.45)]):
            a=determinant(original_values,size=34,h_buff=.4,v_buff=.32).move_to([-4,y,0]);b=determinant(first_values,size=34,h_buff=.4,v_buff=.32).move_to([0,y,0]);c=determinant(second_values,size=34,h_buff=.4,v_buff=.32).move_to([4,y,0]);self.show(a)
            g=self.operation_box(a,row,ACCENT);self.play(Create(g),run_time=.25)
            self.play(TransformFromCopy(a,b),TransformFromCopy(a,c),FadeIn(math('=',31).move_to([-1.9,y,0])),FadeIn(math('+',31).move_to([2,y,0])),run_time=.7)
            highlights=VGroup(self.operation_box(b,row,ACCENT),self.operation_box(c,row,ACCENT));self.play(Create(highlights),run_time=.25);self.hold('P09_split' if k==0 else 'P09_second_row_split')


    def property_operation(self,num,text,values,final_values,op,calc,answer):
        self.property_intro(num,text)
        a=determinant(values,size=39,h_buff=.5,v_buff=.42).move_to([-3.3,-.6,0]);b=determinant(final_values,size=39,h_buff=.5,v_buff=.42).move_to([3.1,-.6,0]);self.show(a)
        result,guides=self.copy_and_operate(a,b,op,f'P{num:02d}_step_1',ghost_y=-2.9);self.play(FadeOut(guides),run_time=.25)
        dg=self.diagonal_guides(b)
        f=self.formula_line(calc,-1.95,32);self.show(f);self.hold(f'P{num:02d}_calculation');self.play(FadeOut(dg),run_time=.2)
        self.answer(answer,f'P{num:02d}_result',y=-3.1,size=35)


    def scalar_properties(self):
        self.property_intro(5,'عند ضرب عدد حقيقي في محدد، يتم ضربه في صف واحد أو عمود واحد فقط.')
        variants=[[['ka','kb'],['c','d']],[['a','b'],['kc','kd']],[['ka','b'],['kc','d']],[['a','kb'],['c','kd']]]
        initial=math('k',32);d=determinant([['a','b'],['c','d']],size=31,h_buff=.30,v_buff=.27);base=VGroup(initial,d).arrange(RIGHT,buff=.12)
        pieces=[base];dets=[d]
        for v in variants:
            det=determinant(v,size=31,h_buff=.30,v_buff=.27);dets.append(det);pieces.extend([math('=',30),det])
        row=VGroup(*pieces).arrange(RIGHT,buff=.17);self.fit_width(row,12);row.move_to([0,-.6,0]);self.show(base)
        for k in range(1,len(pieces),2):self.play(FadeIn(pieces[k]),TransformFromCopy(d,pieces[k+1]),run_time=.6);self.hold(f'P05_variant_{(k+1)//2}')
        gs=VGroup(*[self.diagonal_guides(m) for m in dets]);self.answer(r'=k(ad-bc)','P05_result',y=-2.5,size=36);self.play(FadeOut(gs),run_time=.2)
        self.property_intro(6,'عند سحب عامل مشترك من كل صف من صفوف المحدد، يخرج العامل مرفوعًا إلى درجة المحدد.')
        a=determinant([['ka','kb','kc'],['kd','ke','kf'],['kg','kh','ki']],size=35,h_buff=.38,v_buff=.30).move_to([.6,-.4,0]);self.show(a);self.hold('P06_all_scaled')
        states=[[['a','b','c'],['kd','ke','kf'],['kg','kh','ki']],[['a','b','c'],['d','e','f'],['kg','kh','ki']],SYMBOLIC]
        factor=None
        for r,values in enumerate(states):a,factor=self.extract_row_factor(a,r,values,'k',f'P06_factor_{r+1}',factor_label=factor,cumulative='k' if r==0 else 'k^'+str(r+1))
        self.answer(r'\det(kA)=k^n\det(A)','P06_result',y=-2.8,size=39)


    def zero_properties(self):
        if self.heading is not None:
            self.clean(keep=(self.header,self.heading));target=ar('حالات انعدام المحدد',32,ACCENT,WEIGHT_BOLD).to_edge(RIGHT,buff=.68).set_y(2.25)
            self.play(Transform(self.heading,target),run_time=.6);self.inverse_page_title='حالات انعدام المحدد'
        else:self.page('حالات انعدام المحدد')
        for k,(text,values,relation) in enumerate([(wt(84),sm(86,0),r'C_3=0'),(wt(88),sm(90,0),r'R_3=3R_1'),(wt(95),sm(97,0),r'R_3=3R_1+R_2')],1):
            self.page('حالات انعدام المحدد');definition=self.statement(text,f'ZERO{k}_definition',1.4,28)
            d=determinant(values,size=35,h_buff=.4,v_buff=.3).move_to([-3.6,-.45,0] if k<3 else [-4.5,-.45,0]);self.show(d)
            if k==1:
                guide=self.operation_box(d,2,DELETE,column=True);self.play(Create(guide),run_time=.3)
                self.show(math(relation,37).move_to([3,-.45,0]));self.hold('ZERO1_relation')
                self.reframe();self.show(self.formula_line(relation,1.45,32));self.sarrus(values,'ZERO1_SAR',numeric=True,center=(-2.8,-.1,0),result=0,reason=relation);self.hold('ZERO1_answer');continue
            if k==2:
                guides=VGroup(self.operation_box(d,0,ACCENT),self.operation_box(d,2,WARM));self.play(Create(guides),run_time=.3);self.hold('ZERO2_proportional_rows')
                copied=determinant(values,size=35,h_buff=.4,v_buff=.3).move_to([3.2,-.45,0]);eq=math('=',34).move_to([-.1,-.45,0]);self.play(TransformFromCopy(d,copied),FadeIn(eq),run_time=.6)
                normal,factor=self.extract_row_factor(copied,2,sm(90,1),'3','ZERO2_repeated_rows')
                equal=VGroup(self.operation_box(normal,0,ACCENT),self.operation_box(normal,2,ACCENT));self.play(Create(equal),run_time=.3)
                self.show(self.formula_line(relation,-2.2,35));self.hold('ZERO2_relation');self.answer(r'\det(A)=3(0)=0','ZERO2_property_zero',y=-3.2,size=34)
            else:
                selected=self.operation_box(d,2,ACCENT);self.play(Create(selected),run_time=.25)
                first_values=[values[0],values[1],sm(90,0)[2]];second_values=sm(97,2)
                first=determinant(first_values,size=35,h_buff=.4,v_buff=.3).move_to([-.6,-.45,0]);second=determinant(second_values,size=35,h_buff=.4,v_buff=.3).move_to([3.8,-.45,0])
                eq=math('=',34).move_to([-2.55,-.45,0]);plus=math('+',34).move_to([1.6,-.45,0]);self.play(TransformFromCopy(d,first),TransformFromCopy(d,second),FadeIn(eq),FadeIn(plus),run_time=.75)
                hs=VGroup(self.operation_box(first,2,ACCENT),self.operation_box(second,2,ACCENT));self.play(Create(hs),run_time=.25);self.hold('ZERO3_split');self.play(FadeOut(hs),run_time=.2)
                normal,factor=self.extract_row_factor(first,2,sm(97,1),'3','ZERO3_extract_three')
                identical=VGroup(self.operation_box(normal,0,ACCENT),self.operation_box(normal,2,ACCENT),self.operation_box(second,1,WARM),self.operation_box(second,2,WARM));self.play(Create(identical),run_time=.3)
                zeros=self.formula_line(r'=3(0)+0=0',-2.2,35);self.show(zeros);self.hold('ZERO3_two_zero_determinants')
                self.answer(relation,'ZERO3_relation',y=-3.2,size=35)
            self.reframe()
            proof_rule=self.formula_line(relation,1.45,32);self.show(proof_rule)
            self.sarrus(values,f'ZERO{k}_SAR',numeric=True,center=(-2.8,-.1,0),result=0,reason=relation)
            self.hold(f'ZERO{k}_answer')


    def example_four(self):
        title='مثال 4 — استخدام قيمة محدد معلوم'
        for k,p in enumerate([104,105,106],1):
            self.page(title)
            refdet=determinant(SYMBOLIC,size=25,h_buff=.25,v_buff=.2)
            reference=VGroup(math(r'\det(A)=',25),refdet,math('=-6',28)).arrange(RIGHT,buff=.15).move_to([-3.05,1.1,0])
            requested=determinant(sm(p,0),size=27,h_buff=.27,v_buff=.22);requested.entries.set_color(COEFFICIENT)
            req=VGroup(math(r'\Delta=',29,COEFFICIENT),requested,math('=?',29,COEFFICIENT)).arrange(RIGHT,buff=.16).move_to([3.05,1.1,0])
            self.show(reference);self.show(req);self.hold(f'E04_{k}_given')
            current=determinant(sm(p,0),size=35,h_buff=.38,v_buff=.30).move_to([0,-1.05,0]);self.play(TransformFromCopy(requested,current),run_time=.65)
            if k==1:
                self.play(current.animate.move_to([-3.3,-1.0,0]),run_time=.45)
                final=determinant(SYMBOLIC,size=35,h_buff=.38,v_buff=.30).move_to([3.0,-1.0,0])
                final,guides=self.copy_and_operate(current,final,(r'R_1\leftrightarrow R_3','swap',0,2,None),'E04_1_step_1',ghost_y=-3.3)
                self.play(FadeOut(guides),run_time=.2)
                self.play(FadeOut(self.latest_result_indices),run_time=.2);self.show(math('-1',33,COEFFICIENT).next_to(final,LEFT,buff=.2));self.hold('E04_1_rule');self.answer(r'\Delta=-\det(A)=-(-6)=6','E04_1_answer',y=-3.25,size=34)
            elif k==2:
                factors=None
                stages=[[SYMBOLIC[0],sm(p,0)[1],sm(p,0)[2]],[SYMBOLIC[0],SYMBOLIC[1],sm(p,0)[2]],SYMBOLIC]
                for row,(factor,vals,cumulative) in enumerate(zip(['3','-1','4'],stages,['3',r'(3)(-1)',r'(3)(-1)(4)'])):
                    current,factors=self.extract_row_factor(current,row,vals,factor,f'E04_2_factor_{row+1}',factor_label=factors,cumulative=cumulative)
                match=self.box(current,ACCENT,buff=.1);self.play(Create(match),run_time=.3);self.hold('E04_2_matches_A')
                self.hold('E04_2_rule')
                self.answer(r'\Delta=(3)(-1)(4)(-6)=72','E04_2_answer',y=-3.25,size=35)
            else:
                self.play(current.animate.move_to([-4.35,-1.05,0]),run_time=.45)
                first=determinant(SYMBOLIC,size=33,h_buff=.34,v_buff=.28).move_to([-.15,-1.05,0]);second=determinant(sm(106,2),size=33,h_buff=.34,v_buff=.28).move_to([4.0,-1.05,0])
                self.play(TransformFromCopy(current,first),TransformFromCopy(current,second),FadeIn(math('=',32).move_to([-2.3,-1.05,0])),FadeIn(math('+',32).move_to([1.95,-1.05,0])),run_time=.7)
                hs=VGroup(self.operation_box(first,0,ACCENT),self.operation_box(second,0,ACCENT),self.operation_box(second,2,ACCENT));self.play(Create(hs),run_time=.3)
                self.show(math(r'\det(A)=-6',29,ACCENT).next_to(first,DOWN,buff=.22),math(r'R_1=R_3\ \Rightarrow\ 0',29,COEFFICIENT).next_to(second,DOWN,buff=.22));self.hold('E04_3_rule')
                self.answer(r'\Delta=\det(A)+0=-6+0=-6','E04_3_answer',y=-3.35,size=34)


    def application_two(self):
        self.page('تطبيق 2')
        q=self.question_line([('a','إذا كانت'),('m','A,B'),('a','من النوع'),('m',r'3\times3'),('a','وكان:')]);given=self.formula_line(r'\det(A)=-2,\quad\det(B)=3',.7,36)
        ask=self.formula_line(r'\det\bigl((-2A)^TB^2\bigr)',-.5,40,COEFFICIENT);self.show(q,given,ask);self.hold('APP02_question');self.countdown(center=(0,-2.7,0))
        self.reframe(given);solution=self.solution_heading(1.72);self.app_solution_heading=solution;self.play(given.animate.move_to([0,1.0,0]),run_time=.5)
        old=math_parts(r'\det(',r'(-2A)^T',r'B^2',')',font_size=38).move_to([0,.0,0]);self.show(old);self.hold('APP02_start')
        steps=[([r'\det((-2A)^T)',r'\det(B^2)'],'APP02_product',[1,2]),([r'\det(-2A)',r'\det(B^2)'],'APP02_transpose',[0]),([r'(-2)^3',r'\det(A)',r'\det(B^2)'],'APP02_scalar',[0]),([r'(-2)^3',r'\det(A)',r'[\det(B)]^2'],'APP02_power',[2]),(['(-8)','(-2)','(3)^2'],'APP02_substitute',[1,2]),(['(-8)','(-2)','9'],'APP02_scalar_power',[2])]
        for k,(parts,stage,indices) in enumerate(steps):
            row=math_parts(*parts,font_size=37).move_to([0,-1.4,0]);self.fit_width(row,11.5)
            selected=VGroup(*[old[i] for i in indices if i<len(old)]);box=self.box(selected,COEFFICIENT,buff=.1);self.play(Create(box),run_time=.25)
            stable=row.copy()
            self.play(TransformFromCopy(old,row),run_time=.65)
            self.remove(*row.get_family());self.add(stable);row=stable
            if self.qa_dir:
                records=getattr(self,'app2_factor_audit',[]);records.append({'stage':stage,'highlighted':[old[i].tex_string for i in indices if i<len(old)],'result':[part.tex_string for part in row]});self.app2_factor_audit=records
                (Path(self.qa_dir)/'app2_factor_audit.json').write_text(json.dumps(records,indent=2))
            self.hold(stage);self.play(FadeOut(box),run_time=.2)
            self.reframe(solution,given,row);self.play(row.animate.move_to([0,0,0]),run_time=.45);old=row
        self.answer(r'\det\bigl((-2A)^TB^2\bigr)=144','APP02_answer',y=-2.1,size=38);self.app_solution_heading=None


    def elementary_method(self):
        self.page('حساب المحدد بالعمليات الأولية')
        intro=self.statement('نحوّل المحدد إلى الشكل المثلثي، مع المحافظة على قيمته عند إجراء العمليات الأولية.','OPS_method',1.4,28)
        cases=[(SYMBOLIC,[SYMBOLIC[1],SYMBOLIC[0],SYMBOLIC[2]],(r'R_1\leftrightarrow R_2','swap',0,1,None),'-1'),(SYMBOLIC,[['ka','kb','kc'],SYMBOLIC[1],SYMBOLIC[2]],(r'R_1\to kR_1','scale',0,0,None),r'\frac1k'),(SYMBOLIC,[SYMBOLIC[0],['d+a','e+b','f+c'],SYMBOLIC[2]],(r'R_2\to R_2+R_1','add',1,0,None),'1')]
        for k,(values,final_values,op,factor) in enumerate(cases,1):
            self.reframe(intro)
            a=determinant(values,size=34,h_buff=.37,v_buff=.28).move_to([-3.5,-.65,0]);b=determinant(final_values,size=34,h_buff=.37,v_buff=.28).move_to([3.2,-.65,0]);self.show(a)
            b,guides=self.copy_and_operate(a,b,op,f'OPS_{k}_step_1',ghost_y=-3.2);self.play(FadeOut(guides),run_time=.2)
            eq=math('=',34).move_to([-.2,-.65,0]);self.play(FadeOut(self.latest_operation_arrow),FadeOut(self.latest_result_indices),FadeIn(eq),run_time=.3)
            if k<3:
                correction=math(factor,34,COEFFICIENT).next_to(b,LEFT,buff=.22);self.show(correction)
                condition=math(r'k\ne0',27).move_to([3.2,-2.2,0]) if k==2 else VGroup()
                if k==2:self.show(condition)
            else:
                unchanged=math(r'\det(B)=\det(A)',34,ACCENT).move_to([0,-2.4,0]);self.show(unchanged)
            self.hold(f'OPS_rule_{k}')


    def example_five(self):
        self.page('مثال 5 — حساب محدد بالعمليات الأولية')
        d=determinant(EX5,size=39,h_buff=.45,v_buff=.33).move_to([0,-.3,0]);self.show(d);self.hold('E05_given')
        self.reframe(d)
        m,factor,tracker=self.determinant_operations(EX5,[('swap',0,1,1),('add',2,0,-2),('add',2,1,-1)],'E05',prepared_matrix=d)
        f=self.formula_line(r'\det(A)=(-1)(2)(2)(1)=-4',-2.75,35);self.show(f);self.play(Create(self.box(f)),run_time=.3);self.hold('E05_answer')

    def application_three(self):
        self.page('تطبيق 3');q=self.question_line([('a','احسب محدد المصفوفة'),('m','A'),('a',':')]);group,a=self.det_data(APP3,'A',(0,-.25,0),36)
        self.show(q,group);self.hold('APP03_question');self.countdown(center=(0,-2.65,0))
        self.reframe(a);solution=self.solution_heading(1.72);self.app_solution_heading=solution
        m,factor,tracker=self.determinant_operations(APP3,[('add',0,1,-3),('add',2,1,-2),('add',3,1,-3)],'APP03',keep=(solution,),groups=[3],goal='column',prepared_matrix=a)
        self.reframe(solution,m);self.play(m.animate.move_to([-3.8,-.45,0]),run_time=.6)
        self.begin_selection(m,'column',0,'APP03_expand');self.hold('APP03_selected_column')
        minor,unit,guides=self.minor_copy(m,1,0,'APP03_expand',center=(3,-.45,0))
        self.reframe(solution,minor);self.play(minor.animate.move_to([-3.8,-.45,0]),run_time=.6)
        sign=self.formula_line(r'\det(A)=-M_{21}',1.0,33);self.show(sign);self.hold('APP03_minor_addition')
        self.attach_det_factor(minor,1,gap=.3)
        final=determinant(sm(131),size=36,h_buff=.38,v_buff=.3).move_to([3.65,-.45,0]);self.attach_det_factor(final,1,gap=.95);final,guides=self.copy_and_operate(minor,final,(r'R_3\to R_3+R_1','add',2,0,None),'APP03_minor_step_1',ghost_y=-3.2)
        self.play(FadeOut(guides),run_time=.2);self.reframe(solution,sign,final);self.play(final.animate.move_to([-3.5,-.45,0]),run_time=.6)
        self.begin_selection(final,'column',0,'APP03_last')
        small,small_unit,guides=self.minor_copy(final,0,0,'APP03_last',center=(3.1,-.45,0))
        self.hold('APP03_last_minor')
        self.staged_small_result(small,'APP03',[r'\det(A)=','-(-1)',det_tex(small.values)],'(9-27)','(-18)',r'\det(A)=-18')
        self.end_selection();self.app_solution_heading=None


    def exercises(self):
        self.board_intro()
        def ex1(q):
            given=math(det_tex(SYMBOLIC)+'=5',30)
            ask=math(r'\Delta='+det_tex(sm(138)),30,COEFFICIENT)
            return self.under_question(q,given,math(',',30),ask)
        self.manual_question('تمرين 1','إذا كان الآتي، فأوجد المطلوب:','EX01_question',ex1)
        identities=[det_tex([['1','1','1'],['a','b','c'],['a^2','b^2','c^2']])+r'=(b-a)(c-a)(c-b)',
            det_tex(sm(159))+r'=-2(a-b)^2(a+b)']
        for k,tex in enumerate(identities):
            self.manual_question('تمرين 2','أثبت باستخدام خواص المحددات كل ما يلي:',f'EX02_{k+1}',lambda q,t=tex:self.under_question(q,math(t,31)),continuation=k>0)
        self.manual_question('تمرين 3',[('a','أوجد قيم'),('m',r'\lambda'),('a','التي تحقق المعادلة الآتية:')],'EX03_question',
            lambda q:self.under_question(q,math(det_tex([[r'\lambda-2',1],[-5,r'\lambda+4']])+'=0',34)))
        self.manual_question('تمرين 4',[('a','إذا كانت'),('m','A'),('a','مصفوفة متعامدة، أثبت أن:')],'EX04_question',
            lambda q:self.under_question(q,math(r'\det(A)=\pm1',36,COEFFICIENT)))
        nested=r'A=\begin{bmatrix}y&'+det_tex([['x',2],[8,'x']])+r'\\'+det_tex([['y',1],[3,1]])+r'&z\end{bmatrix}'
        q,_=self.manual_question('تمرين 5',[('a','إذا كانت'),('m','A'),('a','قطرية، وكان الآتي، فأوجد المحدد بدلالة'),('m','c'),('a',':')],'EX05_question',
            lambda q:self.under_question(q,math(nested,29),math(r',\quad x>0,\quad\log_y81=z,\quad',28),math(det_tex(sm(191)),31,COEFFICIENT)))

    def homework(self):
        self.restore_header();self.page('الواجب المنزلي');self.hold('HW_section')
        def hw1(q):
            groups=[]
            for name,values in zip('ABCD',[sm(210,0),sm(210,1),sm(210,2),sm(211)]):
                g,m=self.det_data(values,name,size=32,bars=True);groups.append(g)
            top=VGroup(groups[0],math(',',30),groups[1],math(',',30),groups[2]).arrange(RIGHT,buff=.3);self.fit_width(top,12);top.next_to(q,DOWN,buff=.35).set_x(0)
            bottom=groups[3].next_to(top,DOWN,buff=.55).set_x(0)
            return [top,bottom]
        self.manual_question('واجب 1','احسب المحددات الآتية:','HW01_question',hw1,simultaneous=True)
        self.manual_question('واجب 2',[('a','أوجد قيمة'),('m','a'),('a','إذا كان:')],'HW02_question',
            lambda q:self.under_question(q,math(det_tex(sm(214,0))+'+'+det_tex(sm(214,1))+'=12',34),left=False),simultaneous=True)
        identities=[det_tex([['1','bc','bc^2+b^2c'],['1','ca','ca^2+ac^2'],['1','ab','ab^2+a^2b']])+'=0',
            det_tex([['1','1','1'],['a','b','c'],['a^3','b^3','c^3']])+r'=(b-a)(c-a)(c-b)(a+b+c)',
            det_tex([['a^2+1','ab','ac'],['ab','b^2+1','bc'],['ac','bc','c^2+1']])+r'=1+a^2+b^2+c^2',
            det_tex([[r'\sin2x',r'\sin x',r'\sin^2x'],[r'2\cos x',1,r'\sin x'],[3,4,5]])+'=0',
            det_tex([['n^2','(n+1)^2','(n+2)^2'],['(n+1)^2','(n+2)^2','(n+3)^2'],['(n+2)^2','(n+3)^2','(n+4)^2']])+'=-8']
        def hw3(q):
            formulas=[math(t,26) for t in identities]
            for f in formulas[:4]:self.fit_width(f,5.8)
            top=VGroup(formulas[0],formulas[1]).arrange(RIGHT,buff=.5);self.fit_width(top,12)
            middle=VGroup(formulas[2],formulas[3]).arrange(RIGHT,buff=.6);self.fit_width(middle,12)
            bottom=formulas[4];self.fit_width(bottom,11.9)
            group=VGroup(top,middle,bottom).arrange(DOWN,buff=.32).next_to(q,DOWN,buff=.30).set_x(0)
            return group
        self.manual_question('واجب 3','أثبت باستخدام خواص المحددات كل ما يلي:','HW03_question',hw3,simultaneous=True)
        self.manual_question('واجب 4',[('a','إذا كانت'),('m','A,B'),('a','من النوع'),('m',r'3\times3'),('a','وكان الآتي، فاحسب:')],'HW04_question',
            lambda q:self.homework_four(q),simultaneous=True)

    def homework_four(self,q):
        given=math(r'\det(B)=-3,\quad\det(A)=2',33).next_to(q,DOWN,buff=.35).set_x(0)
        row1=math(r'\det(3A),\quad\det(A^2B^T)',34,COEFFICIENT).next_to(given,DOWN,buff=.5)
        row2=math(r'\det((2A)^{-1}B),\quad\det(A^{-1}BA)',34,COEFFICIENT).next_to(row1,DOWN,buff=.5)
        return [given,row1,row2]
