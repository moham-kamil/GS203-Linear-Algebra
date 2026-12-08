"""Reusable GS203 reduction tools; the Word sheet still owns the scientific data.

Keep each complete copied-matrix operation self-contained and replayable. Long
reductions reuse two generously spaced stations instead of shrinking a chain.
"""
from fractions import Fraction
from manim import *
from .elementary_operations import ElementaryOperationsLectureBase, numeric_fraction
from .matrix_components import matrix
from .visual_system import math, ar, ACCENT, COEFFICIENT, MUTED, WEIGHT_BOLD


def fraction_tex(value):
    q=Fraction(value)
    if q.denominator==1:return str(q.numerator)
    sign='-' if q<0 else ''
    return sign+rf'\frac{{{abs(q.numerator)}}}{{{q.denominator}}}'


def row_operation_states(values,specs):
    """Evaluate sequential row operations exactly, with no floating-point data."""
    current=[[numeric_fraction(v) for v in row] for row in values]
    states=[[[fraction_tex(v) for v in row] for row in current]];operations=[]
    for kind,i,j,factor in specs:
        q=Fraction(factor)
        if kind=='swap':
            current[i],current[j]=current[j],current[i]
            tex=rf'R_{{{i+1}}}\leftrightarrow R_{{{j+1}}}'
        elif kind=='scale':
            assert q!=0,'A row scaling factor must be nonzero.'
            current[i]=[q*v for v in current[i]]
            coeff='-' if q==-1 else fraction_tex(q)
            tex=rf'R_{{{i+1}}}\to '+coeff+rf'R_{{{i+1}}}'
        elif kind=='add':
            assert i!=j,'The donor and target must be distinct rows.'
            current[i]=[a+q*b for a,b in zip(current[i],current[j])]
            coeff='' if abs(q)==1 else fraction_tex(abs(q))
            tex=rf'R_{{{i+1}}}\to R_{{{i+1}}}'+('+' if q>0 else '-')+coeff+rf'R_{{{j+1}}}'
        else:raise ValueError(kind)
        new=[[fraction_tex(v) for v in row] for row in current]
        states.append(new);operations.append((tex,kind,i,j,new))
    return states,operations


def pivot_positions(values):
    positions=[]
    for i,row in enumerate(values):
        for j,v in enumerate(row):
            if str(v) not in ('0','0.0'):
                positions.append((i,j));break
    return positions


