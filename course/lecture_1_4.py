"""Lecture 1-4: Types of Matrices — source Word and supplied storyboard.

Render: manim -ql lecture_1_4.py MatrixTypesLecture
Isolate a section with LECTURE_SECTION; capture states with LECTURE_QA_DIR.
"""
from chapter_applications import application_timer, word_theory_line
from logical_applications import diagonal_power_application, skew_application, lower_triangular_application
import os
import re
import numpy as np
from manim import *
from lecture_framework import (CourseLecture,ACCENT,WARM,COEFFICIENT,VARIABLE,
    MUTED,DELETE,WEIGHT_BOLD,ar,math,matrix,highlight,rtl_text_box)

INDEX_TEX=TexTemplate()
INDEX_TEX.add_to_preamble(r'\usepackage{xcolor}')


class MatrixTypesLecture(CourseLecture):
    CHAPTER_AR='الباب الأول — المصفوفات وجبر المصفوفات'
    LECTURE_AR='المحاضرة \u200e1-4\u200e'
    LECTURE_EN='Lecture 1-4'
    TITLE_AR='أنواع المصفوفات'
    TITLE_EN='Types of Matrices'
    SECTIONS=['formal_intro','diagonal_matrix','diagonal_powers','example_one',
        'diagonal_power_application','diagonal_product','example_two','diagonal_commutativity','scalar_matrix',
        'triangular_matrices','symmetric_matrix','skew_symmetric_matrix',
        'skew_application','idempotent_matrix','symmetry_observations','symmetric_constructions',
        'matrix_decomposition','example_three','product_closure','lower_triangular_application','exercises','theoretical_test',
        'homework_section']

    def construct(self):
        selected=os.getenv('LECTURE_SECTION')
        if selected:
            if selected not in self.SECTIONS:raise ValueError(f'Unknown section: {selected}')
            if selected!='formal_intro':
                self.header=self.header_template();self.add(self.header)
        for section in self.SECTIONS:
            if selected and selected!=section:continue
            self.next_section(section)
            getattr(self,section)()

    def page(self,title,related=False):
        keep=(self.header,self.heading) if related else (self.header,)
        self.clean(keep=tuple(m for m in keep if m is not None))
        self.definition(title)

    def example_page(self,number,title):
        self.clean(keep=tuple(m for m in (self.header,self.heading) if m is not None))
        self.example(number,title)

    def statement(self,text,size=26):
        note=self.definition_note(text,size=size,max_width=12,max_height=.85)
        self.show(note);self.teaching_pause("STATEMENT_text");return note

    def formula(self,tex,y=0,size=38,color=WHITE):
        return self.fit_width(math(tex,size,color),12).move_to([0,y,0])

    def definition_text(self,text):
        note=rtl_text_box(text,max_width=12,max_height=1,font_size=26,min_font_size=26,color=WHITE,line_spacing=.14)
        note.next_to(self.heading,DOWN,buff=.20,aligned_edge=RIGHT)
        self.show(note);self.teaching_pause("TYPE_definition_text");return note

    def colored_indices(self,tex):
        colors={'i':ManimColor(ACCENT).to_hex()[1:],'j':ManimColor(WARM).to_hex()[1:]}
        pieces=re.split(r'(\\[A-Za-z]+)',tex)
        for k in range(0,len(pieces),2):
            pieces[k]=re.sub('[ij]',lambda m:r'\textcolor[HTML]{'+colors[m[0]]+'}{'+m[0]+'}',pieces[k])
        return ''.join(pieces)

    def top_condition(self,tokens,y=.65,size=30,indices=True,width=6,x=0):
        eq=MathTex(*[self.colored_indices(t) if indices else t for t in tokens],font_size=size,color=WHITE,tex_template=INDEX_TEX)
        self.fit_width(eq,11.3).move_to([x,y,0])
        box=self.calculation_panel(eq,min_width=max(width,eq.width+.65),color=WHITE,padding=(.45,.25))
        box.set_stroke(WHITE,width=2.5)
        focus=VGroup(box,eq);self.show(focus);return focus,eq

    def draw_element_guides(self,guides):
        # Lecture 1-1: smooth outlines; related guides draw simultaneously.
        leaves=[]
        def collect(mob):
            if isinstance(mob,VGroup):
                for child in mob:collect(child)
            else:leaves.append(mob)
        collect(guides)
        return AnimationGroup(*[Create(mob,rate_func=smooth) for mob in leaves],lag_ratio=0)

    def result_frame(self,*mobs,color=COEFFICIENT):
        boxes=VGroup(*[highlight(m,color,.12) for m in mobs])
        self.play(Create(boxes),run_time=.35)
        return boxes

    def word_general(self,kind,note,stage):
        self.clean(keep=(self.header,self.heading,note))
        d=r'\cdots';v=r'\vdots'
        if kind=='diagonal':values=[['a_{11}',0,d,0],[0,'a_{22}',d,0],[v,v,r'\ddots',v],[0,0,d,'a_{nn}']]
        elif kind=='scalar':values=[['k',0,d,0],[0,'k',d,0],[v,v,r'\ddots',v],[0,0,d,'k']]
        elif kind=='upper':values=[['a_{11}','a_{12}',d,'a_{1n}'],[0,'a_{22}',d,'a_{2n}'],[v,v,r'\ddots',v],[0,0,d,'a_{nn}']]
        elif kind=='lower':values=[['a_{11}',0,d,0],['a_{21}','a_{22}',d,0],[v,v,r'\ddots',v],['a_{n1}','a_{n2}',d,'a_{nn}']]
        else:values=[['a_{11}','a_{12}',d,'a_{1n}'],['a_{21}','a_{22}',d,'a_{2n}'],[v,v,r'\ddots',v],['a_{n1}','a_{n2}',d,'a_{nn}']]
        A,tag=self.named_matrix('A=',values,y=-.75,size=35,h_buff=.50,v_buff=.29)
        self.show(A,tag)
        conditions={'diagonal':r'a_{ij}=0\quad(i\ne j)','scalar':r'a_{ij}=k\ (i=j),\quad a_{ij}=0\ (i\ne j)',
                    'upper':r'a_{ij}=0\quad(i>j)','lower':r'a_{ij}=0\quad(i<j)',
                    'symmetric':r'a_{ij}=a_{ji}','skew':r'a_{ij}=-a_{ji},\quad a_{ii}=0'}
        condition=MathTex(self.colored_indices(conditions[kind]),font_size=29,tex_template=INDEX_TEX).move_to([0,-2.9,0])
        self.show(condition)
        self.stop(stage+'_general_n_by_n')

    def same_page_examples(self,A,tag,focus,extras,note,examples3,symbolic2,examples2,kind,stage):
        self.play(*[FadeOut(m) for m in [tag,focus,*extras]],run_time=.3)
        mats3=[matrix(x,size=32,h_buff=.37,v_buff=.25) for x in examples3]
        proxy=A.copy()
        row=VGroup(proxy,*mats3).arrange(RIGHT,buff=.65)
        self.fit_width(row,11.8).move_to([0,-.35,0])
        self.play(A.animate.scale(proxy.height/A.height).move_to(proxy),run_time=.6)
        def recognized(M, name):
            if kind in ('diagonal','scalar'):cells=[M.cell(i,i) for i in range(M.nrows)]
            elif kind in ('upper','lower'):cells=[M.cell(i,j) for i in range(M.nrows) for j in range(M.ncols) if (i>j if kind=='upper' else i<j)]
            else:cells=[M.cell(0,1),M.cell(1,0)]
            boxes=VGroup(*[highlight(c,DELETE if kind in ('upper','lower') else COEFFICIENT,.05) for c in cells])
            self.play(self.draw_element_guides(boxes),run_time=.62)
            self.teaching_pause(name)
            # This removal belongs to the next segment, after the instructor clicks.
            self.play(FadeOut(boxes),run_time=.15)
        recognized(A,stage+'_symbolic_example')
        for index, M in enumerate(mats3, 1):
            self.show(M,time=.4)
            recognized(M,stage+f'_example3_{index}')
        self.stop(stage+'_three_by_three_examples')
        mats2=[matrix(x,size=31,h_buff=.35,v_buff=.26) for x in [symbolic2,*examples2]]
        bottom=VGroup(*mats2).arrange(RIGHT,buff=.65)
        self.fit_width(bottom,11.8).move_to([0,-2.35,0])
        for index, M in enumerate(mats2, 1):
            self.show(M,time=.4)
            recognized(M,stage+f'_example2_{index}')
        self.stop(stage+'_all_examples')
        self.word_general(kind,note,stage)

    def named_matrix(self,label,values,x=0,y=-.4,size=35,**kwargs):
        M=matrix(values,x=x,y=y,size=size,**kwargs)
        tag=math(label,size).next_to(M,LEFT,buff=.22)
        return M,tag

    def diagonal_guide(self,M,color=ACCENT):
        boxes=VGroup(*[highlight(M.cell(i,i),color,.07) for i in range(M.nrows)])
        guide=Line(M.cell(0,0).get_center()+[-.25,.25,0],
                   M.cell(M.nrows-1,M.ncols-1).get_center()+[.25,-.25,0],
                   color=color,stroke_width=2,stroke_opacity=.16).set_z_index(-1)
        return VGroup(guide,boxes)

    def change_cell(self,M,i,j,tex,color=WHITE,time=.3):
        target=math(str(tex),M.cell(i,j).font_size,color)
        target.move_to(M.cell(i,j))
        self.play(Transform(M.cell(i,j),target),run_time=time)
        M.values[i][j]=str(tex)

    def gallery(self,examples,y=-.5,size=33,kind='diagonal',stage='gallery'):
        mats=[matrix(values,size=size,h_buff=.42,v_buff=.32) for values in examples]
        group=VGroup(*mats).arrange(RIGHT,buff=1.0)
        self.fit_width(group,11.8).move_to([0,y,0])
        self.show(group)
        for index,M in enumerate(mats):
            if kind=='diagonal':cells=[M.cell(i,i) for i in range(M.nrows)]
            elif kind=='upper':cells=[M.cell(i,j) for i in range(M.nrows) for j in range(M.ncols) if i>j]
            elif kind=='lower':cells=[M.cell(i,j) for i in range(M.nrows) for j in range(M.ncols) if i<j]
            else:cells=[M.cell(0,1),M.cell(1,0)]
            boxes=VGroup(*[highlight(c,COEFFICIENT,.05) for c in cells])
            self.play(self.draw_element_guides(boxes),run_time=.62);self.stop(f'{stage}_{index+1}')
            self.play(FadeOut(boxes),run_time=.2)
        return group

    def rotate_copy(self,source,target,time=.7):
        flying=source.copy().move_to(target)
        self.play(TransformFromCopy(source,flying),run_time=.35)
        self.play(Rotate(flying,PI,axis=np.array([1.,-1.,0.]),about_point=flying.get_center()),run_time=time)
        self.play(ReplacementTransform(flying,target),run_time=.3)

    def proof_chain(self,tokens,y=-.5,size=33,stage='proof',color=WHITE,copy_steps=False,source=None):
        parts=MathTex(*tokens,font_size=size,color=color)
        self.fit_width(parts,12).move_to([0,y,0])
        for i,part in enumerate(parts):
            if copy_steps and (i or source is not None):
                self.play(TransformFromCopy(parts[i-1] if i else source,part),run_time=.4)
            else:self.show(part,time=.27 if i else .4)
            if i and i < len(parts)-1:
                self.teaching_pause(stage+f'_equality_{i}')
        self.stop(stage);return parts

    def diagonal_matrix(self):
        self.page('المصفوفة القطرية')
        note=self.definition_text('هي مصفوفة مربعة تكون جميع عناصرها خارج القطر الرئيسي تساوي صفرًا.')
        focus,eq=self.top_condition([r'A=[a_{ij}]_{n\times n}',r'\Longrightarrow',r'a_{ij}=0',r'\quad\forall',r'i\ne j'])
        self.stop('D01_full_condition_first')
        self.teaching_loop(eq[-1], 'D01_off_diagonal_condition', COEFFICIENT)
        A,tag=self.named_matrix('A=',[[f'a_{{{i+1}{j+1}}}' for j in range(3)] for i in range(3)],y=-1.2,size=38,h_buff=.65,v_buff=.32)
        self.show(A,tag);diagonal=self.diagonal_guide(A);self.play(self.draw_element_guides(diagonal),run_time=.62)
        self.stop('D01_diagonal_positions')
        off=[(i,j) for i in range(3) for j in range(3) if i!=j]
        zones=VGroup(*[highlight(A.cell(i,j),DELETE,.06) for i,j in off])
        self.play(self.draw_element_guides(zones),Indicate(eq[-1],color=COEFFICIENT,scale_factor=1.12),run_time=.62)
        for i,j in off:self.change_cell(A,i,j,'0',MUTED,time=.23)
        self.play(FadeOut(zones),run_time=.25);self.stop('D01_canonical')
        self.same_page_examples(A,tag,focus,[diagonal],note,
            [[[3,0,0],[0,-2,0],[0,0,8]],[[5,0,0],[0,0,0],[0,0,3]]],
            [['a_{11}',0],[0,'a_{22}']],[[[-25,0],[0,12]],[[1,0],[0,0]],[[0,0],[0,0]]],'diagonal','D02')

    def diagonal_powers(self):
        self.page('قوى المصفوفة القطرية',related=True)
        self.statement('إذا كانت المصفوفة قطرية فإن قواها تُحسب برفع عناصر قطرها الرئيسي إلى القوة المطلوبة.')
        final=self.formula(r'A^k=\operatorname{diag}(a_{11}^k,a_{22}^k,\ldots,a_{nn}^k)',-2.6,32,ACCENT);self.show(final)
        self.teaching_pause('D03_power_formula')
        values=[r'a_{11}',r'a_{22}',r'a_{33}']
        A,tag=self.named_matrix('A=',[[values[i] if i==j else 0 for j in range(3)] for i in range(3)],x=-3.0,y=-.45,size=33,h_buff=.4,v_buff=.35)
        R,rtag=self.named_matrix('A^k=',[[v+'^k' if i==j else 0 for j in range(3)] for i,v in enumerate(values)],x=3.0,y=-.45,size=33,h_buff=.4,v_buff=.35)
        for i in range(3):R.cell(i,i).set_opacity(0)
        self.show(A,tag,R,rtag)
        self.teaching_pause('D03_power_operands')
        for i in range(3):
            boxes=VGroup(highlight(A.cell(i,i),WARM,.06),highlight(R.cell(i,i),COEFFICIENT,.06))
            self.play(self.draw_element_guides(boxes),run_time=.62)
            self.land_value(A.cell(i,i),R.cell(i,i),run_time=.65 if i<2 else .35)
            self.stop(f'D03_power_entry_{i+1}')
            self.play(FadeOut(boxes),run_time=.18)
        self.stop('D03_power_pattern')

    def example_one(self):
        self.example_page(1,'قوى المصفوفة القطرية')
        values=[3,-2,1]
        A,tag=self.named_matrix('A=',[[values[i] if i==j else 0 for j in range(3)] for i in range(3)],x=-3.1,y=.05,size=37,h_buff=.45,v_buff=.35)
        self.show(A,tag);self.stop('E01_given','question')
        previous=None
        for exponent in [2,3,'k']:
            diag=[str(v**exponent) if isinstance(exponent,int) else (f'({v})^k' if v<0 else f'{v}^k') for v in values]
            R,rtag=self.named_matrix(f'A^{exponent}=',[[diag[i] if i==j else 0 for j in range(3)] for i in range(3)],x=3.1,y=.05,size=34,h_buff=.45,v_buff=.35)
            for i in range(3):R.cell(i,i).set_opacity(0)
            if previous:self.play(FadeOut(previous),run_time=.3)
            self.show(R,rtag);previous=VGroup(R,rtag)
            for i,v in enumerate(values):
                guide=VGroup(highlight(A.cell(i,i),WARM,.06),highlight(R.cell(i,i),COEFFICIENT,.06))
                calc=self.formula(('('+str(v)+')' if v<0 else str(v))+f'^{exponent}'+('='+diag[i] if exponent!='k' else ''),-2.65,35)
                panel=self.calculation_panel(calc)
                self.play(self.draw_element_guides(guide),FadeIn(panel),Write(calc),run_time=.62)
                self.land_value(calc,R.cell(i,i),run_time=.5 if i<2 else .25)
                self.teaching_pause(f"E01_power_{exponent}_entry_{i+1}")
                self.play(FadeOut(guide),FadeOut(panel),FadeOut(calc),run_time=.15)
            self.stop(f'E01_power_{exponent}')
        final=self.formula(r'A^k=\operatorname{diag}(3^k,(-2)^k,1^k)',-2.65,33,ACCENT);self.show(final)
        self.stop('E01_general_power')

    def diagonal_product_work(self,diagonals,result,stage,size=30):
        n=len(result)
        mats=[matrix([[str(d[i]) if i==j else 0 for j in range(n)] for i in range(n)],size=size,h_buff=.3,v_buff=.3) for d in diagonals]
        R=matrix([[str(result[i]) if i==j else 0 for j in range(n)] for i in range(n)],size=size,h_buff=.35,v_buff=.3)
        for i in range(n):R.cell(i,i).set_opacity(0)
        items=[]
        for i,M in enumerate(mats):
            if i:items.append(math(r'\cdot',size))
            items.append(M)
        items.extend([math('=',size),R])
        row=VGroup(*items).arrange(RIGHT,buff=.28)
        self.fit_width(row,12).move_to([0,-.35,0]);self.show(row)
        self.stop(stage+'_given')
        for i in range(n):
            guides=VGroup(*[highlight(M.cell(i,i),COEFFICIENT,.06) for M in [*mats,R]])
            calc=MathTex(str(diagonals[0][i]),r'\cdot',str(diagonals[1][i]),r'\cdot',str(diagonals[2][i]),'=',str(result[i]),font_size=32).move_to([0,-2.55,0])
            panel=self.calculation_panel(calc)
            self.play(self.draw_element_guides(guides),FadeIn(panel),run_time=.62)
            self.show(calc[1],calc[3],time=.2)
            self.play(*[TransformFromCopy(M.cell(i,i),calc[2*k]) for k,M in enumerate(mats)],run_time=.6 if i==0 else .35)
            self.show(calc[-2:],time=.35 if i==0 else .22)
            self.land_value(calc[-1],R.cell(i,i),run_time=.5 if i==0 else .25)
            self.stop(stage+f'_diagonal_{i+1}')
            self.play(FadeOut(guides),FadeOut(panel),FadeOut(calc),run_time=.2)
        self.product_answer=R
        return row

    def diagonal_product(self):
        self.page('حاصل ضرب المصفوفات القطرية',related=True)
        self.statement('حاصل ضرب أي عدد من المصفوفات القطرية من نفس النوع هو مصفوفة قطرية، وعناصر قطرها الرئيسي يساوي حاصل ضرب العناصر المتناظرة.',size=25)
        self.diagonal_product_work([['a_1','a_2','a_3'],['b_1','b_2','b_3'],['c_1','c_2','c_3']],['a_1b_1c_1','a_2b_2c_2','a_3b_3c_3'],'D04_product',size=31)
        final=self.formula(r'\operatorname{diag}(a_i)\operatorname{diag}(b_i)\cdots=\operatorname{diag}(a_ib_i\cdots)',-2.55,30,ACCENT);self.show(final)
        self.stop('D04_general_product')

    def example_two(self):
        self.example_page(2,'حاصل ضرب مصفوفات قطرية')
        self.diagonal_product_work([[-1,2,4],[3,5,7],[5,-2,3]],[-15,-20,84],'E02_product',size=35)
        self.stop('E02_product_result')

    def diagonal_commutativity(self):
        self.page('تبادل حاصل ضرب المصفوفات القطرية',related=True)
        self.statement('إذا كانت مصفوفتان قطريتين من نفس النوع، فإن حاصل ضربهما مصفوفة قطرية وتكون عملية الضرب تبديلية.')
        first=MathTex('AB','=',r'\begin{bmatrix}a&0\\0&b\end{bmatrix}',
            r'\begin{bmatrix}c&0\\0&d\end{bmatrix}','=',r'\begin{bmatrix}ac&0\\0&bd\end{bmatrix}',font_size=31)
        self.fit_width(first,11.5).move_to([0,.2,0]);self.show(first)
        self.stop('D05_AB')
        second=first.copy().shift(DOWN*1.75)
        self.play(TransformFromCopy(first,second),run_time=.6)
        self.play(Swap(second[2],second[3]),run_time=.5)
        newname=math('BA',31).move_to(second[0])
        newresult=math(r'\begin{bmatrix}ca&0\\0&db\end{bmatrix}',31).move_to(second[-1])
        self.play(Transform(second[0],newname),Transform(second[-1],newresult),run_time=.45)
        self.show(self.formula('AB=BA',-3.0,36,COEFFICIENT));self.stop('D05_equal_products')

    def scalar_matrix(self):
        self.page('المصفوفة القياسية (العددية)')
        note=self.definition_text('هي مصفوفة قطرية تكون جميع عناصر قطرها الرئيسي متساوية وقيمتها ثابتة.')
        focus,eq=self.top_condition([r'A=[a_{ij}]_{n\times n}',r'\quad',r'a_{ij}=k',r'\quad(i=j)',r',\qquad a_{ij}=0',r'\quad(i\ne j)'],size=28)
        self.stop('S01_general_condition_first')
        diag=[r'a_{11}',r'a_{22}',r'a_{33}']
        A,tag=self.named_matrix('A=',[[diag[i] if i==j else 0 for j in range(3)] for i in range(3)],y=-1.2,size=38,h_buff=.55,v_buff=.32)
        self.show(A,tag)
        self.play(Indicate(eq[3],color=COEFFICIENT,scale_factor=1.12),run_time=.45)
        for i in range(3):
            box=highlight(A.cell(i,i),COEFFICIENT,.06);self.play(self.draw_element_guides(box),run_time=.62)
            self.change_cell(A,i,i,'k',COEFFICIENT,time=.45 if i==0 else .3)
            self.stop(f'S01_equal_diagonal_{i+1}');self.play(FadeOut(box),run_time=.15)
        self.same_page_examples(A,tag,focus,[],note,[[[3,0,0],[0,3,0],[0,0,3]]],
            [['k',0],[0,'k']],[[[5,0],[0,5]]],'scalar','S01')
        self.page('المصفوفة القياسية (العددية)',related=True)
        self.statement('لاحظ أن المصفوفة القياسية هي مصفوفة الوحدة مضروبة في عدد قياسي.')
        final=self.formula(r'A_n=kI_n',-2.6,36);self.show(final)
        self.teaching_pause('S02_scalar_product_formula')
        I=matrix([[1,0,0],[0,1,0],[0,0,1]],size=37,h_buff=.45,v_buff=.28)
        R=matrix([['k',0,0],[0,'k',0],[0,0,'k']],size=37,h_buff=.45,v_buff=.28)
        coefficient=math(r'k\cdot',40)
        row=VGroup(coefficient,I,math('=',37),R).arrange(RIGHT,buff=.5).move_to([0,-.55,0])
        for i in range(3):R.cell(i,i).set_opacity(0)
        self.show(row);self.stop('S02_k_times_identity')
        for i in range(3):
            self.play(Indicate(I.cell(i,i),color=COEFFICIENT),run_time=.3)
            self.land_value(coefficient,R.cell(i,i),run_time=.5 if i==0 else .3)
            self.teaching_pause(f'S02_scalar_product_entry_{i+1}')
        self.stop('S02_scalar_product_result')

    def triangular_matrices(self):
        symbols=[[f'a_{{{i+1}{j+1}}}' for j in range(3)] for i in range(3)]
        upper=[[symbols[i][j] if i<=j else '0' for j in range(3)] for i in range(3)]
        source={
            'upper':('المصفوفة المثلثية العلوية','هي مصفوفة مربعة تكون فيها العناصر أسفل القطر الرئيسي أصفار.',r'i>j',
                     [[[3,-1,6],[0,5,4],[0,0,2]],[[0,3,-1],[0,2,0],[0,0,1]]],
                     [['a_{11}','a_{12}'],[0,'a_{22}']],[[[1,2],[0,4]],[[0,9],[0,0]],[[0,0],[0,0]]]),
            'lower':('المصفوفة المثلثية السفلية','هي مصفوفة مربعة تكون فيها العناصر أعلى القطر الرئيسي أصفار.',r'i<j',
                     [[[5,0,0],[-1,3,0],[2,-1,8]],[[0,0,0],[3,-1,0],[0,0,12]]],
                     [['a_{11}',0],['a_{21}','a_{22}']],[[[-6,0],[2,5]],[[0,0],[15,0]],[[0,0],[0,0]]])}
        for index,kind in enumerate(['upper','lower'],1):
            title,text,relation,examples3,symbolic2,examples2=source[kind]
            self.page(title);note=self.definition_text(text)
            focus,eq=self.top_condition([r'A=[a_{ij}]_{n\times n}',r'\Longrightarrow',r'a_{ij}=0',r'\quad\forall',relation])
            self.stop(f'T0{index}_condition_first')
            A,tag=self.named_matrix('A=',symbols if kind=='upper' else upper,y=-1.2,size=38,h_buff=.6,v_buff=.32)
            self.show(A,tag);guide=self.diagonal_guide(A);self.play(self.draw_element_guides(guide),run_time=.62)
            zero_indices=[(i,j) for i in range(3) for j in range(3) if (i>j if kind=='upper' else i<j)]
            zeros=VGroup(*[highlight(A.cell(i,j),DELETE,.07) for i,j in zero_indices])
            if kind=='lower':
                old=VGroup(*[highlight(A.cell(i,j),DELETE,.07) for i in range(3) for j in range(i)])
                self.play(self.draw_element_guides(old),run_time=.62);self.play(ReplacementTransform(old,zeros),run_time=.52,rate_func=smooth)
                for i in range(3):
                    for j in range(i):self.change_cell(A,i,j,symbols[i][j],WHITE,time=.18)
            else:self.play(self.draw_element_guides(zeros),run_time=.62)
            self.play(Indicate(eq[-1],color=COEFFICIENT,scale_factor=1.12),run_time=.45)
            for i,j in zero_indices:self.change_cell(A,i,j,'0',MUTED,time=.23)
            self.stop(f'T0{index}_zero_region')
            self.same_page_examples(A,tag,focus,[guide,zeros],note,examples3,symbolic2,examples2,kind,f'T0{index}')
        self.page('المصفوفات المثلثية',related=True)
        U,utag=self.named_matrix('U=',symbols,x=-3,y=-1.05,size=35,h_buff=.5,v_buff=.30)
        L,ltag=self.named_matrix('L=',symbols,x=3,y=-1.05,size=35,h_buff=.5,v_buff=.30)
        self.show(ar('علوية',25,WHITE,WEIGHT_BOLD).move_to([-3,1.55,0]),ar('سفلية',25,WHITE,WEIGHT_BOLD).move_to([3,1.55,0]))
        uf,ue=self.top_condition([r'a_{ij}=0',r'\quad(i>j)'],x=-3,width=5.2,size=29)
        lf,le=self.top_condition([r'a_{ij}=0',r'\quad(i<j)'],x=3,width=5.2,size=29)
        self.show(U,utag,L,ltag)
        self.play(self.draw_element_guides(self.diagonal_guide(U)),self.draw_element_guides(self.diagonal_guide(L)),run_time=.62)
        for M,eq,kind in [(U,ue,'upper'),(L,le,'lower')]:
            pairs=[(i,j) for i in range(3) for j in range(3) if (i>j if kind=='upper' else i<j)]
            zones=VGroup(*[highlight(M.cell(i,j),DELETE,.07) for i,j in pairs])
            self.play(self.draw_element_guides(zones),Indicate(eq[-1],color=COEFFICIENT,scale_factor=1.12),run_time=.62)
            for i,j in pairs:self.change_cell(M,i,j,'0',MUTED,time=.2)
            self.stop('T02_comparison_'+kind)
        self.stop('T02_upper_lower_comparison')

    def symmetric_matrix(self):
        self.page('المصفوفة المتماثلة')
        note=self.definition_text('هي مصفوفة مربعة تكون عناصرها المتناظرة حول القطر الرئيسي متماثلة (نفس القيمة والإشارة).')
        focus,eq=self.top_condition([r'A=[a_{ij}]_{n\times n}',r'\Longrightarrow',r'a_{ij}=a_{ji}'])
        self.stop('SY01_condition_first')
        self.teaching_loop(eq[-1], 'SY01_equal_pair_condition', COEFFICIENT)
        A,tag=self.named_matrix('A=',[[f'a_{{{i+1}{j+1}}}' for j in range(3)] for i in range(3)],y=-1.2,size=38,h_buff=.6,v_buff=.32)
        self.show(A,tag);guide=self.diagonal_guide(A);self.play(self.draw_element_guides(guide),run_time=.62)
        for index,(i,j,value) in enumerate([(0,1,'x'),(0,2,'y'),(1,2,'z')]):
            color=[WARM,ACCENT,VARIABLE][index]
            boxes=VGroup(highlight(A.cell(i,j),color,.07),highlight(A.cell(j,i),color,.07))
            self.play(self.draw_element_guides(boxes),Indicate(eq[-1],color=COEFFICIENT,scale_factor=1.12),run_time=.62)
            self.change_cell(A,i,j,value,color,time=.3)
            self.change_cell(A,j,i,value,color,time=.45 if index<2 else .25)
            self.stop(f'SY01_mirrored_pair_{index+1}');self.play(FadeOut(boxes),run_time=.18)
        self.same_page_examples(A,tag,focus,[guide],note,
            [[[1,3,-6],[3,4,5],[-6,5,2]],[[1,0,0],[0,1,0],[0,0,1]]],
            [['a_{11}','a_{12}'],['a_{21}','a_{22}']],[[[5,-5],[-5,12]],[[0,3],[3,0]],[[0,0],[0,0]]],'symmetric','SY01')

    def skew_symmetric_matrix(self):
        self.page('المصفوفة ملتوية التماثل (عكسية التماثل)')
        note=self.definition_text('هي مصفوفة مربعة تكون عناصر قطرها الرئيسي أصفار، وتكون عناصرها المتناظرة حول القطر الرئيسي معكوسة التماثل (نفس القيمة وعكس الإشارة).')
        focus,eq=self.top_condition([r'A=[a_{ij}]_{n\times n}',r'\Longrightarrow',r'a_{ij}=-a_{ji}',r'\qquad',r'a_{ii}=0'],y=.3)
        self.stop('SK01_condition_first')
        self.teaching_loop(eq[2], 'SK01_opposite_pair_condition', COEFFICIENT)
        A,tag=self.named_matrix('A=',[[f'a_{{{i+1}{j+1}}}' for j in range(3)] for i in range(3)],y=-1.2,size=38,h_buff=.6,v_buff=.32)
        self.show(A,tag)
        diagonal=self.diagonal_guide(A,COEFFICIENT);self.play(self.draw_element_guides(diagonal),Indicate(eq[-1],color=COEFFICIENT,scale_factor=1.12),run_time=.62)
        for i in range(3):self.change_cell(A,i,i,'0',MUTED,time=.25)
        self.stop('SK01_zero_diagonal')
        for index,(i,j,value) in enumerate([(0,1,'x'),(0,2,'y'),(1,2,'z')]):
            boxes=VGroup(highlight(A.cell(i,j),WARM,.07),highlight(A.cell(j,i),DELETE,.07))
            self.play(self.draw_element_guides(boxes),Indicate(eq[2],color=COEFFICIENT,scale_factor=1.12),run_time=.62)
            self.change_cell(A,i,j,value,WARM,time=.3)
            self.change_cell(A,j,i,'-'+value,DELETE,time=.45 if index<2 else .25)
            self.stop(f'SK01_opposite_pair_{index+1}');self.play(FadeOut(boxes),run_time=.18)
        self.same_page_examples(A,tag,focus,[diagonal],note,
            [[[0,4,9],[-4,0,-8],[-9,8,0]],[[0,-3,0],[3,0,0],[0,0,0]]],
            [['a_{11}','a_{12}'],['a_{21}','a_{22}']],[[[0,2],[-2,0]],[[0,-3],[3,0]],[[0,0],[0,0]]],'skew','SK01')

    def idempotent_matrix(self):
        self.page('المصفوفة الجامدة (الدورية)')
        self.definition_text('هي مصفوفة مربعة تحقق الشرط التالي:')
        self.top_condition([r'A^2=A'],indices=False,size=36)
        self.teaching_pause('ID01_definition_formula')
        values=[[1,-1],[0,0]]
        A=matrix(values,size=38);B=matrix(values,size=38);R=matrix(values,size=38)
        label=math('A^2=',38);dot=math(r'\cdot',38);equal=math('=',38)
        row=VGroup(label,A,dot,B,equal,R).arrange(RIGHT,buff=.45)
        self.fit_width(row,11.8).move_to([0,-.45,0])
        self.show(label,A,dot,B);self.stop('ID01_given')
        self.show(equal,time=.25)
        self.play(TransformFromCopy(VGroup(A,B),R),run_time=.8)
        self.stop('ID01_equal_result')
        I,itag=self.named_matrix('I_3=',[[1,0,0],[0,1,0],[0,0,1]],x=-3.1,y=-2.45,size=29,h_buff=.35,v_buff=.22)
        O,otag=self.named_matrix(r'O_{3\times3}=',[[0,0,0],[0,0,0],[0,0,0]],x=3.1,y=-2.45,size=29,h_buff=.35,v_buff=.22)
        self.show(I,itag,O,otag)
        self.stop('ID01_identity_zero')

    def symmetry_observations(self):
        self.page('ملاحظات هامة')
        self.statement('مصفوفة الوحدة والمصفوفة الصفرية والمصفوفة القطرية هي مصفوفات متماثلة.')
        examples=[('I_3=',[[1,0,0],[0,1,0],[0,0,1]],-3.6),('O_{3\\times3}=',[[0,0,0],[0,0,0],[0,0,0]],0),
                  ('D=',[['a_{11}',0,0],[0,'a_{22}',0],[0,0,'a_{33}']],4.1)]
        for index,(name,values,x) in enumerate(examples):
            A,tag=self.named_matrix(name,values,x=x,y=-.65,size=31,h_buff=.40,v_buff=.28)
            self.show(A,tag)
            for i,j in [(0,1),(0,2),(1,2)]:
                pair=VGroup(highlight(A.cell(i,j),WARM,.05),highlight(A.cell(j,i),WARM,.05))
                self.play(self.draw_element_guides(pair),run_time=.62)
                self.land_value(A.cell(i,j),A.cell(j,i),run_time=.3)
                self.play(FadeOut(pair),run_time=.15)
            self.stop(f'N01_symmetric_structure_{index+1}')
        self.stop('N01_all_three_visible')
        self.page('ملاحظات هامة',related=True)
        self.show(ar('متماثلة',25,WHITE,WEIGHT_BOLD).move_to([3,1.55,0]),ar('عكسية التماثل',25,WHITE,WEIGHT_BOLD).move_to([-3,1.55,0]))
        divider=Line([0,1.8,0],[0,-3.1,0],color=MUTED,stroke_width=1.3);self.show(divider)
        S=matrix([['a','b','c'],['b','d','e'],['c','e','f']],x=1.55,y=-1.1,size=27,h_buff=.30,v_buff=.27)
        ST=matrix([['a','b','c'],['b','d','e'],['c','e','f']],x=4.55,y=-1.1,size=27,h_buff=.30,v_buff=.27)
        slabel=math('A',27).next_to(S,UP,buff=.24);stlabel=math('A^T',27).next_to(ST,UP,buff=.24)
        self.show(S,slabel);self.rotate_copy(S,ST);self.show(stlabel,time=.25)
        self.top_condition([r'A=A^T'],indices=False,x=3,width=5.2,size=32)
        self.stop('N02_symmetric_transpose')
        K=matrix([[0,'x','y'],['-x',0,'z'],['-y','-z',0]],x=-4.55,y=-1.1,size=27,h_buff=.30,v_buff=.27)
        KT=matrix([[0,'-x','-y'],['x',0,'-z'],['y','z',0]],x=-1.55,y=-1.1,size=27,h_buff=.30,v_buff=.27)
        klabel=math('A',27).next_to(K,UP,buff=.24);ktlabel=math('A^T',27).next_to(KT,UP,buff=.24)
        self.show(K,klabel);self.rotate_copy(K,KT);self.show(ktlabel,time=.25);self.stop('N02_skew_transpose')
        for i,j,value in [(0,1,'x'),(0,2,'y'),(1,2,'z'),(1,0,'-x'),(2,0,'-y'),(2,1,'-z')]:
            self.change_cell(KT,i,j,value,ACCENT,time=.22)
        self.play(Transform(ktlabel,math('-A^T',27).move_to(ktlabel)),run_time=.35)
        self.top_condition([r'A=-A^T'],indices=False,x=-3,width=5.2,size=32)
        self.stop('N02_skew_negative_transpose')

    def symmetric_constructions(self):
        self.page('ملاحظات هامة',related=True)
        self.statement('إذا كانت المصفوفة مربعة، فإن مجموعها مع محورتها مصفوفة متماثلة.')
        focus,eq=self.top_condition([r'S=A+A^T'],indices=False,size=35)
        self.stop('N03_sum_definition')
        chain=self.proof_chain([r'S^T',r'=(A+A^T)^T',r'=A^T+A',r'=A+A^T',r'=S'],y=-.85,size=32,stage='N03_sum_proof',copy_steps=True,source=eq)
        final=self.formula(r'S^T=S',-2.5,38,WARM);self.show(final);self.result_frame(final,color=WARM);self.stop('N03_symmetric_result')
        self.page('ملاحظات هامة',related=True)
        self.statement('حاصل ضرب المصفوفة في محورتها، بأي من الترتيبين، مصفوفة متماثلة.')
        focus,eq=self.top_condition([r'AA^T',r'\quad,\quad',r'A^TA'],indices=False,size=35)
        self.teaching_pause('N04_product_formula')
        first=self.proof_chain([r'(AA^T)^T',r'=(A^T)^T A^T',r'=AA^T'],y=-.65,size=35,stage='N04_product_left',copy_steps=True,source=eq[0])
        self.result_frame(first[-1]);self.teaching_pause("N04_product_left_boxed")
        second=self.proof_chain([r'(A^TA)^T',r'=A^T(A^T)^T',r'=A^TA'],y=-2.15,size=35,stage='N04_product_right',copy_steps=True,source=eq[2])
        self.result_frame(second[-1])
        self.stop('N04_both_products')
        self.page('ملاحظات هامة',related=True)
        self.statement('الفرق بين المصفوفة ومحورتها مصفوفة عكسية التماثل.')
        focus,eq=self.top_condition([r'K=A-A^T'],indices=False,size=35)
        self.stop('N05_difference_definition')
        chain=self.proof_chain([r'K^T',r'=(A-A^T)^T',r'=A^T-A',r'=-(A-A^T)',r'=-K'],y=-.85,size=32,stage='N05_difference_proof',copy_steps=True,source=eq)
        final=self.formula(r'K^T=-K',-2.5,38,ACCENT);self.show(final);self.result_frame(final,color=ACCENT);self.stop('N05_skew_result')

    def matrix_decomposition(self):
        self.page('ملاحظات هامة',related=True)
        self.statement('يمكن كتابة أي مصفوفة مربعة كمجموع مصفوفة متماثلة ومصفوفة عكسية التماثل.')
        A,tag=self.named_matrix('A=',[['a','b'],['c','d']],x=-2.7,y=.2,size=34)
        T,ttag=self.named_matrix('A^T=',[['a','c'],['b','d']],x=2.7,y=.2,size=34)
        self.show(A,tag);self.stop('DEC01_original')
        self.rotate_copy(A,T);self.show(ttag,time=.3);self.stop('DEC01_transpose')
        plus=math(r'A+A^T',33,WARM).move_to([-3,-1.7,0])
        minus=math(r'A-A^T',33,ACCENT).move_to([3,-1.7,0])
        self.play(TransformFromCopy(VGroup(tag,ttag),plus),run_time=.6)
        self.play(TransformFromCopy(VGroup(tag,ttag),minus),run_time=.6)
        self.stop('DEC01_two_branches')
        X=math(r'X=\frac12(A+A^T)',33,WARM).move_to(plus)
        Y=math(r'Y=\frac12(A-A^T)',33,ACCENT).move_to(minus)
        self.play(ReplacementTransform(plus,X),run_time=.6)
        self.play(ReplacementTransform(minus,Y),run_time=.6)
        captions=VGroup(ar('متماثلة',23,WARM,WEIGHT_BOLD).move_to([-3,-2.5,0]),ar('عكسية التماثل',23,ACCENT,WEIGHT_BOLD).move_to([3,-2.5,0]))
        self.show(captions);self.stop('DEC01_parts')
        self.play(FadeOut(A),FadeOut(T),FadeOut(tag),FadeOut(ttag),run_time=.35)
        together=self.formula(r'X+Y',.35,43)
        self.play(TransformFromCopy(VGroup(X,Y),together),run_time=.6)
        cancellation=self.formula(r'\frac12(A+A^T)+\frac12(A-A^T)=A',.35,35)
        self.play(ReplacementTransform(together,cancellation),run_time=.7);self.stop('DEC01_recombine')
        final=self.formula(r'A=X+Y',.35,43,COEFFICIENT)
        self.play(ReplacementTransform(cancellation,final),run_time=.7);self.result_frame(final);self.stop('DEC01_final_decomposition')

    def example_three(self):
        self.example_page(3,'تحليل المصفوفة إلى جزأين')
        A,tag=self.named_matrix('A=',[[2,4],[-2,6]],x=-3,y=.9,size=33)
        T,ttag=self.named_matrix('A^T=',[[2,-2],[4,6]],x=3,y=.9,size=33)
        self.show(A,tag);self.rotate_copy(A,T);self.show(ttag,time=.25);self.stop('E03_given_transpose')
        for index,(name,op,total,result,y) in enumerate([
            ('X','+',[[4,2],[2,12]],[[2,1],[1,6]],-.65),
            ('Y','-',[[0,6],[-6,0]],[[0,3],[-3,0]],-2.20)],1):
            left=A.copy().scale(28/33);right=T.copy().scale(28/33)
            subtotal=matrix(total,size=28,h_buff=.35,v_buff=.23)
            answer=matrix(result,size=28,h_buff=.35,v_buff=.23)
            lp=math('(',28).stretch_to_fit_height(left.height+.06)
            rp=math(')',28).stretch_to_fit_height(left.height+.06)
            items=[math(name+'=',29),math(r'\frac12',29),lp,left,math(op,29),right,rp,math('=',29),math(r'\frac12',29),subtotal,math('=',29),answer]
            row=VGroup(*items).arrange(RIGHT,buff=.17);self.fit_width(row,12).move_to([0,y,0])
            self.show(*[items[k] for k in [0,1,2,4,6]],time=.3)
            self.play(TransformFromCopy(A,left),TransformFromCopy(T,right),run_time=.6)
            self.stop(f'E03_{name}_whole_operation')
            self.show(items[7],items[8],time=.25)
            self.play(TransformFromCopy(VGroup(left,right),subtotal),run_time=.65)
            self.stop(f'E03_{name}_sum_or_difference')
            self.play(Indicate(items[8],color=COEFFICIENT),run_time=.35)
            self.show(items[10],time=.2)
            self.play(TransformFromCopy(subtotal,answer),run_time=.65)
            self.stop(f'E03_{name}_half_result')
        self.clean(keep=(self.header,self.heading))
        X=matrix([[2,1],[1,6]],x=-3,y=-.2,size=33)
        Y=matrix([[0,3],[-3,0]],x=0,y=-.2,size=33)
        A.move_to([3,-.2,0])
        label=math('A=X+Y=',33).next_to(X,LEFT,buff=.25)
        plus=math('+',33).move_to([-1.5,-.2,0]);equal=math('=',33).move_to([1.5,-.2,0])
        self.show(X,Y,label,plus,equal)
        self.play(TransformFromCopy(VGroup(X,Y),A),run_time=.7)
        symmetric=VGroup(highlight(X.cell(0,1),WARM,.07),highlight(X.cell(1,0),WARM,.07))
        skew=VGroup(highlight(Y.cell(0,1),ACCENT,.07),highlight(Y.cell(1,0),ACCENT,.07),highlight(Y.cell(0,0),MUTED,.07),highlight(Y.cell(1,1),MUTED,.07))
        self.play(self.draw_element_guides(symmetric),self.draw_element_guides(skew),run_time=.62)
        self.show(math('X=X^T',30,WARM).move_to([-3,-1.8,0]),math('Y=-Y^T',30,ACCENT).move_to([0,-1.8,0]))
        self.stop('E03_final_structure_verification')

    def product_closure(self):
        self.page('ملاحظات هامة',related=True)
        subtitle=ar('حاصل ضرب المصفوفات من النوع نفسه',26,WHITE,WEIGHT_BOLD)
        subtitle.next_to(self.heading,DOWN,buff=.25,aligned_edge=RIGHT);self.show(subtitle)
        patterns=[('قطرية','diagonal',WARM),('مثلثية سفلية','lower',ACCENT),('مثلثية علوية','upper',VARIABLE)]
        for index,(name,kind,color) in enumerate(patterns):
            values=[[r'\ast' if (i==j if kind=='diagonal' else (i>=j if kind=='lower' else i<=j)) else 0 for j in range(3)] for i in range(3)]
            zeros=[(i,j) for i in range(3) for j in range(3) if values[i][j]==0]
            y=.45-index*1.55
            factors=[matrix(values,size=26,h_buff=.32,v_buff=.20) for _ in range(3)]
            row=VGroup(factors[0],math(r'\cdot',27),factors[1],math('=',27),factors[2]).arrange(RIGHT,buff=.4)
            self.fit_width(row,8.5).move_to([-1.1,y,0])
            for i in range(3):
                for j in range(3):factors[2].cell(i,j).set_opacity(0)
            caption=ar(name,23,color,WEIGHT_BOLD).to_edge(RIGHT,buff=.75).set_y(y)
            self.show(row,caption,time=.35)
            region=VGroup(*[highlight(M.cell(i,j),color,.045) for M in factors[:2] for i,j in zeros])
            self.play(self.draw_element_guides(region),run_time=.62)
            for i,j in zeros:self.land_value(factors[0].cell(i,j),factors[2].cell(i,j),run_time=.18)
            allowed=[(i,j) for i in range(3) for j in range(3) if (i,j) not in zeros]
            flying=[factors[2].cell(i,j).copy().set_opacity(1) for i,j in allowed]
            self.play(*[TransformFromCopy(factors[0].cell(i,j),target) for (i,j),target in zip(allowed,flying)],run_time=.45)
            for i,j in allowed:factors[2].cell(i,j).set_opacity(1)
            self.remove(*flying)
            self.play(FadeOut(region),run_time=.2)
            self.result_frame(factors[2],color=color)
            self.stop(f'CL01_structure_{index+1}')

    def board_question(self,number,data,question,text,homework=False):
        self.clean(keep=tuple(m for m in (self.header,self.heading) if m is not None))
        if homework:self.homework(number)
        else:
            heading=ar('تمرين '+str(number),32,ACCENT,WEIGHT_BOLD).to_edge(RIGHT,buff=.6).set_y(3.12)
            if self.heading is not None:self.play(ReplacementTransform(self.heading,heading),run_time=.35)
            else:self.show(heading,time=.3)
            self.heading=heading
        texts=text if isinstance(text,list) else [text]
        paragraphs=[rtl_text_box(t,max_width=12,max_height=1,font_size=24,min_font_size=24,color=WHITE,line_spacing=.12) for t in texts]
        note=VGroup(*paragraphs).arrange(DOWN,buff=.12,aligned_edge=RIGHT)
        note.next_to(self.heading,DOWN,buff=.25,aligned_edge=RIGHT);self.show(note)
        given=math(data,28);separator=math(';',28);ask=math(question,28,COEFFICIENT)
        row=VGroup(given,separator,ask).arrange(RIGHT,buff=.55);self.fit_width(row,11.8)
        row.next_to(note,DOWN,buff=.3).to_edge(LEFT,buff=.62)
        self.show(row);self.stop(('H' if homework else 'EX')+f'{number:02d}_question','board solution')

    def exercises(self):
        self.clean(keep=(self.header,))
        self.board_header_center=self.header.get_center().copy()
        self.play(self.header.animate.shift(UP*.42).set_opacity(0),run_time=.35)
        intro=ar('تمارين متنوعة',46,WHITE,WEIGHT_BOLD).move_to([0,.2,0])
        self.show(intro);self.stop('EX00_section')
        target=ar('تمارين متنوعة',32,ACCENT,WEIGHT_BOLD).to_edge(RIGHT,buff=.6).set_y(3.12)
        self.play(Transform(intro,target),run_time=.6);self.heading=intro
        questions=[
            (r'A^3=\begin{bmatrix}1&30\\0&-8\end{bmatrix}',r'A=?',
             ['اذا كانت ‎A‎ مصفوفة مثلثية علوية وكانت :','فأوجد المصفوفة ‎A‎.']),
            (r'A=\begin{bmatrix}a&1&d\\e&b&-4\\8&f&c\end{bmatrix}',r'a+2f+d-2e=?',
             'اذا كانت ‎A‎ مصفوفة ملتوية التماثل.'),
            (r'A=\begin{bmatrix}2&a-2b+2c&2a+b+2c\\0&5&a+c\\-2&3&7\end{bmatrix}',r'a+b+c=?',
             'اذا كانت ‎A‎ مصفوفة متماثلة.'),
            (r'A=\begin{bmatrix}1&0\\1&x+1\\1&0\end{bmatrix},\quad B=\begin{bmatrix}0&x-1&-x\\1&-1&0\end{bmatrix}',r'x=?',
             'أوجد قيم ‎x‎ التي تجعل المصفوفة ‎BA‎ مصفوفة قطرية.')]
        for number,(data,question,text) in enumerate(questions,1):self.board_question(number,data,question,text)

    def homework_section(self):
        self.clean(keep=(self.header,))
        if hasattr(self,'board_header_center'):
            self.play(self.header.animate.move_to(self.board_header_center).set_opacity(1),run_time=.45)
        else:self.play(self.header.animate.set_opacity(1),run_time=.3)
        self.board_question(1,
            r'\begin{bmatrix}1&2&3\\4&c&1\\2c&-4&-2\end{bmatrix}\begin{bmatrix}1&1+c&6\\2&c&-4\\c&1&-2\end{bmatrix}',
            r'c=?','أوجد قيمة ‎c‎ التي تجعل المصفوفة التالية متماثلة.',homework=True)


    def diagonal_power_application(self):
        diagonal_power_application(self)

    def skew_application(self):
        skew_application(self)

    def lower_triangular_application(self):
        lower_triangular_application(self)

    def theoretical_test(self):
        self.clean(keep=(self.header,))
        if hasattr(self,'board_header_center'):
            self.play(self.header.animate.move_to(self.board_header_center).set_opacity(1),run_time=.35)
        self.theory()
        # Literal Word wording; no implied conditions added to the question.
        questions=[
            ([[('a','اذا كانت'),('m',r'A_{n\times n}'),('a','مصفوفة متماثلة، فإن'),('m',r'AA^T=-A^TA')]],False),
            ([[('a','اذا كانت'),('m',r'A_{n\times n}'),('a','مصفوفة قياسية (عددية) و'),('m',r'B_{n\times n}')],
              [('a','أي مصفوفة، فإن'),('m',r'AB=BA')]],True),
            ([[('a','اذا كانت'),('m',r'A=-A^T'),('a','فإن'),('m',r'a_{ii}=0'),('a','.')]],True),
            ([[('a','اذا كانت'),('m',r'A,B'),('a','مصفوفتان متماثلتان من نفس النوع فإن')],
              [('m',r'AB'),('a','مصفوفة متماثلة .')]],False),
            ([[('a','اذا كانت'),('m',r'A,B'),('a','مصفوفتان متماثلتان من نفس النوع فإن'),('m',r'(AB)^T=BA'),('a','.')]],True),
            ([[('a','اذا كانت'),('m',r'A'),('a','مصفوفة متماثلة،'),('m',r'B'),('a','مصفوفة ملتوية التماثل،')],
              [('a','المصفوفتان من نفس النوع فإن'),('m',r'(A+B)^T=A-B'),('a','.')]],True),
            ([[('a','اذا كانت'),('m',r'A'),('a','مصفوفة متماثلة فإن'),('m',r'A+A^T+I'),('a','تكون مصفوفة متماثلة.')]],True),
            ([[('a','المصفوفة التي تكون مصفوفة متماثلة ومثلثية علوية في نفس الوقت')],
              [('a','يجب أن تكون مصفوفة قطرية .')]],True),
        ]
        for i,(lines,truth) in enumerate(questions,1):
            self.clean(keep=(self.header,self.heading))
            note=VGroup(*[word_theory_line(self,segments,1.3-j*.65) for j,segments in enumerate(lines)])
            self.show(note);self.stop(f'T{i:02d}_question','student attempt')
            answer_center=(0,note.get_bottom()[1]-.95,0)
            application_timer(self,center=answer_center)
            color=ACCENT if truth else DELETE
            answer=ar('صح' if truth else 'خطأ',32,color,WEIGHT_BOLD).move_to(answer_center)
            box=SurroundingRectangle(answer,color=color,stroke_width=1.8,buff=.22)
            self.play(FadeIn(answer),Create(box),run_time=.65)
            self.stop(f'T{i:02d}_answer')
