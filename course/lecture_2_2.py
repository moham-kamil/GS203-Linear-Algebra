"""Lecture 2-2 — Matrix Reduction / اختزال المصفوفات.
Scientific source: source_sheets/Lecture_2_2.docx (unaltered).
Render: manim -qh --fps 60 lecture_2_2.py MatrixReductionLecture
Present: manim-slides present --full-screen MatrixReductionLecture
LECTURE_SECTION isolates a topic; LECTURE_QA_DIR records stable teaching states.
"""
import json
import os
from pathlib import Path
from manim import *
from lecture_framework import ar, en, math, matrix, ACCENT, MUTED, WARM, COEFFICIENT, WEIGHT_BOLD
from lecture_framework.visual_system import DELETE
from lecture_framework.reduction import ReductionLectureBase, row_operation_states, pivot_positions

config.max_files_cached=20000

PAPER=json.loads((Path(__file__).parent/'source_sheets/Lecture_2_2_content.json').read_text(encoding='utf-8'))
def sheet_matrix(paragraph,index=0):return PAPER[str(paragraph)]['matrices'][index]
def sheet_text(paragraph):return PAPER[str(paragraph)]['text'].strip()
def add(i,j,q):return ('add',i-1,j-1,str(q))
def swap(i,j):return ('swap',i-1,j-1,'1')
def scale(i,q):return ('scale',i-1,i-1,str(q))

EXAMPLE_A=sheet_matrix(34)
EXAMPLE1=[swap(1,2),add(3,1,-2),add(3,2,-3)]
EXAMPLE2=[add(1,3,3),add(2,3,1),add(1,2,1),scale(2,'1/2'),scale(3,-1)]
APPLICATION1=sheet_matrix(45)
APP1=[add(2,1,'-3/2'),add(3,1,'-5/2'),add(4,1,'-7/2'),add(3,2,-1),add(4,2,-1),add(4,3,-2)]
APPLICATION2=sheet_matrix(85)
APP2=[add(2,1,-1),swap(1,2),add(2,1,-2),add(3,1,-4),add(4,1,-5),
      add(3,2,-1),add(4,2,-2),swap(3,4),add(1,3,3),add(2,3,-10),scale(2,'1/7'),add(1,2,2)]
UNIQUE_A=sheet_matrix(93)
UNIQUE1=[add(2,1,-2),add(3,1,-1),add(3,2,-1),add(1,2,-2)]
UNIQUE2=[swap(1,3),add(2,1,-2),add(3,1,-1),add(3,2,-1),scale(2,-1),add(1,2,-3)]
EXERCISE2_SPECS=[
 [swap(1,2),scale(1,'1/2'),add(3,1,-3),scale(2,'1/2'),add(3,2,6),scale(3,'1/10'),add(2,3,'-3/2'),add(1,2,-2)],
 [add(2,1,2),add(3,1,-1),swap(2,3),add(3,2,4),scale(3,'1/9'),add(2,3,-1),scale(2,'-1/2'),add(1,3,-1),add(1,2,-2)],
 [add(3,2,-1),swap(1,3),add(2,1,-2),add(4,1,-4),swap(2,3),add(3,2,1),add(4,3,-1),scale(3,-1),add(1,3,-1),add(2,3,-2),add(1,2,-1)],
 [swap(1,2),add(3,1,-2),add(4,1,-2),add(5,1,-1),swap(2,3),add(3,2,-2),add(4,2,-2),add(5,2,-1),add(4,3,-1),scale(3,-1),add(2,3,-1),add(1,2,-1)]
]