class ReductionLectureBase(ElementaryOperationsLectureBase):
    def teaching_pause(self,stage,purpose='explanation'):
        from .operation_slide_policy import compact_reduction_hold
        if not compact_reduction_hold(stage):
            return
        # stop() has just captured this exact stable state. Reuse that PNG
        # instead of rendering the same camera image twice for QA.
        import json,shutil
        from pathlib import Path
        qa=self.qa_dir
        previous=self.stops[-1] if self.stops else {}
        if not qa or previous.get('stage')!=stage or not previous.get('image'):
            return super().teaching_pause(stage,purpose)
        count=len(self.teaching_holds)
        self.qa_dir=None
        try:super().teaching_pause(stage,purpose)
        finally:self.qa_dir=qa
        if len(self.teaching_holds)>count:
            name=f'hold_{len(self.teaching_holds):03d}_{stage}.png'
            shutil.copyfile(Path(qa)/previous['image'],Path(qa)/name)
            self.teaching_holds[-1]['image']=name
            (Path(qa)/'teaching_holds.json').write_text(json.dumps(self.teaching_holds,ensure_ascii=False,indent=2))

    def pivot_marker(self,m,r,c,color=COEFFICIENT):
        return SurroundingRectangle(m.cell(r,c),buff=.08,color=color,stroke_width=1.7,
                                    fill_color=color,fill_opacity=.055)

    def pivot_markers(self,m,color=COEFFICIENT):
        return VGroup(*[self.pivot_marker(m,r,c,color) for r,c in pivot_positions(m.values)])

    def remaining_region(self,m,r,c):
        cells=VGroup(*[m.cell(i,j) for i in range(r,m.nrows) for j in range(c,m.ncols)])
        return SurroundingRectangle(cells,buff=.16,color=ACCENT,stroke_width=1.5,
                                    fill_color=ACCENT,fill_opacity=.035)

    # Larger, identical operation typography in this reduction lecture only.
    OPERATION_LABEL_FONT_SIZE = 22

    def condition_guides(self,m,kind):
        pivots=pivot_positions(m.values)
        if kind=='zero_rows':
            rows=[r for r,row in enumerate(m.values) if all(str(v)=='0' for v in row)]
            return VGroup(*[self.operation_box(m,r,ACCENT) for r in rows])
        if kind=='pivots':return self.pivot_markers(m)
        guides=self.pivot_markers(m)
        for r,c in pivots:
            segments=[range(r+1,m.nrows)] if kind=='below' else [range(0,r),range(r+1,m.nrows)]
            for segment in segments:
                cells=VGroup(*[m.cell(rr,c) for rr in segment if m.values[rr][c]=='0'])
                if len(cells):guides.add(SurroundingRectangle(cells,buff=.08,color=ACCENT,stroke_width=1.7,
                                                            fill_color=ACCENT,fill_opacity=.045))
        return guides

    def verify_form(self,m,reduced,prefix):
        for kind in ['zero_rows','pivots','below']+(['column'] if reduced else []):
            guides=self.condition_guides(m,kind)
            if len(guides):self.play(Create(guides,lag_ratio=0),run_time=.4)
            else:self.play(Indicate(m,color=ACCENT,scale_factor=1.015),run_time=.45)
            self.hold(prefix+'_'+kind)
            if len(guides):self.play(FadeOut(guides),run_time=.25)

    def exclude_region(self,m,r,c,animate=True):
        """Mute completed rows/columns, retaining the full matrix geometry."""
        anim=[]
        for i in range(m.nrows):
            for j in range(m.ncols):
                color=MUTED if i<r or j<c else WHITE
                opacity=.42 if i<r or j<c else 1
                if animate:anim.append(m.cell(i,j).animate.set_color(color).set_opacity(opacity))
                else:m.cell(i,j).set_color(color).set_opacity(opacity)
        if animate:self.play(*anim,run_time=.45)

    def restore_matrix(self,m):
        self.play(*[cell.animate.set_color(WHITE).set_opacity(1) for row in m.cells for cell in row],run_time=.45)

    def active_column_box(self,m,start,column):
        cells=VGroup(*[m.cell(r,column) for r in range(start,m.nrows)])
        return SurroundingRectangle(cells,buff=.11,color=ACCENT,stroke_width=1.7,
                                    fill_color=ACCENT,fill_opacity=.045)

    def set_diagram_entries(self,m,values,excluded=None,animate=True):
        """Update only changed symbols, retaining the starred diagram's anchors."""
        changes=[]
        for r in range(m.nrows):
            for c in range(m.ncols):
                value=str(values[r][c])
                if m.values[r][c]==value:continue
                target=math(value,39,WHITE).move_to(m.cell(r,c))
                if excluded and (r<excluded[0] or c<excluded[1]):
                    target.set_color(MUTED).set_opacity(.42)
                if animate:changes.append(Transform(m.cell(r,c),target))
                else:m.cell(r,c).become(target)
        if changes:self.play(*changes,run_time=.7)
        m.values=[[str(v) for v in row] for row in values]

    def gauss_eliminate(self,m,values,stage,excluded=None):
        arrow=self.operation_arrow('R',m.get_left()[0]-1.15,m.get_left()[0]-.25,m.get_y())
        self.show(arrow,time=.3);self.begin_operation(arrow);self.hold(stage+'_before')
        self.set_diagram_entries(m,values,excluded=excluded)
        self.end_operation(arrow);self.hold(stage);self.play(FadeOut(arrow),run_time=.25)

    def gaussian_flowchart(self):
        texts=['حدد أول عمود غير صفري','اختر عنصر الارتكاز',
               'صفّر أسفل عنصر الارتكاز','استبعد صف وعمود الارتكاز']
        nodes=VGroup();links=VGroup()
        for i,text in enumerate(texts):
            box=RoundedRectangle(width=3.65,height=.64,corner_radius=.09,
                stroke_color=MUTED,stroke_width=1.3,fill_color=ACCENT,fill_opacity=.025)
            node=VGroup(box,ar(text,23,WHITE)).move_to([2.65,.50-i*1.00,0]);nodes.add(node)
            if i:links.add(Arrow(nodes[i-1][0].get_bottom(),box.get_top(),buff=.055,
                color=WHITE,stroke_width=1.2,max_tip_length_to_length_ratio=.25))
        a=nodes[-1][0].get_right();b=nodes[0][0].get_right();outer=5.05
        path=VMobject(color=MUTED,stroke_width=1.4).set_points_as_corners(
            [a,[outer,a[1],0],[outer,b[1],0],[b[0]+.13,b[1],0]])
        tip=Arrow([outer,b[1],0],b,buff=.025,color=MUTED,stroke_width=1.4,
                  max_tip_length_to_length_ratio=.18)
        label=VGroup(*[ar(t,19,WHITE) for t in ['انتقل إلى','الجزء المتبقي','من المصفوفة']]).arrange(DOWN,buff=.12)
        label.next_to(path,RIGHT,buff=.18).set_y(-1.0)
        result=VGroup(links,path,tip,label,nodes);result.nodes=nodes
        result.return_path=VGroup(path,tip)
        return result

    def flow_repeat(self,flow):
        self.play(Indicate(flow.return_path,color=ACCENT,scale_factor=1),run_time=.65)

    def jordan_flowchart(self):
        texts=['جهّز الصورة الدرجية','اختر عنصر الارتكاز من الأسفل',
               'صفّر أعلى عنصر الارتكاز','اجعل عنصر الارتكاز واحدًا',
               'انتقل لعنصر الارتكاز التالي']
        nodes=VGroup();links=VGroup()
        for i,text in enumerate(texts):
            box=RoundedRectangle(width=3.85,height=.61,corner_radius=.09,
                stroke_color=MUTED,stroke_width=1.3,fill_color=ACCENT,fill_opacity=.025)
            node=VGroup(box,ar(text,22,WHITE)).move_to([2.65,.65-i*.96,0]);nodes.add(node)
            if i:links.add(Arrow(nodes[i-1][0].get_bottom(),box.get_top(),buff=.035,
                color=WHITE,stroke_width=1.4,max_tip_length_to_length_ratio=.28))
        a=nodes[-1][0].get_right();b=nodes[2][0].get_right();outer=5.05
        path=VMobject(color=MUTED,stroke_width=1.4).set_points_as_corners(
            [a,[outer,a[1],0],[outer,b[1],0],[b[0]+.13,b[1],0]])
        tip=Arrow([outer,b[1],0],b,buff=.025,color=MUTED,stroke_width=1.4,max_tip_length_to_length_ratio=.18)
        label=VGroup(*[ar(t,19,WHITE) for t in ['كرّر مع','عنصر الارتكاز','التالي']]).arrange(DOWN,buff=.12)
        label.next_to(path,RIGHT,buff=.18).set_y(-2.23)
        result=VGroup(links,path,tip,label,nodes);result.nodes=nodes;result.return_path=VGroup(path,tip)
        return result

    def reduction_flowchart(self,reduced):
        return self.jordan_flowchart() if reduced else self.gaussian_flowchart()

    def flow_focus(self,flow,index):
        self.play(*[node[0].animate.set_stroke(ACCENT if n==index else MUTED,width=1.7 if n==index else 1.3)
                    .set_fill(ACCENT,opacity=.12 if n==index else .025) for n,node in enumerate(flow.nodes)],run_time=.35)

    def algorithm_matrix_step(self,old,values,prefix,pivot=None,excluded=None):
        """A native LaTeX arrow announces each conceptual row-operation stage."""
        arrow=self.operation_arrow('R',old.get_left()[0]-1.1,old.get_left()[0]-.25,old.get_y())
        self.show(arrow,time=.25);self.begin_operation(arrow)
        marker=self.pivot_marker(old,*pivot) if pivot else None
        if marker:
            self.play(Create(marker),run_time=.3)
            marker.add_updater(lambda guide:guide.become(self.pivot_marker(old,*pivot)))
        self.hold(prefix+'_before')
        new=self.replace_matrix(old,values,excluded=excluded)
        if marker:
            marker.clear_updaters();self.remove(marker)
            marker=self.pivot_marker(new,*pivot);self.add(marker)
        self.end_operation(arrow);self.hold(prefix)
        self.play(FadeOut(arrow),*([FadeOut(marker)] if marker else []),run_time=.25)
        return new

    def reduction_application_question(self,title,question,values,prefix,*,matrix_name="A"):
        """Approved 3-second timer, compact reference and larger work area."""
        self.page(title,related=True)
        q=self.text(question,1.63,size=30);self.show(q)
        m=matrix(values,size=36,h_buff=.40,v_buff=.30).move_to([0,-.15,0])
        label=math(matrix_name+'=',30).next_to(m,LEFT,buff=.28)
        self.show(m,label);self.hold(prefix+'_question')
        self.countdown(center=(0,m.get_bottom()[1]-.87,0))
        compact=m.copy().scale(.68).move_to([0,1.28,0])
        compact_label=math(matrix_name+'=',27).next_to(compact,LEFT,buff=.22)
        self.play(FadeOut(q),Transform(m,compact),Transform(label,compact_label),run_time=.7)
        return m,label,self.solution_heading(.15)

    def manual_exercise_header(self,number,question):
        """A fixed board heading/question; change only matrices between parts."""
        self.clean(keep=(self.header,self.heading))
        target=ar(f'تمرين {number}',28,ACCENT,WEIGHT_BOLD).to_edge(RIGHT,buff=.68).set_y(3.12)
        if self.heading is not None:self.play(ReplacementTransform(self.heading,target),run_time=.3)
        else:self.show(target)
        self.heading=target
        q=self.definition_paragraph(question,max_width=12.1,max_height=1.0,font_size=25,min_font_size=24)
        q.next_to(self.heading,DOWN,buff=.22).align_to(self.heading,RIGHT)
        self.show(q);return q

    def question_under_heading(self,question,size=27,buff=.26):
        q=self.text(question,0,size=size)
        return q.next_to(self.heading,DOWN,buff=buff).align_to(self.heading,RIGHT)

    def reduction_run(self,values,specs,prefix,*,keep=(),application=False,
                      checkpoints=None,explanations=None,focus=None,result_name=None,initial_name="A",groups=None,prepared_matrix=None):
        states,ops=row_operation_states(values,specs)
        groups=groups or [1]*len(ops)
        assert sum(groups)==len(ops) and all(k>0 for k in groups)
        ends=[];cursor=0
        for count in groups:cursor+=count;ends.append(cursor)
        checkpoints=checkpoints or {};explanations=explanations or {};focus=focus or {}
        assert set(checkpoints)<=set(ends),'A source checkpoint must end a grouped operation.'
        y=(-.8 if getattr(self,'inverse_application_no_notes',False) else -1.55) if application else -1.05
        height=2.70 if application else 2.85
        make_matrix=getattr(self,'reduction_matrix',matrix)
        raw=[make_matrix(v,size=37,h_buff=.38,v_buff=.31) for v in states]
        # Keep the approved physical font scale for ordinary entries. Compact
        # fractions create breathing room, rather than enlarging the matrix.
        reference=[make_matrix(v,size=37,h_buff=.38,v_buff=.31,compact_fractions=False)
                   if any('\\frac' in cell or '\\dfrac' in cell for row in v for cell in row) else raw[k]
                   for k,v in enumerate(states)]
        gutter=max(.98 if op[1]=='scale' else .68 for op in ops)
        gap=.28+gutter+max(max(.9,math(op[0],self.OPERATION_LABEL_FONT_SIZE,
                    compact_fractions=False).width*1.05+.10) for op in ops)
        station=max(m.width for m in reference)
        factor=min(1,height/max(m.height for m in reference),(12.0-.72-gap)/(2*station))
        self.working_matrix_font_scale=factor
        for m in raw:m.scale(factor)
        station*=factor;total=.72+2*station+gap
        left=-total/2+.72+station/2;right=left+station+gap
        current=raw[0].move_to([left,y,0]);indices=self.operation_indices(current,size=21)
        caption=getattr(self,'matrix_caption',None)
        initial_label=(caption(current,initial_name,size=27) if caption else math(initial_name,27,ACCENT).next_to(current,UP,buff=.25)) if initial_name else None
        if prepared_matrix is not None:
            self.play(Transform(prepared_matrix,current),run_time=.7)
            self.remove(*prepared_matrix.get_family());self.add(current)
            self.show(indices,*([initial_label] if initial_label else []),time=.25)
        elif application and keep:
            self.play(TransformFromCopy(keep[0],current),FadeIn(indices),
                      *([FadeIn(initial_label)] if initial_label else []),run_time=.75)
        else:self.show(current,indices,*([initial_label] if initial_label else []))
        self.hold(prefix+'_start')
        if initial_label:self.play(FadeOut(initial_label),run_time=.25)
        note=None;excluded=(0,0);start=0
        for group_no,count in enumerate(groups,1):
            original=current;original_indices=indices
            # One shared matrix copy per Word transition. All operation arrows
            # are visible together, while each formula is emphasized in turn.
            arrow_left=original.brackets.get_right()[0]+.28
            arrow_right=right-station/2-gutter
            arrows=VGroup(*[self.operation_arrow(ops[n][0],arrow_left,arrow_right,
                y+(count-1)/2*.72-(n-start)*.72) for n in range(start,start+count)])
            self.show(arrows,time=.35);self.hold(prefix+f'_group_{group_no}_operations')
            work=current;work_indices=None
            for n in range(start,start+count):
                op=ops[n];tex,kind,i,j,_=op
                if not application or getattr(self,'explain_application_operations',False):
                    generic=('نبدل الصفين لاختيار عنصر الارتكاز.' if kind=='swap' else
                             'نقسم صف الارتكاز على قيمته ليصبح الارتكاز واحدًا.' if kind=='scale' else
                             'نستخدم عنصر الارتكاز لتصفير ما تحته.' if i>j else
                             'نستخدم عنصر الارتكاز لتصفير ما فوقه.')
                    target=self.text(explanations.get(n,generic),.88 if application else 1.34,size=26)
                    if note is None:note=target;self.show(note)
                    else:self.play(Transform(note,target),run_time=.45)
                    self.hold(prefix+f'_explanation_{n+1}')
                pivot=None
                if kind=='add':
                    col=next((c for c,v in enumerate(states[n][j]) if v!='0'),0);pivot=(j,col)
                    if i>j and (j,col)>excluded:
                        excluded=(j,col);self.exclude_region(work,*excluded)
                    elif i<j and excluded!=(0,0):self.restore_matrix(work);excluded=(0,0)
                elif kind=='scale':pivot=(i,next((c for c,v in enumerate(states[n][i]) if v!='0'),0))
                elif n in focus:pivot=focus[n]
                marker=None
                if pivot:
                    rr,cc=pivot
                    region=self.remaining_region(work,rr,cc) if kind=='add' and i>j else self.operation_box(work,rr,ACCENT)
                    marker=self.pivot_marker(work,rr,cc)
                    self.play(Create(region),Create(marker),run_time=.4);self.hold(prefix+f'_pivot_{n+1}')
                    self.play(FadeOut(region),run_time=.25)
                final=raw[n+1].move_to([right,y,0])
                if excluded!=(0,0):self.exclude_region(final,*excluded,animate=False)
                result,guides=self.copy_and_operate(work,final,op,prefix+f'_step_{n+1}',
                    ghost_y=-3.48,pivot=pivot,show_arrow=False,active_arrow=arrows[n-start],
                    copy_source=n==start,work_indices=work_indices)
                self.play(FadeOut(guides),*([FadeOut(marker)] if marker else []),run_time=.25)
                work=result;work_indices=self.latest_result_indices
                if n+1 in checkpoints or n==len(ops)-1:
                    self.restore_matrix(result)
                    name=checkpoints.get(n+1,result_name if n==len(ops)-1 else None)
                    reduced='RREF' in (name or '') or name=='A_R'
                    self.verify_form(result,reduced,prefix+f'_verify_{n+1}')
                    label=(caption(result,name,size=26,direction=UP) if caption else math(name,26,ACCENT).next_to(result,DOWN if application else UP,buff=.26)) if name else None
                    if label:self.show(label,time=.25)
                    final_box=self.result_box(result)
                    self.latest_form_box=final_box;self.latest_form_caption=label
                    if final_box not in self.mobjects:self.play(Create(final_box),run_time=.35)
                    self.hold(prefix+f'_checkpoint_{n+1}')
                    if n<len(ops)-1:
                        self.play(FadeOut(final_box),*([FadeOut(label)] if label else []),run_time=.25);excluded=(0,0)
                else:self.hold(prefix+f'_result_{n+1}')
            start+=count
            if start<len(ops):
                self.play(FadeOut(original),FadeOut(original_indices),FadeOut(arrows),run_time=.35)
                target=work.copy().move_to([left,y,0]);target_indices=self.operation_indices(target,size=21)
                self.play(work.animate.move_to(target),Transform(work_indices,target_indices),run_time=.65)
                current=work;indices=work_indices
        return result,states,ops
