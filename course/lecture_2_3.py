"""GS203 Lecture 2-3 — Rank of a Matrix / رتبة المصفوفة.
Word scientific source is preserved in source_sheets/Lecture_2_3.docx.
Approved correction: theory 3 dimensions 8x4 -> 8x5, user authorized 2026-10-20.
Render: manim -qh --fps 60 lecture_2_3.py MatrixRankLecture
Present: manim-slides present --full-screen MatrixRankLecture
"""
import json,os
from pathlib import Path
from manim import *
from lecture_framework import ar,en,math,matrix,ACCENT,MUTED,WARM,COEFFICIENT,WEIGHT_BOLD
from lecture_framework.visual_system import DELETE
from lecture_framework.reduction import ReductionLectureBase,row_operation_states,pivot_positions
from lecture_framework.theoretical_test import theory_question
from chapter_applications import word_theory_line

config.max_files_cached=20000
PAPER=json.loads((Path(__file__).parent/'source_sheets/Lecture_2_3_content.json').read_text())
def sm(p,i=0):return PAPER[str(p)]['matrices'][i]
def st(p):return PAPER[str(p)]['text'].strip()
def add(i,j,q):return ('add',i-1,j-1,str(q))
def swap(i,j):return ('swap',i-1,j-1,'1')
EXAMPLE=[add(2,1,-3),add(3,1,2),add(4,1,-2),add(3,2,-4),add(4,2,1),add(4,3,-2)]
APPLICATION=[add(2,1,2),add(3,1,3),add(4,1,5),add(3,2,-2),add(4,2,-2),swap(3,4)]