class MatrixReductionLecture(ReductionLectureBase):
    CHAPTER_AR='الباب الثاني — العمليات الأولية والاختزال'
    LECTURE_AR='المحاضرة \u200e2-2\u200e'
    LECTURE_EN='Lecture 2-2'
    TITLE_AR='اختزال المصفوفات'
    TITLE_EN='Matrix Reduction'
    HEADER_TITLE_SCALE=.40

    def construct(self):
        sections=[('Intro','formal_intro'),('Reduction','reduction_definition'),
          ('Pivot','pivot_definition'),('Pivot row and column','pivot_row_column'),
          ('Row echelon form','ref_definition'),('REF examples','ref_gallery'),
          ('Gaussian elimination','gauss_algorithm'),('Example 1','example_one'),
          ('Application 1','application_one'),('Reduced row echelon form','rref_definition'),
          ('RREF examples','rref_gallery'),
          ('Gauss Jordan elimination','jordan_algorithm'),('Example 2','example_two'),
          ('Application 2','application_two'),('Uniqueness','uniqueness'),
          ('Exercise 1','exercise_one'),('Exercise 2','exercise_two'),('Homework','homework')]
        selected=os.getenv('LECTURE_SECTION')
        if selected and selected!='formal_intro':
            self.header=self.header_template();self.add(self.header)
            if selected=='exercise_two':
                self.header.shift(UP*.42).set_opacity(0);self.board_mode=True
        for name,method in sections:
            if selected and selected!=method:continue
            self.next_section(name);getattr(self,method)()

    def english_subtitle(self,text,y=1.76):
        label=en(text,24,MUTED).to_edge(RIGHT,buff=.68).set_y(y)
        self.show(label);return label

    def replace_matrix(self,old,values,excluded=None):
        """Conceptual starred diagrams only; numeric operations use the framework."""
        new=matrix(values,size=34,h_buff=.44,v_buff=.30)
        new.scale(min(1,old.height/new.height)).move_to(old)
        if excluded:self.exclude_region(new,*excluded,animate=False)
        self.play(*[Transform(old.cell(r,c),new.cell(r,c)) for r in range(old.nrows) for c in range(old.ncols)],
                  Transform(old.brackets,new.brackets),run_time=.75)
        self.remove(*old.get_family());self.add(new)
        return new

    def reduction_definition(self):
        self.page('اختزال المصفوفات')
        t=self.text(sheet_text(2),1.37,size=28);self.show(t);self.hold('RED_definition_text')
        names=[(sheet_text(3),r'\operatorname{REF}(A)'),
               (sheet_text(4),r'\operatorname{RREF}(A)')]
        form_titles=[]
        for i,(txt,formula) in enumerate(names):
            line=ar(f'{i+1}. {txt}',27,WHITE,WEIGHT_BOLD).to_edge(RIGHT,buff=.68).set_y(.40-i*.62)
            self.show(line);form_titles.append(line);self.hold(f'RED_form_{i+1}')
        mats=[matrix(sheet_matrix(5,i),size=27,h_buff=.28,v_buff=.23) for i in range(3)]
        for m,x in zip(mats,[-4.65,0,4.65]):m.move_to([x,-2.17,0])
        labels=[math(t,26,ACCENT).next_to(m,UP,buff=.23) for t,m in zip(['A',r'\operatorname{REF}(A)',r'\operatorname{RREF}(A)'],mats)]
        self.show(mats[0],labels[0]);self.hold('RED_original')
        for i in range(2):
            arr=self.operation_arrow(r'\sim',mats[i].get_right()[0]+.27,mats[i+1].get_left()[0]-.27,-2.17)
            arr[1].become(ar('عمليات صف أولية',18,WHITE).next_to(arr[0],UP,buff=.15))
            self.show(arr);self.play(TransformFromCopy(mats[i],mats[i+1]),FadeIn(labels[i+1]),run_time=.8)
            self.hold(f'RED_model_{i+1}')
        for i in range(2):
            self.play(Indicate(form_titles[i],color=ACCENT,scale_factor=1.035),
                      Indicate(mats[i+1],color=ACCENT,scale_factor=1.035),run_time=.85)
            self.hold(f'RED_match_{i+1}')


    def pivot_definition(self):
        self.page('عنصر الارتكاز',related=True)
        lines=[
          'في كل صف غير صفري، يسمى أول عنصر غير صفري من جهة اليسار',
          'بالعنصر الرئيسي أو عنصر الارتكاز ⁦(Pivot)⁩، ويُستخدم بشكل أساسي في عملية الحذف.'
        ]
        definition=VGroup(*[ar(t,27,WHITE) for t in lines]).arrange(DOWN,aligned_edge=RIGHT,buff=.16)
        definition.to_edge(RIGHT,buff=.68).set_y(1.30)
        self.show(definition);self.hold('PIV_definition_text')
        m=matrix(sheet_matrix(7),size=35,h_buff=.48,v_buff=.34).move_to([0,-1.05,0])
        q=math(r'a_1,a_2,a_3\ne0',29,WHITE).next_to(m,DOWN,buff=.35)
        self.show(m,q);self.hold('PIV_matrix')
        row=self.operation_box(m,0,ACCENT);small=self.pivot_marker(m,0,0,DELETE)
        self.play(Create(row),Create(small),run_time=.4)
        for r,c in [(0,0),(1,2),(2,3),(3,None)]:
            if r:
                self.play(Transform(row,self.operation_box(m,r,ACCENT)),
                          Transform(small,self.pivot_marker(m,r,0,DELETE)),run_time=.45)
            for j in range(1,(c+1 if c is not None else m.ncols)):
                self.play(Transform(small,self.pivot_marker(m,r,j,DELETE)),run_time=.23)
            if c is not None:
                self.play(Indicate(m.cell(r,c),color=COEFFICIENT,scale_factor=1.18),run_time=.65)
                self.hold(f'PIV_leading_entry_{r+1}')
            else:
                self.play(Wiggle(m,scale_value=1.015,rotation_angle=.012),run_time=.6)
                self.play(FadeOut(small),FadeOut(row),run_time=.3)
                self.hold('PIV_zero_row_no_pivot')


    def pivot_row_column(self):
        self.page('صف الارتكاز وعمود الارتكاز',related=True)
        t=self.text(sheet_text(9),1.43,size=28);self.show(t);self.hold('PIVRC_text')
        ms=[matrix(sheet_matrix(7),size=34,h_buff=.43,v_buff=.30).move_to([x,-.8,0]) for x in [-3.15,3.15]]
        self.show(ms[0]);self.play(TransformFromCopy(ms[0],ms[1]),run_time=.7)
        row=self.operation_box(ms[0],0,ACCENT);col=self.operation_box(ms[1],0,WARM,True)
        marks=VGroup(*[self.pivot_marker(m,0,0) for m in ms])
        def caption(text,n,m,color=ACCENT):
            a=ar(text,26,color,WEIGHT_BOLD);b=math(rf'a_{n}',30,WHITE)
            return VGroup(b,a).arrange(RIGHT,buff=.20).next_to(m,DOWN,buff=.4)
        a=caption('صف الارتكاز',1,ms[0]);b=caption('عمود الارتكاز',1,ms[1],WARM)
        self.play(Create(row),Create(col),Create(marks,lag_ratio=0),FadeIn(a),FadeIn(b),run_time=.45)
        self.hold('PIVRC_pivot_1')
        for n,(r,c) in enumerate([(1,2),(2,3)],2):
            self.play(Transform(row,self.operation_box(ms[0],r,ACCENT)),
                      Transform(col,self.operation_box(ms[1],c,WARM,True)),
                      Transform(marks,VGroup(*[self.pivot_marker(m,r,c) for m in ms])),
                      Transform(a,caption('صف الارتكاز',n,ms[0])),Transform(b,caption('عمود الارتكاز',n,ms[1],WARM)),run_time=.65)
            self.hold(f'PIVRC_pivot_{n}')


    def form_definition(self,reduced=False):
        self.page('المصفوفة الدرجية المختزلة' if reduced else 'المصفوفة الدرجية (السلمية)')
        lead=self.text(sheet_text(51 if reduced else 12),1.65,size=27)
        self.show(lead);self.hold('RREF_definition_text' if reduced else 'REF_definition_text')
        m=matrix(sheet_matrix(55 if reduced else 16),size=34,h_buff=.42,v_buff=.31).move_to([0,-1.90,0])
        q=None if reduced else math(r'a_1,a_2,a_3\ne0',27,WHITE).next_to(m,RIGHT,buff=.65)
        self.show(m,*([q] if q else []))
        conditions=[52,53,54] if reduced else [13,14,15]
        for i,p in enumerate(conditions):
            t=ar(f'{i+1}. '+sheet_text(p),26,WHITE)
            self.fit_width(t,12.0);t.to_edge(RIGHT,buff=.68).set_y(1.03-i*.56)
            self.show(t)
            if reduced and i==0:
                self.verify_form(m,False,'RREF_REF')
            elif reduced and i==1:
                guides=self.pivot_markers(m);self.play(Create(guides,lag_ratio=0),run_time=.4)
                self.play(*[Indicate(m.cell(r,c),color=COEFFICIENT,scale_factor=1.13) for r,c in pivot_positions(m.values)],run_time=.7)
                self.hold('RREF_condition_2');self.play(FadeOut(guides),run_time=.25)
            else:
                stage=('RREF' if reduced else 'REF')+f'_condition_{i+1}'
                guides=self.condition_guides(m,'column' if reduced else ['zero_rows','pivots','below'][i])
                if len(guides):self.play(Create(guides,lag_ratio=0),run_time=.45)
                self.hold(stage)
                if len(guides):self.play(FadeOut(guides),run_time=.25)
        if reduced:
            q=math(r'\operatorname{RREF}(A)=A_R',29,ACCENT).next_to(m,RIGHT,buff=.65)
            self.show(q);self.play(Create(self.result_box(q)),run_time=.4);self.hold('RREF_notation')

    def ref_definition(self):self.form_definition(False)
    def rref_definition(self):self.form_definition(True)


    def gallery(self,reduced=False):
        self.page('أمثلة على المصفوفة الدرجية المختزلة' if reduced else 'أمثلة على المصفوفة الدرجية',related=True)
        paragraphs=[58,59,60] if reduced else [19,20,21]
        for row,p in enumerate(paragraphs):
            data=PAPER[str(p)]['matrices'];n=len(data)
            for i,values in enumerate(data):
                m=matrix(values,size=35,h_buff=.36,v_buff=.35)
                m.move_to([(i-(n-1)/2)*3.1,1.05-row*1.95,0])
                self.show(m)
                self.verify_form(m,reduced,('RREF' if reduced else 'REF')+f'_gallery_{row+1}_{i+1}')
        self.hold(('RREF' if reduced else 'REF')+'_gallery_all')

    def ref_gallery(self):self.gallery(False)
    def rref_gallery(self):self.gallery(True)

    def algorithm_intro(self,reduced=False):
        form='الصورة الدرجية المختزلة' if reduced else 'الصورة الدرجية'
        label=ar(f'هي عملية تحويل أي مصفوفة إلى {form} باستخدام عمليات الصف الأولية.',26,WHITE)
        self.fit_width(label,12.1)
        return label.to_edge(RIGHT,buff=.68).set_y(1.55)

    def algorithm_step(self,old,p,n,prefix):
        target=self.text(f'{n}. '+sheet_text(p),1.22,size=27)
        if old is None:self.show(target);old=target
        else:self.play(Transform(old,target),run_time=.55)
        self.hold(prefix+f'_step_{n}_text');return old


    def gauss_algorithm(self):
        self.page('حذف جاوس')
        self.show(self.algorithm_intro(False));self.hold('GAUSS_definition_text')
        flow=self.reduction_flowchart(False);self.show(flow);self.hold('GAUSS_flowchart')
        # Reserve the pivot glyph widths before showing the stars. Entries then
        # transform at fixed anchors, so persistent column guides never jump.
        m=matrix(sheet_matrix(30,2),size=39,h_buff=.50,v_buff=.39).move_to([-2.30,-1.00,0])
        self.set_diagram_entries(m,sheet_matrix(24),animate=False)
        self.show(m);self.hold('GAUSS_matrix')
        self.flow_focus(flow,0)
        self.set_diagram_entries(m,sheet_matrix(26))
        col=self.active_column_box(m,0,0)
        self.play(Create(col),run_time=.4);self.hold('GAUSS_first_column')
        self.flow_focus(flow,1)
        pivot=self.pivot_marker(m,0,0)
        self.play(Create(pivot),run_time=.35);self.hold('GAUSS_first_pivot')
        self.flow_focus(flow,2)
        self.gauss_eliminate(m,sheet_matrix(28),'GAUSS_zeros_below')
        self.play(FadeOut(col),FadeOut(pivot),run_time=.3)
        self.flow_focus(flow,3);self.exclude_region(m,1,1);self.hold('GAUSS_remaining_submatrix')
        self.flow_repeat(flow);self.flow_focus(flow,0)
        self.set_diagram_entries(m,sheet_matrix(30,0),excluded=(1,1))
        col=self.active_column_box(m,1,1)
        self.play(Create(col),run_time=.4);self.hold('GAUSS_skip_zero_column')
        self.play(Wiggle(m,scale_value=1.012,rotation_angle=.01),run_time=.6)
        self.play(Transform(col,self.active_column_box(m,1,2)),run_time=.55)
        self.exclude_region(m,1,2);self.hold('GAUSS_next_nonzero_column')
        for n,r,c in [(2,1,2),(3,2,3)]:
            if n==3:
                self.flow_repeat(flow);self.flow_focus(flow,0)
                col=self.active_column_box(m,r,c)
                self.play(Create(col),run_time=.4);self.hold('GAUSS_last_column')
            self.flow_focus(flow,1)
            values=[row[:] for row in m.values];values[r][c]=rf'a_{n}'
            self.set_diagram_entries(m,values,excluded=(r,c))
            pivot=self.pivot_marker(m,r,c)
            self.play(Create(pivot),run_time=.35);self.hold(f'GAUSS_pivot_{n}')
            self.flow_focus(flow,2)
            self.gauss_eliminate(m,sheet_matrix(30,n-1),f'GAUSS_zeros_below_{n}',excluded=(r,c))
            self.play(FadeOut(col),FadeOut(pivot),run_time=.3)
            self.flow_focus(flow,3);self.exclude_region(m,r+1,c+1);self.hold(f'GAUSS_remaining_{n}')
        self.flow_focus(flow,None);self.restore_matrix(m)
        self.verify_form(m,False,'GAUSS_check')
        label=math(r'\operatorname{REF}(A)',31,ACCENT).next_to(m,DOWN,buff=.35)
        self.play(Create(self.result_box(m)),FadeIn(label),run_time=.4);self.hold('GAUSS_final')

    def example_one(self):
        self.page('مثال 1 — إيجاد الصورة الدرجية',related=True)
        self.reduction_run(EXAMPLE_A,EXAMPLE1,'E01',result_name=r'\operatorname{REF}(A)',
            explanations={0:'نبدل الصف الأول مع الثاني لاختيار عنصر الارتكاز.',1:'نستخدم عنصر الارتكاز لتصفير العناصر الواقعة أسفله.',2:sheet_text(39)},
            focus={0:(1,0),1:(0,0),2:(1,1)})


    def application_question(self,title,paragraph,values,prefix):
        return self.reduction_application_question(title,sheet_text(paragraph),values,prefix)

    def application_one(self):
        keep=self.application_question('تطبيق 1',44,APPLICATION1,'APP01')
        self.reduction_run(APPLICATION1,APP1,'APP01',keep=keep,application=True,
                           groups=[3,2,1],focus={0:(0,0),3:(1,1),5:(2,2)},result_name=r'\operatorname{REF}(A)')

    def jordan_algorithm(self):
        self.page('حذف جاوس–جوردان')
        self.show(self.algorithm_intro(True));self.hold('JORDAN_definition_text')
        flow=self.reduction_flowchart(True);self.show(flow);self.hold('JORDAN_flowchart')
        m=matrix(sheet_matrix(63,1),size=39,h_buff=.50,v_buff=.39).move_to([-2.30,-1.00,0])
        self.set_diagram_entries(m,sheet_matrix(63,0),animate=False);self.show(m)
        self.flow_focus(flow,0);self.set_diagram_entries(m,sheet_matrix(63,1));self.hold('JORDAN_REF')
        self.flow_focus(flow,1);pivot=self.pivot_marker(m,2,3)
        self.play(Create(pivot),run_time=.35);self.hold('JORDAN_last_pivot')
        for n,(r,c) in enumerate([(2,3),(1,2),(0,0)],1):
            self.flow_focus(flow,2)
            above=None
            if r:
                above=SurroundingRectangle(VGroup(*[m.cell(i,c) for i in range(r)]),buff=.10,
                    color=ACCENT,stroke_width=1.7,fill_color=ACCENT,fill_opacity=.045)
                self.play(Create(above),run_time=.35)
                values=[row[:] for row in m.values]
                for i in range(r):values[i][c]='0'
                self.gauss_eliminate(m,values,f'JORDAN_clear_above_{n}')
            else:self.hold('JORDAN_no_entries_above')
            self.flow_focus(flow,3)
            values=[row[:] for row in m.values];values[r][c]='1'
            self.gauss_eliminate(m,values,f'JORDAN_pivot_one_{n}')
            if above is not None:self.play(FadeOut(above),run_time=.25)
            self.flow_focus(flow,4)
            if n<3:
                rr,cc=[(1,2),(0,0)][n-1]
                self.play(Transform(pivot,self.pivot_marker(m,rr,cc)),run_time=.55)
                self.hold(f'JORDAN_next_pivot_{n+1}');self.flow_repeat(flow)
            else:self.hold('JORDAN_all_pivots_complete')
        self.play(FadeOut(pivot),run_time=.25);self.flow_focus(flow,None)
        self.restore_matrix(m);self.verify_form(m,True,'JORDAN_check')
        label=math(r'\operatorname{RREF}(A)=A_R',31,ACCENT).next_to(m,DOWN,buff=.35)
        self.play(Create(self.result_box(m)),FadeIn(label),run_time=.4);self.hold('JORDAN_final')

    def example_two(self):
        self.page('مثال 2 — إيجاد الصورة الدرجية المختزلة',related=True)
        self.reduction_run(sheet_matrix(76),EXAMPLE2,'E02',initial_name=r'\operatorname{REF}(A)',result_name='A_R',groups=[2,1,2],
            explanations={0:sheet_text(77),2:'ننتقل إلى عنصر الارتكاز في الصف الأعلى.',3:sheet_text(79)},
            focus={0:(2,2),2:(1,1),3:(1,1),4:(2,2)})

    def application_two(self):
        keep=self.application_question('تطبيق 2',84,APPLICATION2,'APP02')
        self.reduction_run(APPLICATION2,APP2,'APP02',keep=keep,application=True,
            checkpoints={8:r'\operatorname{REF}(A)'},groups=[1,1,3,2,1,2,1,1],
            focus={1:(1,0),2:(0,0),5:(1,1),8:(2,4),10:(1,1)},result_name=r'\operatorname{RREF}(A)=A_R')

    def uniqueness(self):
        self.page('تفرد الصورة الدرجية المختزلة')
        text='قد تختلف الصورة الدرجية للمصفوفة باختلاف سلسلة عمليات الصف الأولية، بينما الصورة الدرجية المختزلة تكون فريدة دائمًا.'
        self.show(self.text(text,1.35,size=27));self.hold('UNIQUE_text')
        original=matrix(UNIQUE_A,size=29,h_buff=.30,v_buff=.25).move_to([0,-.45,0])
        tag=math('A',26,ACCENT).next_to(original,UP,buff=.20)
        self.show(original,tag);self.hold('UNIQUE_original')
        refs=[]
        for i,(operations,k,x) in enumerate([(UNIQUE1,3,-4.0),(UNIQUE2,4,4.0)],1):
            values=row_operation_states(UNIQUE_A,operations)[0][k]
            m=matrix(values,size=29,h_buff=.30,v_buff=.25).move_to([x,-.45,0])
            label=math(rf'\operatorname{{REF}}_{i}(A)',25,ACCENT).next_to(m,UP,buff=.20)
            if i==1:
                arrow=self.operation_arrow('R',m.get_right()[0]+.25,original.get_left()[0]-.25,-.45)
                arrow[0].rotate(PI)
            else:arrow=self.operation_arrow('R',original.get_right()[0]+.25,m.get_left()[0]-.25,-.45)
            arrow[1].become(ar('عمليات صف مختلفة' if i==2 else 'عمليات صف أولية',18,WHITE).next_to(arrow[0],UP,buff=.15))
            self.show(arrow)
            self.play(TransformFromCopy(original,m),FadeIn(label),run_time=.75);refs.append(m)
            self.hold(f'UNIQUE_REF_{i}')
        neq=math(r'\operatorname{REF}_1(A)\ne\operatorname{REF}_2(A)',27,WHITE).move_to([0,-1.55,0])
        self.show(neq);self.hold('UNIQUE_REF_different')
        same=row_operation_states(UNIQUE_A,UNIQUE1)[0][-1];rrefs=[]
        for i,x in enumerate([-4.0,4.0],1):
            m=matrix(same,size=29,h_buff=.30,v_buff=.25).move_to([x,-2.85,0])
            label=math(rf'\operatorname{{RREF}}_{i}(A)',25,ACCENT).next_to(m,UP,buff=.20)
            self.play(TransformFromCopy(refs[i-1],m),FadeIn(label),run_time=.75);rrefs.append(m)
        equal=math('=',37,ACCENT).move_to([0,-2.85,0])
        self.play(FadeIn(equal),Create(VGroup(*[self.result_box(m) for m in rrefs]),lag_ratio=0),run_time=.45)
        self.hold('UNIQUE_final')

    def exercise_header(self,number,paragraph):
        return self.manual_exercise_header(number,sheet_text(paragraph).split('∎')[-1].strip())

    def exercise_one(self):
        self.clean(keep=(self.header,))
        self.play(self.header.animate.shift(UP*.42).set_opacity(0),run_time=.35)
        intro=ar('تمارين متنوعة',46,WHITE,WEIGHT_BOLD).move_to([0,.2,0])
        self.show(intro);self.hold('EX_section')
        target=ar('تمارين متنوعة',32,ACCENT,WEIGHT_BOLD).to_edge(RIGHT,buff=.68).set_y(3.12)
        self.play(Transform(intro,target),run_time=.6);self.heading=intro;self.board_mode=True
        q=self.exercise_header(1,104)
        examples=VGroup()
        for i,p in enumerate(range(106,111)):
            m=matrix(sheet_matrix(p),size=27,h_buff=.25,v_buff=.25)
            label=math(chr(65+i)+'=',24).next_to(m,LEFT,buff=.12)
            examples.add(VGroup(label,m))
        examples.arrange(RIGHT,buff=.36);self.fit_width(examples,12.2)
        examples.next_to(q,DOWN,buff=.32).set_x(0)
        self.show(examples);self.hold('EX01_all_questions')

    def exercise_two(self):
        q=self.exercise_header(2,112);previous=None
        for i,p in enumerate([113,125,138,153,168]):
            m=matrix(sheet_matrix(p),size=30,h_buff=.32,v_buff=.24)
            if m.height>1.95:m.scale_to_fit_height(1.95)
            m.next_to(q,DOWN,buff=.30).to_edge(LEFT,buff=1.7)
            name='N' if p==168 else chr(65+i)
            label=math(name+'=',27).next_to(m,LEFT,buff=.22);group=VGroup(m,label)
            if previous is not None:self.play(FadeOut(previous),run_time=.3)
            self.show(group);self.hold(f'EX02_{name}_question');previous=group

    def homework(self):
        self.clean(keep=(self.header,))
        if getattr(self,'board_mode',False):self.play(self.header.animate.shift(DOWN*.42).set_opacity(1),run_time=.4)
        self.board_mode=False;self.page('الواجب المنزلي');self.hold('HW_section')
        self.page('واجب 1',related=True)
        q=self.question_under_heading(sheet_text(173).split('∎')[-1].strip());self.show(q)
        groups=VGroup()
        for i,p in enumerate([174,175,176,177]):
            m=matrix(sheet_matrix(p),size=30,h_buff=.32,v_buff=.26)
            m.move_to([-3.4 if i%2==0 else 3.4,.15 if i<2 else -2.20,0])
            label=math(chr(65+i)+'=',27).next_to(m,LEFT,buff=.22);groups.add(VGroup(m,label))
        self.show(groups);self.hold('HW_all_questions')
