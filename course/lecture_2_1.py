"""Lecture 2-1: Elementary Operations.
Scientific authority: source_sheets/Lecture_2_1.docx.
Render: manim -qh --fps 60 lecture_2_1.py ElementaryOperationsLecture
Present: manim-slides present --full-screen ElementaryOperationsLecture
LECTURE_SECTION selects a method; LECTURE_QA_DIR captures stable teaching frames.
"""
import os
from manim import *
from lecture_framework import (CourseLecture, ar, math, matrix, ACCENT, MUTED,
                               WARM, COEFFICIENT, WEIGHT_BOLD, en,
                               uniform_row_box, uniform_col_box)
from lecture_framework.elementary_operations import ElementaryOperationsLectureBase, tex_matrix

A=[[3,1],[-1,0],[5,4]]
A1=[[3,1],[3,0],[5,4]]
A2=[[3,1],[9,2],[5,4]]
B=[[5,4],[9,2],[3,1]]
I=[[1,0,0],[0,1,0],[0,0,1]]
OPS=[(r'R_2\to-3R_2','scale',1,1,A1),
     (r'R_2\to R_2+2R_1','add',1,0,A2),
     (r'R_1\leftrightarrow R_3','swap',0,2,B)]


class ElementaryOperationsLecture(ElementaryOperationsLectureBase):
    CHAPTER_AR='الباب الثاني — العمليات الأولية والاختزال'
    LECTURE_AR='المحاضرة \u200e2-1\u200e'
    LECTURE_EN='Lecture 2-1'
    TITLE_AR='العمليات الأولية على المصفوفات'
    TITLE_EN='Elementary Operations'

    def construct(self):
        sections=[('Intro','formal_intro'),('Definition','operations_definition'),
          ('Row operations','row_operations'),('Column operations','column_operations'),
          ('Example 1','example_one'),('Inverse operations','inverse_operations'),
          ('Application 1','application_one'),('Row equivalence','row_equivalence'),
          ('Elementary matrices','elementary_matrices'),('Left multiplication','left_multiplication'),
          ('Example 2','example_two'),('Order of factors','factor_order'),
          ('Example 3','example_three'),('Application 2','application_two'),('Exercises','exercises')]
        selected=os.getenv('LECTURE_SECTION')
        if selected and selected!='formal_intro':
            self.header=self.header_template();self.add(self.header)
        for name,method in sections:
            if selected and selected!=method:continue
            self.next_section(name);getattr(self,method)()








    def operations_definition(self):
        self.page('العمليات الأولية')
        self.operations_note=self.definition_note(
            'هي عمليات جبرية أساسية تُجرى على صفوف و/أو أعمدة المصفوفة.',
            size=27,max_width=11.8,max_height=.65,buff=.28)
        self.show(self.operations_note);self.hold('DEF_text')

    def operations_scaffold(self,column=False):
        if not hasattr(self,'operations_note') or self.operations_note not in self.mobjects:
            self.operations_definition()
        sub=ar('عمليات العمود الأولية' if column else 'عمليات الصف الأولية',29,ACCENT,WEIGHT_BOLD)
        sub.to_edge(RIGHT,buff=.68).set_y(.88)
        if hasattr(self,'operations_sub') and self.operations_sub in self.mobjects:
            self.play(Transform(self.operations_sub,sub),run_time=.65);sub=self.operations_sub
        else:self.show(sub)
        self.operations_sub=sub
        self.hold('COL_section' if column else 'ROW_section')
        if column:
            source=[[r'\cdots',r'a_{1i}',r'\cdots',r'a_{1j}',r'\cdots'],
                    [r'\cdots',r'a_{2i}',r'\cdots',r'a_{2j}',r'\cdots'],
                    [r'\cdots',r'\vdots',r'\ddots',r'\vdots',r'\cdots'],
                    [r'\cdots',r'a_{ni}',r'\cdots',r'a_{nj}',r'\cdots']]
            names=['',r'C_i','',r'C_j',''];i,j=1,3
        else:
            source=[[r'\vdots']*4,[r'a_{i1}',r'a_{i2}',r'\cdots',r'a_{in}'],
                    [r'\vdots']*4,[r'a_{j1}',r'a_{j2}',r'\cdots',r'a_{jn}'],[r'\vdots']*4]
            names=['',r'R_i','',r'R_j',''];i,j=1,3
        # Layout reserves the widest final row while the left original stays fixed.
        swapped=[list(r) for r in source]
        scaled=[list(r) for r in source];added=[list(r) for r in source]
        from lecture_framework.elementary_operations import multiplied_entry
        if column:
            for r in range(len(source)):
                swapped[r][i],swapped[r][j]=source[r][j],source[r][i]
                scaled[r][i]=multiplied_entry('k',source[r][i])
                added[r][i]=r'\vdots' if source[r][i]==r'\vdots' else source[r][i]+'+k'+source[r][j]
        else:
            swapped[i],swapped[j]=source[j],source[i]
            scaled[i]=[multiplied_entry('k',v) for v in source[i]]
            added[i]=[r'\cdots' if a==r'\cdots' else a+'+k'+b for a,b in zip(source[i],source[j])]
        base=matrix(source,size=31,h_buff=.30,v_buff=.14)
        widest=matrix(added,size=31,h_buff=.30,v_buff=.14)
        # One uniform font scale throughout both matrices, including the copied state.
        scale=min(1,9.65/(base.width+widest.width),1.75/max(base.height,widest.height))
        base.scale(scale);widest.scale(scale)
        total=base.width+widest.width+2.45
        left=-total/2+.30+base.width/2
        right=total/2+.30-widest.width/2
        base.move_to([left,-2.15,0])
        row_indices=self.operation_indices(base,column,names,size=22)
        keep=(self.heading,self.operations_note,sub,base,row_indices)
        descriptions=['تبديل أي عمودين.' if column else 'تبديل أي صفين.',
            'ضرب عناصر أي عمود في عدد ثابت غير صفري.' if column else 'ضرب عناصر أي صف في عدد ثابت غير صفري.',
            'إضافة مضاعف أي عمود إلى أي عمود آخر.' if column else 'إضافة مضاعف أي صف إلى أي صف آخر.']
        letter='C' if column else 'R';kind_prefix='col_' if column else ''
        rules=[rf'{letter}_i\leftrightarrow {letter}_j',rf'{letter}_i\to k{letter}_i\qquad k\ne0',rf'{letter}_i\to {letter}_i+k{letter}_j']
        prefix='COL' if column else 'ROW'
        for n,(desc,tex,kind,dest) in enumerate(zip(descriptions,rules,['swap','scale','add'],[swapped,scaled,added]),1):
            if n>1:self.clean(keep=keep)
            description=self.text(f'{n}. {desc}',.28,26);self.show(description);self.hold(f'{prefix}{n}_text')
            rule=self.rule(tex,-.52,28);self.hold(f'{prefix}{n}_formula')
            if n==1:self.show(base,row_indices);self.hold(f'{prefix}_original')
            final=matrix(dest,size=31,h_buff=.30,v_buff=.14).scale(scale).move_to([right,-2.15,0])
            # Final width may be smaller, but the copied matrix always occupies the same right station.
            result,guides=self.copy_and_operate(base,final,(tex,kind_prefix+kind,i,j,dest),
                f'{prefix}{n}',index_names=names,descriptive=False,arrow_rule=True,ghost_y=-3.48)
            self.hold(f'{prefix}{n}_result')
        self.clean(keep=(self.heading,self.operations_note,sub))

    def row_operations(self):
        self.operations_scaffold(False)

    def column_operations(self):
        self.operations_scaffold(True)

    def inverse_operations(self):
        self.page('عكس العمليات الأولية')
        t=self.text('كل عملية صف أولية هي عملية قابلة للعكس، أي توجد عملية مقابلة تلغي تأثيرها.',1.5)
        self.show(t);self.hold('INV_text')
        original=[[1,2],[3,4]]
        cases=[(r'R_1\leftrightarrow R_2',r'R_1\leftrightarrow R_2','swap',0,1,[[3,4],[1,2]]),
               (r'R_1\to2R_1',r'R_1\to\frac12R_1','scale',0,0,[[2,4],[3,4]]),
               (r'R_1\to R_1+2R_2',r'R_1\to R_1-2R_2','add',0,1,[[7,10],[3,4]])]
        for n,(forward,inverse,kind,i,j,out) in enumerate(cases,1):
            if n>1:self.clean(keep=(self.heading,t))
            general=[(r'R_i\leftrightarrow R_j',r'R_j\leftrightarrow R_i'),
                     (r'R_i\to kR_i\quad(k\ne0)',r'R_i\to\frac1kR_i'),
                     (r'R_i\to R_i+kR_j',r'R_i\to R_i-kR_j')][n-1]
            terms=self.operations_line([(general[0],),(general[1],)],y=.55,size=30,separator=r'\quad\rightleftarrows\quad')
            panel=self.calculation_panel(terms,min_width=6.0,padding=(.5,.32));self.show(panel)
            self.hold(f'INV{n}_rules')
            self.operation_chain([original,out,original],[(forward,kind,i,j,out),(inverse,kind,i,j,original)],
                f'INV{n}',labels=['A',r'A^{\prime}','A'],y=-1.35,max_height=1.65,active_ops=terms)

    def example_one(self):
        self.page('مثال 1 — إجراء سلسلة من العمليات الأولية',related=True)
        ops=self.operations_line(OPS)
        self.hold('E01_operations')
        self.operation_chain([A,A1,A2,B],OPS,'E01',labels=['A','','','B'],y=-.65,final_box=True,active_ops=ops)

    def application_one(self):
        self.page('تطبيق 1',related=True)
        question=self.text('أوجد المصفوفة C الناتجة عن إجراء العمليات الصفية التالية على المصفوفة A :',1.60,28)
        given=self.formula(r'A='+tex_matrix([[0,'a^2','a'],[-1,-1,0],[0,'a',1]])+r',\quad a\ne0',.30,35)
        ops=self.formula(r'R_1\leftrightarrow R_2\,,\quad R_2\to\frac1a R_2\,,\quad R_3\to R_3-R_2',-1.2,33)
        self.show(question,given,ops);self.hold('APP01_question');self.countdown(center=(0,-2.5,0),wait_time=.72)
        self.play(given.animate.scale(.70).move_to([-4.6,1.28,0]),ops.animate.move_to([1.4,1.28,0]),FadeOut(question),run_time=.65)
        self.solution_heading(.35)
        vals=[[[0,'a^2','a'],[-1,-1,0],[0,'a',1]],[[-1,-1,0],[0,'a^2','a'],[0,'a',1]],[[-1,-1,0],[0,'a',1],[0,'a',1]],[[-1,-1,0],[0,'a',1],[0,0,0]]]
        operations=[(r'R_1\leftrightarrow R_2','swap',0,1,vals[1]),(r'R_2\to\frac1aR_2','scale',1,1,vals[2]),(r'R_3\to R_3-R_2','add',2,1,vals[3])]
        self.operation_chain(vals,operations,'APP01',labels=['A','','','C'],y=-1.25,max_height=1.9,final_box=True,size=32)

    def row_equivalence(self):
        self.page('المصفوفات المتكافئة')
        self.show(self.text('يقال للمصفوفتين إنهما متكافئتان صفياً إذا أمكن الحصول على إحداهما من الأخرى من خلال إجراء سلسلة من عمليات الصف الأولية.',1.45,28))
        self.hold('EQ_definition')
        formula=self.formula(r'A\sim B\ \Longleftrightarrow\ B\sim A',.28,28)
        box=self.calculation_panel(formula,min_width=4.4,padding=(.4,.24))
        self.show(formula,box);self.hold('EQ_formula')
        # Identical EntryMatrix components, type size and layout in both rows.
        mats=self.chain_layout([A,A1,A2,B],OPS,y=-.95,max_height=1.1,size=29)
        group=VGroup(*mats)
        for n,m in enumerate(mats):
            group.add(self.operation_indices(m))
            if n in (0,3):group.add(math('A' if n==0 else 'B',22,ACCENT).next_to(m,UP,buff=.1))
        for n,op in enumerate(OPS):
            start=mats[n].brackets.get_right()[0]+.28
            end=mats[n+1].get_left()[0]-(.98 if op[1]=='scale' else .68)
            group.add(self.operation_arrow(op[0],start,end,mats[n].get_y()))
        self.show(group);self.hold('EQ_forward_complete')
        inv=[(r'R_1\leftrightarrow R_3','swap',0,2,A2),(r'R_2\to R_2-2R_1','add',1,0,A1),(r'R_2\to-\frac13R_2','scale',1,1,A)]
        self.operation_chain([B,A2,A1,A],inv,'EQ_reverse',labels=['B','','','A'],y=-2.55,max_height=1.1,size=29,name_size=22,name_buff=.1,ghost_y=-3.55)
        self.hold('EQ_reversible')

    def elementary_matrices(self):
        self.page('المصفوفة الأولية')
        definition=self.text('المصفوفة الأولية هي المصفوفة الناتجة عن إجراء عملية أولية واحدة على مصفوفة الوحدة.',1.32,28)
        self.show(definition);self.hold('EM_definition')
        examples=[(r'R_1\leftrightarrow R_2','swap',0,1,[[0,1,0],[1,0,0],[0,0,1]]),
          (r'R_1\to-2R_1','scale',0,0,[[-2,0,0],[0,1,0],[0,0,1]]),
          (r'R_3\to R_3+4R_2','add',2,1,[[1,0,0],[0,1,0],[0,4,1]])]
        original=matrix(I,size=37).move_to([-3.45,-.95,0])
        indices=self.operation_indices(original)
        name=math('I_3',28,ACCENT).next_to(original,UP,buff=.3)
        self.show(original,indices,name);self.hold('EM_original')
        for n,op in enumerate(examples,1):
            if n>1:self.clean(keep=(self.heading,definition,original,indices,name))
            final=matrix(op[-1],size=37).move_to([3.3,-.95,0])
            result,guides=self.copy_and_operate(original,final,op,f'EM{n}',name=f'E_{n}',ghost_y=-3.45)
            self.play(FadeOut(guides),run_time=.3);self.hold(f'EM{n}_result')
        arrow=self.latest_operation_arrow
        self.clean(keep=(self.heading,definition,original,indices,name,arrow))
        self.play(original.animate.scale(.82).move_to([-5.1,-.95,0]),FadeOut(indices),FadeOut(name),run_time=.65)
        self.show(math('I_3',26,ACCENT).next_to(original,UP,buff=.25))
        results=VGroup(*[VGroup(matrix(op[-1],size=29),math(f'E_{n}',25,ACCENT)) for n,op in enumerate(examples,1)])
        for group in results:group[1].next_to(group[0],UP,buff=.25)
        results.arrange(RIGHT,buff=.55);self.fit_width(results,9.1);results.move_to([1.7,-.85,0])
        target_arrow=self.operation_arrow(r'\mathcal R',original.get_right()[0]+.18,results.get_left()[0]-.18,original.get_y())
        self.play(Transform(arrow,target_arrow),run_time=.55)
        self.show(results);self.hold('EM_summary')

    def left_multiplication(self):
        self.page('المصفوفة الأولية',related=True)
        self.show(self.text('ضرب أي مصفوفة من اليسار بمصفوفة أولية يكافئ إجراء نفس العملية الأولية مباشرة على المصفوفة.',1.4,28))
        self.hold('LEFT_text')
        first=self.formula(r'A\xrightarrow{\mathcal R}A^{\prime}',.15,42)
        self.show(first);self.play(Create(self.calculation_panel(first,min_width=7)),run_time=.4);self.hold('LEFT_direct')
        identity=self.formula(r'I\xrightarrow{\mathcal R}E',-1.2,40)
        product=self.formula(r'EA=A^{\prime}',-2.3,40)
        second=VGroup(identity,product)
        self.play(Create(self.calculation_panel(second,min_width=7)),run_time=.35)
        self.show(identity);self.hold('LEFT_identity')
        self.show(product);self.hold('LEFT_product')

    def example_two(self):
        self.page('مثال 2 — إجراء عمليات الصف باستخدام ضرب المصفوفات',related=True)
        out=[[3,1],[-1,0],[1,4]];e=[[1,0,0],[0,1,0],[0,4,1]]
        op=(r'R_3\to R_3+4R_2','add',2,1,out)
        ops=self.operations_line([op]);self.hold('E02_operations')
        divider=Line([0,.9,0],[0,-2.9,0],color=MUTED,stroke_opacity=.3);self.show(divider)
        direct=self.operation_chain([A,out],[op],'E02_direct',labels=['A',r'A^{\prime}'],y=-.15,max_height=1.65,width=6.0,x=-3.45,active_ops=ops)
        identity=self.operation_chain([I,e],[(op[0],op[1],2,1,e)],'E02_identity',labels=['I_3','E'],y=-.15,max_height=1.65,width=6.0,x=3.45,active_ops=ops)
        result=matrix(out,size=26,h_buff=.25,v_buff=.22)
        product=VGroup(math('EA=',26),matrix(e,size=26,h_buff=.25,v_buff=.22),matrix(A,size=26,h_buff=.25,v_buff=.22),math('=',26),result).arrange(RIGHT,buff=.18);self.fit_width(product,6.0);product.move_to([3.4,-2.1,0])
        self.show(product[0])
        self.play(TransformFromCopy(identity[-1],product[1]),run_time=.65);self.hold('E02_copy_E')
        self.play(TransformFromCopy(direct[0],product[2]),run_time=.65);self.hold('E02_copy_A')
        self.show(product[3],result);self.hold('E02_product')
        self.play(Create(self.result_box(direct[-1])),Create(self.result_box(result)),run_time=.5)
        conclusion=self.formula(r'EA=A^{\prime}',-3.35,30);self.show(conclusion)
        self.play(Create(self.calculation_panel(conclusion,min_width=3.4,padding=(.4,.24))),run_time=.35);self.hold('E02_conclusion')

    def factor_order(self):
        self.page('المصفوفة الأولية')
        self.show(self.text('إجراء سلسلة من عمليات الصف الأولية يكافئ ضرب المصفوفة من اليسار بمحصلة المصفوفات الأولية الناتجة عن تلك السلسلة.',1.4,28))
        self.hold('ORDER_text')
        self.show(self.formula(r'A\xrightarrow{E_1}A_1\xrightarrow{E_2}A_2\xrightarrow{E_3}A_3\longrightarrow\cdots\xrightarrow{E_k}A^{\prime}',.2,36));self.hold('ORDER_direct_chain')
        stages=[r'A',r'E_1A',r'E_2(E_1A)',r'E_3(E_2E_1A)',r'E_kE_{k-1}\cdots E_2E_1A=A^{\prime}']
        current=None
        for i,tex in enumerate(stages):
            target=self.formula(tex,-1.2,42)
            if current is None:self.show(target)
            else:self.play(ReplacementTransform(current,target),run_time=.7)
            current=target
            if i==len(stages)-1:self.play(Create(self.calculation_panel(current,padding=(.45,.3))),run_time=.35)
            self.hold(f'ORDER_factor_{i+1}')
        self.show(self.text('ترتيب الضرب يبدو معكوسًا لترتيب قراءة العمليات من اليسار إلى اليمين.',-2.65,28));self.hold('ORDER_note')

    def example_three(self):
        self.page('مثال 3 — إجراء عمليات الصف باستخدام ضرب المصفوفات',related=True)
        ops=self.operations_line(OPS);self.hold('E03_operations')
        self.operation_chain([A,A1,A2,B],OPS,'E03_direct',labels=['A','','',r'A^{\prime}'],y=-.65,final_box=True,active_ops=ops)
        self.page('مثال 3 — إجراء عمليات الصف باستخدام ضرب المصفوفات',related=True)
        ops=self.operations_line(OPS)
        es=[[[1,0,0],[0,-3,0],[0,0,1]],[[1,0,0],[2,1,0],[0,0,1]],[[0,0,1],[0,1,0],[1,0,0]]]
        source=matrix(I,size=34).move_to([-3.4,-.35,0])
        source_indices=self.operation_indices(source)
        source_name=math('I_3',26,ACCENT).next_to(source,UP,buff=.26)
        self.show(source,source_indices,source_name)
        history=[]
        for n,(op,e) in enumerate(zip(OPS,es)):
            self.activate_operation(ops,n)
            final=matrix(e,size=34).move_to([3.3,-.35,0])
            result,guides=self.copy_and_operate(source,final,(op[0],op[1],op[2],op[3],e),f'E03_E{n+1}')
            indices=self.latest_result_indices
            label=math(f'E_{n+1}',25,ACCENT).next_to(result,UP,buff=.24)
            self.play(FadeOut(guides),FadeOut(indices),run_time=.3)
            self.show(label)
            group=VGroup(result,label)
            self.play(group.animate.scale(.63).move_to([(n-1)*4,-2.4,0]),FadeOut(self.latest_operation_arrow),run_time=.65)
            history.append(group);self.hold(f'E03_E{n+1}_stored')
        self.play(FadeOut(source),FadeOut(source_indices),FadeOut(source_name),
                  *[group.animate.scale(1.15).set_y(.0) for group in history],run_time=.65)
        equation=self.formula(r'E_3E_2E_1A='+''.join(tex_matrix(e) for e in reversed(es))+tex_matrix(A),-1.65,25)
        self.show(equation);self.hold('E03_product_setup')
        result=self.formula(r'E_3E_2E_1A='+tex_matrix(B)+r'=A^{\prime}',-3.05,29)
        self.show(result);self.play(Create(self.calculation_panel(result,padding=(.4,.22))),run_time=.35);self.hold('E03_final')

    def application_two(self):
        self.page('تطبيق 2',related=True)
        q=self.text('إذا كانت A′ هي مصفوفة ناتجة عن إجراء العمليات الصفية التالية على المصفوفة A :',1.6,27)
        given=self.formula(r'A='+tex_matrix([[2,3,-1,5],[0,1,2,-3],[4,1,9,2]]),.25,34)
        ops=self.formula(r'R_1\to R_1+2R_2\,,\quad R_2\to R_2-R_3\,,\quad R_2\to3R_2',-1.2,32)
        ask=self.formula(r'EA=A^{\prime}\ ;\quad E=?',-1.95,31,COEFFICIENT)
        self.show(q,given,ops,ask);self.hold('APP02_question');self.countdown(center=(0,-2.95,0))
        self.play(FadeOut(q),given.animate.scale(.59).move_to([-4.65,1.25,0]),ops.animate.scale(.84).move_to([.45,1.25,0]),ask.animate.scale(.65).move_to([5.25,1.25,0]),run_time=.65)
        self.solution_heading(.30)
        self.hold('APP02_solution_start')
        v1=[[1,2,0],[0,1,0],[0,0,1]];v2=[[1,2,0],[0,1,-1],[0,0,1]];v3=[[1,2,0],[0,3,-3],[0,0,1]]
        op=[(r'R_1\to R_1+2R_2','add',0,1,v1),(r'R_2\to R_2-R_3','add',1,2,v2),(r'R_2\to3R_2','scale',1,1,v3)]
        self.operation_chain([I,v1,v2,v3],op,'APP02',labels=['I_3','','','E'],y=-1.25,max_height=1.85,final_box=True,size=31)

    def exercises(self):
        self.clean(keep=(self.header,))
        self.play(self.header.animate.shift(UP*.42).set_opacity(0),run_time=.35)
        intro=ar('تمارين متنوعة',46,WHITE,WEIGHT_BOLD).move_to([0,.2,0])
        self.show(intro);self.hold('EX00_section')
        target=ar('تمارين متنوعة',32,ACCENT,WEIGHT_BOLD).to_edge(RIGHT,buff=.68).set_y(3.12)
        self.play(Transform(intro,target),run_time=.6)
        self.heading=intro;self.board_mode=True
        def question(text):
            q=self.text(text,size=25)
            q.next_to(self.heading,DOWN,aligned_edge=RIGHT,buff=.16)
            self.show(q);return q
        def upper_math(tex,q,size=31):
            f=self.formula(tex,size=size)
            f.to_edge(LEFT,buff=.75).next_to(q,DOWN,buff=.22).to_edge(LEFT,buff=.75)
            self.show(f);return f
        self.page('تمرين 1',related=True)
        q=question('أوجد المصفوفة B الناتجة عن إجراء عمليات العمود التالية على المصفوفة A :')
        upper_math(r'A='+tex_matrix([[2,-1,3],[0,4,1],[5,2,-2]])+r',\qquad C_1\leftrightarrow C_3\,,\quad C_3\to-2C_3\,,\quad C_2\to C_2+2C_1',q,30)
        self.hold('EX01_question')
        self.page('تمرين 2',related=True)
        q=question('أثبت أن المصفوفتين A، B متكافئتان صفّيًا :')
        upper_math(r'A='+tex_matrix([[1,2,-1],[2,1,3],[0,3,2]])+r',\qquad B='+tex_matrix([[0,-3,5],[1,2,-1],[0,0,7]]),q,32)
        self.hold('EX02_question')
        es=[[[0,0,1],[0,1,0],[1,0,0]],[[1,0,0],[0,-2,0],[0,0,1]],[[1,0,0],[3,1,0],[0,0,1]],[[2,0,0],[0,1,0],[0,0,-1]]]
        self.page('تمرين 3',related=True)
        q=question('حدد أي المصفوفات التالية مصفوفة أولية، مع تحديد عملية الصف الأولية التي يمكن إجراؤها على مصفوفة الوحدة للحصول عليها :')
        grid=VGroup(*[math(f'E_{n}='+tex_matrix(e),32) for n,e in enumerate(es,1)])
        grid.arrange_in_grid(rows=2,cols=2,buff=(2.6,1.35));self.fit_width(grid,10.2)
        grid.move_to([0,-.35,0])
        self.show(grid);self.hold('EX03_all_matrices')
        self.page('تمرين 4',related=True)
        q=question('إذا كانت :')
        row=VGroup(math(r'A='+tex_matrix([[1,2],[3,1],[5,0]]),29),
                   math(r',\quad B='+tex_matrix([[1,2],[4,3],[5,0]]),29),
                   math(r',\quad E_1A=B\,,\quad E_2B=A',29),
                   math(r'\qquad E_1=?\,,\quad E_2=?',29,COEFFICIENT)).arrange(RIGHT,buff=.16)
        self.fit_width(row,12.0);row.next_to(q,DOWN,buff=.22).to_edge(LEFT,buff=.75)
        self.show(row)
        self.hold('EX04_question')