class MatrixRankLecture(ReductionLectureBase):
    CHAPTER_AR='الباب الثاني — العمليات الأولية والاختزال'
    LECTURE_AR='المحاضرة \u200e2-3\u200e'
    LECTURE_EN='Lecture 2-3'
    TITLE_AR='رتبة المصفوفة'
    TITLE_EN='Rank of a Matrix'
    HEADER_TITLE_SCALE=.40

    def construct(self):
        sections=[('Introduction','formal_intro'),('Rank definition','rank_definition'),
          ('Example 1','example_one'),('Application 1','application_one'),
          ('Rank bound','rank_bound'),('Full rank','full_rank'),('Equivalent matrices','equivalent_rank'),
          ('Transpose rank','transpose_rank'),('Zero rank','zero_rank'),('Exercise 1','exercise_one'),
          ('Exercise 2','exercise_two'),('Theoretical test','theoretical_test'),('Homework','homework')]
        selected=os.getenv('LECTURE_SECTION')
        if selected=='rank_gallery':selected='rank_definition'  # merged-page QA compatibility
        if selected and selected!='formal_intro':
            self.header=self.header_template();self.add(self.header)
        for name,method in sections:
            if selected and selected!=method:continue
            self.next_section(name);getattr(self,method)()

    def rank_formula(self,name='A',value=None,size=33):
        tex=rf'\operatorname{{rank}}({name})'
        if value is not None:tex+='='+str(value)
        return math(tex,size)

    def count_rank(self,m,name,prefix,center=(0,-3.55,0),size=33):
        """Fast row tally, fast pivot tally, then the boxed rank; keep REF in place."""
        nonzero=[r for r,row in enumerate(m.values) if any(str(v)!='0' for v in row)]
        label=math(r'\#\,\text{nonzero rows}=0',30).move_to(center);self.show(label,time=.25)
        rowbox=None
        for count,r in enumerate(nonzero,1):
            target=self.operation_box(m,r,ACCENT)
            if rowbox is None:rowbox=target;self.play(Create(rowbox),run_time=.20)
            else:self.play(Transform(rowbox,target),run_time=.22)
            new=math(r'\#\,\text{nonzero rows}='+str(count),30).move_to(label)
            self.play(Transform(label,new),run_time=.22)
        self.hold(prefix+'_rows_total')
        if rowbox is not None:self.play(FadeOut(rowbox),run_time=.20)
        new=math(r'\#\,\text{pivots}=0',30).move_to(label)
        self.play(Transform(label,new),run_time=.35)
        markers=VGroup()
        for count,(r,c) in enumerate(pivot_positions(m.values),1):
            marker=self.pivot_marker(m,r,c);markers.add(marker)
            new=math(r'\#\,\text{pivots}='+str(count),30).move_to(label)
            self.play(Create(marker),Transform(label,new),run_time=.30)
        self.hold(prefix+'_pivots_total')
        if len(markers):self.play(FadeOut(markers),run_time=.20)
        final=self.rank_formula(name,len(nonzero),size).move_to(label)
        self.play(Transform(label,final),run_time=.5)
        self.play(Create(self.result_box(label)),run_time=.4);self.hold(prefix+'_rank')
        return label

    def rank_definition(self):
        self.page('رتبة المصفوفة')
        lines=[
          [('a','هي عدد الصفوف الغير صفرية للصورة المدرجة أو الصورة المختزلة للمصفوفة.')],
          [('a','ويمكن أيضًا تعريف رتبة المصفوفة على أنها عدد عناصر الارتكاز في الصورة الدرجية للمصفوفة.')]]
        text=VGroup(*[word_theory_line(self,line,1.65-i*.58) for i,line in enumerate(lines)])
        for line in text:line.to_edge(RIGHT,buff=.68)
        self.show(text);self.hold('RANK_definition_text')
        f=self.formula(r'\operatorname{rank}(A)=\#\,\text{nonzero rows}=\#\,\text{pivots}',.08,34)
        self.show(f,self.calculation_panel(f,min_width=9,color=WHITE));self.hold('RANK_definition_formula')
        self.rank_gallery()

    def rank_gallery(self):
        # The definition, formula panel and all four matrices share one page.
        mats=VGroup(*[matrix(sm(5,i),size=34,h_buff=.37,v_buff=.28) for i in range(4)])
        mats.arrange(RIGHT,buff=.65,aligned_edge=UP).set_x(0)
        mats.shift(DOWN*(mats.get_top()[1]+1.35))
        for i,(name,m) in enumerate(zip('ABCD',mats)):
            self.show(m);self.hold(f'RG_{name}_matrix')
            guides=self.pivot_markers(m) if i<3 else VGroup(*[self.operation_box(m,r,ACCENT) for r in range(m.nrows)])
            self.play(Create(guides,lag_ratio=0),run_time=.4)
            f=self.rank_formula(name,[3,2,1,0][i],34).set_color(COEFFICIENT).next_to(m,UP,buff=.27)
            self.show(f);self.hold(f'RG_{name}_rank')
            self.play(FadeOut(guides),run_time=.25)
        self.hold('RG_all')

    def rank_solution(self,values,specs,prefix,name,groups,keep=(),application=False):
        result,_,_=self.reduction_run(values,specs,prefix,keep=keep,application=application,
            groups=groups,result_name=rf'\operatorname{{REF}}({name})',initial_name=name)
        # Preserve every matrix, arrow, reference and the boxed REF checkpoint.
        self.count_rank(result,name,prefix+'_count')

    def example_one(self):
        self.page('مثال 1 — رتبة المصفوفة')
        self.rank_solution(sm(7),EXAMPLE,'E01','A',[3,2,1])

    def application_one(self):
        m,label,solution=self.reduction_application_question('تطبيق 1','حدد رتبة المصفوفة B :',sm(15),'APP01',matrix_name='B')
        self.rank_solution(sm(15),APPLICATION,'APP01','B',[3,2,1],keep=(m,label,solution),application=True)

    def property_page(self,caption,tex,prefix):
        self.page('خصائص مهمة في رتبة المصفوفة',related=True)
        text=self.text(caption,1.60,size=28);self.show(text);self.hold(prefix+'_text')
        f=self.formula(tex,.7,35);self.show(f,self.calculation_panel(f,min_width=6,color=WHITE));self.hold(prefix+'_formula')
        return text,f

    def rank_bound(self):
        self.property_page(st(27),r'0\le\operatorname{rank}(A)\le\min(m,n)','P01')
        for i,(p,dim) in enumerate([(25,(3,5)),(26,(5,3))]):
            m=matrix(sm(p),size=31,h_buff=.34,v_buff=.26).move_to([-3.5 if i==0 else 3.5,-1.75,0])
            self.show(m);self.hold(f'P01_shape_{i+1}')
            guides=self.pivot_markers(m);self.play(Create(guides,lag_ratio=0),run_time=.4)
            f=self.rank_formula('A',None,27)
            f=math(rf'\operatorname{{rank}}(A)\le\min({dim[0]},{dim[1]})=3',27).next_to(m,DOWN,buff=.25)
            self.show(f);self.play(FadeOut(guides),Create(self.result_box(f)),run_time=.35);self.hold(f'P01_bound_{i+1}')

    def full_rank(self):
        self.property_page('المصفوفة كاملة الرتبة',r'\operatorname{rank}(A)=\min(m,n)\ \Longrightarrow\ A\text{ is Full Rank}','P02')
        for i,p in enumerate([29,30]):
            m=matrix(sm(p),size=32,h_buff=.37,v_buff=.28).move_to([-3.45 if i==0 else 3.45,-1.25,0])
            self.show(m);self.hold(f'P02_matrix_{i+1}')
            marks=self.pivot_markers(m);self.play(Create(marks,lag_ratio=0),run_time=.35)
            f=math(r'\operatorname{rank}(A)='+('3=\\min(3,5)' if i==0 else '2<\\min(3,5)'),27).next_to(m,DOWN,buff=.30)
            caption=en('Full Rank' if i==0 else 'NOT Full Rank',25,ACCENT if i==0 else DELETE).next_to(f,DOWN,buff=.28)
            self.show(f,caption);self.play(FadeOut(marks),Create(self.result_box(f)),run_time=.35);self.hold(f'P02_conclusion_{i+1}')

    def equivalent_rank(self):
        self.property_page(st(35),r'A\sim B\ \Longrightarrow\ \operatorname{rank}(A)=\operatorname{rank}(B)','P03')
        positions=[-4.7,0,4.7];mats=[]
        for i,(x,title) in enumerate(zip(positions,['A',r'\operatorname{REF}(A)',r'\operatorname{RREF}(A)'])):
            m=matrix(sm(33,i),size=30,h_buff=.31,v_buff=.27).move_to([x,-1.45,0]);mats.append(m)
            label=math(title,26,ACCENT).next_to(m,UP,buff=.20)
            if i==0:self.show(m,label)
            else:
                arrow=self.operation_arrow('R',mats[i-1].get_right()[0]+.25,m.get_left()[0]-.25,-1.45)
                self.show(arrow);self.play(TransformFromCopy(mats[i-1],m),FadeIn(label),run_time=.8)
            self.hold(f'P03_form_{i}')
        guides=VGroup(self.pivot_markers(mats[1]),self.pivot_markers(mats[2]))
        self.play(Create(guides,lag_ratio=0),run_time=.4)
        result=self.formula(r'\operatorname{rank}(A)=\operatorname{rank}(\operatorname{REF}(A))=\operatorname{rank}(\operatorname{RREF}(A))=3',-3.15,28)
        self.show(result);self.play(FadeOut(guides),Create(self.result_box(result)),run_time=.35);self.hold('P03_equal_ranks')

    def transpose_rank(self):
        self.property_page('رتبة المصفوفة تساوي رتبة محورتها',r'\operatorname{rank}(A)=\operatorname{rank}(A^T)','P04')
        a=matrix(sm(37),size=33,h_buff=.34,v_buff=.28).move_to([-4.8,-.85,0])
        at=matrix(sm(38),size=33,h_buff=.34,v_buff=.28).move_to([-4.8,-2.85,0])
        la=math('A=',27).next_to(a,LEFT,buff=.20);lt=math('A^T=',27).next_to(at,LEFT,buff=.20)
        self.show(a,la);self.hold('P04_A')
        # The established transpose effect: a copied matrix rotates before its
        # entries settle into the transposed arrangement. No replacement arrows.
        ghost=a.copy().move_to(at)
        self.play(TransformFromCopy(a,ghost),run_time=.55)
        self.play(Rotate(ghost,angle=PI,axis=np.array([1.0,-1.0,0.0]),about_point=ghost.get_center()),run_time=.85)
        self.play(ReplacementTransform(ghost,at),run_time=.35)
        self.show(lt,time=.25);self.hold('P04_transpose_rotation')
        refs=[];rank_results=[]
        for i,(source,p,y,name) in enumerate([(a,37,-.85,'A'),(at,38,-2.85,'A^T')]):
            ref=matrix(sm(p,1),size=33,h_buff=.34,v_buff=.28).move_to([.1,y,0]);refs.append(ref)
            arrow=self.operation_arrow('R',source.get_right()[0]+.25,ref.get_left()[0]-.25,y)
            self.show(arrow);self.play(TransformFromCopy(source,ref),run_time=.7)
            guides=self.pivot_markers(ref);self.play(Create(guides,lag_ratio=0),run_time=.3)
            f=self.rank_formula(name,3,29).move_to([4.25,y,0]);self.show(f);rank_results.append(f)
            self.hold(f'P04_rank_{i+1}');self.play(FadeOut(guides),run_time=.25)
        self.play(Create(VGroup(*[self.result_box(f) for f in rank_results]),lag_ratio=0),run_time=.4)
        self.hold('P04_equal')

    def zero_rank(self):
        self.property_page('رتبة المصفوفة الصفرية',r'\operatorname{rank}(A)=0\ \Longleftrightarrow\ A=O','P05')
        m=matrix(sm(5,3),size=44,h_buff=.55,v_buff=.45).move_to([-2,-1.35,0])
        self.show(m);self.hold('P05_zero_matrix')
        rows=VGroup(*[self.operation_box(m,r,ACCENT) for r in range(m.nrows)])
        self.play(Create(rows,lag_ratio=0),run_time=.4)
        f=self.rank_formula('O',0,38).move_to([2.5,-1.35,0]);self.show(f);self.hold('P05_no_pivots')
        self.play(FadeOut(rows),Create(self.result_box(f)),run_time=.4);self.hold('P05_result')

    def exercise_one(self):
        self.clean(keep=(self.header,));self.play(self.header.animate.shift(UP*.42).set_opacity(0),run_time=.35)
        intro=ar('تمارين متنوعة',46,WHITE,WEIGHT_BOLD).move_to([0,.2,0]);self.show(intro);self.hold('EX_section')
        target=ar('تمارين متنوعة',32,ACCENT,WEIGHT_BOLD).to_edge(RIGHT,buff=.68).set_y(3.12)
        self.play(Transform(intro,target),run_time=.6);self.heading=intro;self.board_mode=True
        q=self.manual_exercise_header(1,'حدد رتبة المصفوفات الآتية :');previous=None
        for name,p in zip('ABCDE',[43,46,50,53,55]):
            m=matrix(sm(p),size=27,h_buff=.30,v_buff=.22)
            if m.height>1.75:m.scale_to_fit_height(1.75)
            m.next_to(q,DOWN,buff=.22).to_edge(LEFT,buff=1.6)
            label=math(name+'=',27).next_to(m,LEFT,buff=.2);group=VGroup(m,label)
            if previous is not None:self.play(FadeOut(previous),run_time=.3)
            self.show(group);self.hold(f'EX01_{name}_question');previous=group

    def exercise_two(self):
        if not getattr(self,'board_mode',False):
            self.header.set_opacity(0);self.board_mode=True
        q=self.manual_exercise_header(2,'أوجد قيمة m التي تجعل رتبة المصفوفة A تساوي 2 :')
        m=matrix(sm(60),size=27,h_buff=.30,v_buff=.23).next_to(q,DOWN,buff=.22).to_edge(LEFT,buff=1.6)
        self.show(m,math('A=',27).next_to(m,LEFT,buff=.2));self.hold('EX02_question')

    def theoretical_test(self):
        self.clean(keep=(self.header,))
        if getattr(self,'board_mode',False):self.play(self.header.animate.shift(DOWN*.42).set_opacity(1),run_time=.4)
        self.board_mode=False;self.page('اختبار نظري');self.hold('THEORY_section')
        questions=[
          ([[('a','اذا كانت'),('m',r'A_{4\times6}'),('a','مصفوفة وكان'),('m',r'\operatorname{rank}(A)=4')],
             [('a','فإن المصفوفة'),('m','A'),('a','كاملة الرتبة.')]],True),
          ([[('a','اذا كانت'),('m',r'A_{5\times3}'),('a','مصفوفة ووجد في صورتها المختزلة صفين صفريين')],
             [('a','فإن'),('m',r'\operatorname{rank}(A)=2'),('a','.')]],False),
          ([[('a','اذا كانت'),('m',r'A_{8\times5}'),('a','مصفوفة ووجد في صورتها الدرجية ثلاثة صفوف صفرية')],
             [('a','فإن'),('m',r'\operatorname{rank}(A)=5'),('a','.')]],True)]
        for i,(lines,truth) in enumerate(questions,1):theory_question(self,lines,truth,f'T{i:02d}')

    def homework(self):
        self.clean(keep=(self.header,));self.board_mode=False
        self.page('الواجب المنزلي');self.hold('HW_section')
        self.page('واجب 1',related=True)
        q=self.question_under_heading('حدد رتبة المصفوفات الآتية :');self.show(q)
        for name,p,x,y in [('L',71,-3.5,.1),('M',72,3.5,.1),('N',73,-2,-2.45)]:
            m=matrix(sm(p),size=29,h_buff=.33,v_buff=.25).move_to([x,y,0])
            self.show(m,math(name+'=',26).next_to(m,LEFT,buff=.20))
        cond=math(r'a\ne b,\quad c\ne d',29,WHITE).next_to(m,RIGHT,buff=.40);self.show(cond);self.hold('HW01_questions')
        self.page('واجب 2',related=True)
        q=self.question_under_heading('أوجد قيم a,b التي تجعل رتبة المصفوفة A تساوي 3 :');self.show(q)
        m=matrix(sm(77),size=35,h_buff=.4,v_buff=.33).move_to([0,-.8,0])
        self.show(m,math('A=',30).next_to(m,LEFT,buff=.25));self.hold('HW02_question')
        self.page('واجب 3',related=True)
        q=self.question_under_heading('أوجد قيم r,s التي تجعل رتبة المصفوفة تساوي 1 أو 2، إن وجدت.');self.show(q)
        m=matrix(sm(79),size=35,h_buff=.5,v_buff=.35).move_to([0,-.8,0])
        self.show(m,math('A=',30).next_to(m,LEFT,buff=.25));self.hold('HW03_question')
