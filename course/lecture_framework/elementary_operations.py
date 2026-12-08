"""Course row/column operations: copy a full matrix, operate on the copy.
Original matrices are never altered; arithmetic happens in the affected entries.
"""
import re
import os
from fractions import Fraction
from manim import *
from .visual_system import ACCENT, WARM, COEFFICIENT, MUTED, math, ar, en, WEIGHT_BOLD
from .matrix_components import matrix, uniform_row_box, uniform_col_box


def tex_matrix(values):
    return r'\begin{bmatrix}' + r'\\'.join('&'.join(map(str,row)) for row in values) + r'\end{bmatrix}'


def operation_factor(tex, kind):
    rhs=tex.split(r'\to',1)[-1]
    if kind.endswith('scale'):
        return re.split(r'[RC]_',rhs)[0] or '1'
    tail=re.split(r'[RC]_(?:\{[^}]+\}|[A-Za-z0-9])',rhs,maxsplit=1)[-1]
    factor=re.split(r'[RC]_',tail)[0].strip()
    return {'+':'1','-':'-1','':'1'}.get(factor,factor.lstrip('+'))


def numeric_fraction(value):
    """Read ordinary and TeX numeric fractions without symbolic evaluation."""
    value=str(value).strip()
    value=re.sub(r'\\frac\{(-?\d+)\}\{(\d+)\}', r'\1/\2', value)
    value=re.sub(r'\\frac(\d)(\d)', r'\1/\2', value)
    return Fraction(value)


def multiplied_entry(factor,value):
    v=str(value)
    if v in (r'\cdots',r'\vdots',r'\ddots'):return v
    try:
        q=numeric_fraction(factor)*numeric_fraction(v)
        return str(q.numerator) if q.denominator==1 else rf'\frac{{{q.numerator}}}{{{q.denominator}}}'
    except (ValueError,ZeroDivisionError):
        if factor=='1':return v
        if factor=='-1':return '-'+v if not v.startswith('-') else v[1:]
        return factor+v if len(factor)==1 and factor.isalpha() else rf'({factor})({v})'


class ElementaryOperationsMixin:
    # One actual font size throughout the lecture: individual labels never shrink.
    OPERATION_LABEL_FONT_SIZE = 18
    OPERATION_LABEL_CLEARANCE = .10

    def operation_caption(self,tex):
        tex=tex.split(r'\qquad')[0].split(r'\quad')[0].strip()
        return math(tex,self.OPERATION_LABEL_FONT_SIZE,WHITE)

    def operation_arrow(self,tex,left,right,y,size=None):
        available=max(.4,right-left)
        # TeX constructs the leader at its final length. Only its shaft grows;
        # the font's arrowhead is never stretched horizontally.
        label=self.operation_caption(tex)
        required=label.width*1.05+self.OPERATION_LABEL_CLEARANCE
        if available+1e-3<required:
            raise ValueError(f'Operation arrow needs {required:.3f} units, available {available:.3f}: {tex}')
        width=min(available,max(.75,required))
        if not hasattr(self,'_arrow_em_width'):
            w1=math(r'\xrightarrow{\hspace{1em}}',30).width
            w2=math(r'\xrightarrow{\hspace{2em}}',30).width
            self._arrow_em_width=(w1,w2-w1)
        w1,delta=self._arrow_em_width
        em=max(0,(width-w1)/delta+1)
        shaft=math(r'\xrightarrow{\hspace{'+f'{em:.4f}'+r'em}}',30,WHITE)
        # At the minimum TeX arrow length, a uniform scale preserves the head.
        if shaft.width>width:shaft.scale_to_fit_width(width)
        shaft.move_to([(left+right)/2,y,0])
        label.next_to(shaft,UP,buff=.12)
        return VGroup(shaft,label)

    def begin_operation(self,arrow):
        """Sustain yellow caption emphasis until the complete operation ends."""
        if arrow is not None:
            self.play(arrow[1].animate.set_color(COEFFICIENT),run_time=.18)
            self.active_operation_arrow=arrow

    def end_operation(self,arrow):
        if arrow is not None:
            self.play(arrow[1].animate.set_color(WHITE),run_time=.18)
            self.active_operation_arrow=None

    def result_box(self,m):
        return SurroundingRectangle(m,color=ACCENT,buff=.14,stroke_width=1.4,
                                    fill_color=ACCENT,fill_opacity=.045)

    def operations_line(self,operations,y=1.45,size=29,separator=r',\quad'):
        parts=VGroup()
        for n,op in enumerate(operations):
            if n:parts.add(math(separator,size))
            parts.add(math(op[0],size))
        parts.arrange(RIGHT,buff=.22)
        self.fit_width(parts,11.9);parts.move_to([0,y,0])
        self.show(parts)
        parts.operation_terms=list(parts)[::2]
        return parts

    def activate_operation(self,line,index):
        self.play(*[term.animate.set_color(COEFFICIENT if n==index else WHITE)
                    for n,term in enumerate(line.operation_terms)],run_time=.25)

    def solution_heading(self,y=.30):
        label=ar('الحل',28,ACCENT,WEIGHT_BOLD).move_to([0,y,0])
        underline=Underline(label,buff=.10,color=ACCENT,stroke_width=1.4).scale(1.12)
        self.show(label,time=.25)
        self.play(Create(underline),run_time=.25)
        return VGroup(label,underline)

    def operation_indices(self,m,column=False,names=None,size=22):
        count=m.ncols if column else m.nrows
        labels=VGroup()
        for n in range(count):
            name=(names[n] if names else (rf'C_{{{n+1}}}' if column else rf'R_{{{n+1}}}'))
            if not name:continue
            label=math(name,size,MUTED)
            label.next_to(m.col(n),UP,buff=.16) if column else label.next_to(m.row(n),LEFT,buff=.30)
            if not column:label.next_to(m.brackets,LEFT,buff=.20).set_y(m.row(n).get_center()[1])
            labels.add(label)
        return labels

    def operation_box(self,m,index,color,column=False):
        if not column:return uniform_row_box(m,index,color)
        # Long symbolic column entries need their full width, rather than a
        # centre-distance cap intended for uniform short numeric entries.
        box=Rectangle(width=m.col(index).width+.10,height=m.brackets.height-.12,
                      color=color,stroke_width=2,fill_color=color,fill_opacity=.045)
        return box.move_to([m.col(index).get_center()[0],m.brackets.get_center()[1],0])

    def copy_and_operate(self,source,final,op,prefix,source_indices=None,
                         index_names=None,descriptive=False,ghost_y=-3.45,
                         show_arrow=True,arrow_rule=True,name=None,name_size=26,name_buff=.30,pivot=None,copy_source=True,work_indices=None,active_arrow=None):
        """Copy, select, operate; only a non-unit multiple uses a bottom panel."""
        tex,kind,i,j,_=op
        column=kind.startswith('col_')
        getter=lambda m,k:m.col(k) if column else m.row(k)
        boxer=lambda m,k,color:self.operation_box(m,k,color,column)
        count=source.ncols if column else source.nrows
        labels_names=index_names or [rf'{"C" if column else "R"}_{{{n+1}}}' for n in range(count)]
        arrow=active_arrow
        if show_arrow:
            work_left=final.get_x()-max(source.width,final.width)/2
            start=source.brackets.get_right()[0]+.28
            end=work_left-(.98 if kind.endswith('scale') and not column else .68 if not column else .28)
            arrow=self.operation_arrow(tex,start,end,source.get_y())
            self.latest_operation_arrow=arrow
            self.show(arrow,time=.3)
        self.begin_operation(arrow)
        work=source.copy().move_to(final) if copy_source else source
        if copy_source:self.play(TransformFromCopy(source,work),run_time=.8)
        indices=work_indices if work_indices is not None else self.operation_indices(work,column,labels_names,size=21)
        if copy_source:
            self.show(indices,time=.25);self.hold(prefix+'_copied')
        pivot_guide=None
        if pivot is not None:
            pivot_guide=self.pivot_marker(work,*pivot)
            self.play(Create(pivot_guide),run_time=.25)
            pivot_guide.add_updater(lambda guide:guide.become(self.pivot_marker(work,*pivot)))
        chosen=list(dict.fromkeys([i,j] if kind.endswith(('swap','add')) else [i]))
        source_boxes=VGroup(*[boxer(source,k,WARM if k==i else ACCENT) for k in chosen]) if copy_source else VGroup()
        target_boxes=VGroup(*[boxer(work,k,WARM if k==i else ACCENT) for k in chosen])
        self.play(Create(source_boxes,lag_ratio=0),Create(target_boxes,lag_ratio=0),run_time=.4)
        self.hold(prefix+'_selected')
        final_indices=self.operation_indices(final,column,labels_names,size=21)
        label_motion=lambda: Transform(indices,final_indices)
        box_motion=lambda: Transform(target_boxes,VGroup(*[boxer(final,k,WARM if k==i else ACCENT) for k in chosen]))
        cell_motion=lambda: [Transform(work.cell(r,c),final.cell(r,c)) for r in range(work.nrows) for c in range(work.ncols)]
        ghost=None;ghost_label=None;panel=None
        if kind.endswith('swap'):
            animations=[]
            for r in range(work.nrows):
                for c in range(work.ncols):
                    new_c=j if column and c==i else i if column and c==j else c
                    new_r=j if not column and r==i else i if not column and r==j else r
                    animations.append(Transform(work.cell(r,c),final.cell(new_r,new_c),path_arc=PI/3))
            # Colours travel with the two exchanged rows/columns.
            swapped_boxes=VGroup(*[boxer(final,j if k==i else i,WARM if k==i else ACCENT) for k in chosen])
            self.play(*animations,Transform(work.brackets,final.brackets),label_motion(),
                      Transform(target_boxes,swapped_boxes,path_arc=PI/3),run_time=1.05)
        elif kind.endswith('scale'):
            factor=operation_factor(tex,kind).strip()
            label_index=sum(bool(x) for x in labels_names[:i])
            def scalar_indices(m):
                group=self.operation_indices(m,column,labels_names,size=21)
                replacement=self.fit_width(math(factor+labels_names[i],21,COEFFICIENT),.76)
                if column:replacement.next_to(m.col(i),UP,buff=.16)
                else:replacement.next_to(m.brackets,LEFT,buff=.20).set_y(m.row(i).get_y())
                group[label_index].become(replacement)
                return group
            temporary=scalar_indices(work);final_temporary=scalar_indices(final)
            self.play(Transform(indices,temporary),run_time=.22)
            self.play(*cell_motion(),Transform(work.brackets,final.brackets),Transform(indices,final_temporary),
                      box_motion(),run_time=.85)
            self.play(Transform(indices,final_indices),run_time=.22)
        else:
            factor=operation_factor(tex,kind).strip()
            magnitude=factor[1:] if factor.startswith('-') else factor
            destinations=[final.cell(r,i) for r in range(final.nrows)] if column else list(final.row(i))
            if magnitude=='1':
                # Addition/subtraction directly inside the copied matrix: no
                # artificial multiplication by -1 and no calculation panel.
                moving=getter(work,j).copy().set_opacity(.7);self.add(moving)
                self.play(*[moving[k].animate.move_to(dst).set_opacity(0) for k,dst in enumerate(destinations)],
                          *cell_motion(),Transform(work.brackets,final.brackets),label_motion(),box_motion(),run_time=.95)
                self.remove(moving)
            else:
                donor_values=[work.values[r][j] for r in range(work.nrows)] if column else work.values[j]
                ghost=VGroup(*[math(v,29,ACCENT) for v in donor_values]).arrange(RIGHT,buff=.32)
                self.fit_width(ghost,8.8);ghost.move_to([.25,ghost_y,0])
                base_label=labels_names[j] or (r'C_j' if column else r'R_j')
                ghost_label=math(base_label,25,ACCENT).next_to(ghost,LEFT,buff=.35)
                contents=VGroup(ghost_label,ghost).move_to([0,ghost_y,0])
                panel=self.calculation_panel(contents,min_width=4.0,padding=(.45,.22))
                self.play(Create(panel),TransformFromCopy(getter(work,j),ghost),FadeIn(ghost_label),run_time=.65)
                scaled=VGroup(*[math(multiplied_entry(magnitude,v),29,ACCENT) for v in donor_values]).arrange(RIGHT,buff=.32)
                self.fit_width(scaled,8.8);scaled.move_to(ghost)
                newlabel=math(magnitude+base_label,25,ACCENT).next_to(scaled,LEFT,buff=.35)
                bounds=VGroup(newlabel,scaled)
                reserved=max(abs(bounds.get_left()[0]),abs(bounds.get_right()[0]))*2+.45
                expanded=panel.copy().stretch_to_fit_width(max(panel.width,reserved))
                expanded.stretch_to_fit_height(max(panel.height,bounds.height+.22))
                self.play(Transform(ghost,scaled),Transform(ghost_label,newlabel),Transform(panel,expanded),run_time=.65)
                self.hold(prefix+'_multiple')
                moving=ghost.copy();self.add(moving)
                self.play(*[moving[k].animate.move_to(dst).set_opacity(0) for k,dst in enumerate(destinations)],
                          *cell_motion(),Transform(work.brackets,final.brackets),label_motion(),box_motion(),run_time=.95)
                self.remove(moving)
        if pivot_guide is not None:
            pivot_guide.clear_updaters();self.remove(pivot_guide)
        self.remove(*work.get_family(),*indices.get_family());self.add(final,final_indices)
        self.latest_result_indices=final_indices
        if ghost is not None:self.play(FadeOut(ghost),FadeOut(ghost_label),FadeOut(panel),run_time=.3)
        self.end_operation(arrow)
        if name:self.show(math(name,name_size,ACCENT).next_to(final,UP,buff=name_buff),time=.2)
        return final,VGroup(source_boxes,target_boxes)

    def chain_layout(self,values,operations,y=-.65,max_height=2.35,size=34,width=12.35,x=0):
        mats=[matrix(v,size=size,h_buff=.38,v_buff=.34) for v in values]
        # Keep the approved matrix scale first. Allocate arrow/caption space in
        # world units afterwards, so a long caption never receives a smaller font.
        containers=[VGroup(m,Rectangle(width=m.width+.7,height=m.height,stroke_opacity=0).move_to(m).shift(LEFT*.35)) for m in mats]
        pieces=[]
        for n,c in enumerate(containers):
            pieces.append(c)
            if n<len(operations):pieces.append(Rectangle(width=1.9,height=.1,stroke_opacity=0))
        layout=VGroup(*pieces).arrange(RIGHT,buff=.14)
        self.fit_width(layout,width)
        if max(m.height for m in mats)>max_height:layout.scale(max_height/max(m.height for m in mats))
        gaps=[]
        for op in operations:
            caption=self.operation_caption(op[0])
            gutter=.98 if op[1].endswith('scale') and not op[1].startswith('col_') else .68 if not op[1].startswith('col_') else .28
            gaps.append(.28+gutter+max(.75,caption.width*1.05+self.OPERATION_LABEL_CLEARANCE))
        stations=[max(mats[n].width,mats[n-1].width if n else 0) for n in range(len(mats))]
        available=width-.65-sum(gaps)
        if available<=0:raise ValueError('Chain needs another solution row at this caption size.')
        factor=min(1,available/sum(stations))
        for m in mats:m.scale(factor)
        stations=[w*factor for w in stations]
        total=.65+sum(stations)+sum(gaps)
        cursor=x-total/2+.65
        for n,m in enumerate(mats):
            m.move_to([cursor+stations[n]/2,y,0])
            cursor+=stations[n]+(gaps[n] if n<len(gaps) else 0)
        return mats

    def operation_chain(self, values, operations, prefix, labels=None, y=-.65,
                        max_height=2.35,final_box=False,size=34,active_ops=None,width=12.35,x=0,name_size=26,name_buff=.25,ghost_y=-3.45):
        """Successive complete matrix copies followed by in-place row operations."""
        mats=self.chain_layout(values,operations,y,max_height,size,width,x)
        self.show(mats[0]);self.show(self.operation_indices(mats[0]),time=.2)
        if labels and labels[0]:self.show(math(labels[0],name_size,ACCENT).next_to(mats[0],UP,buff=name_buff),time=.2)
        self.hold(prefix+'_given')
        for n,op in enumerate(operations):
            if active_ops is not None:self.activate_operation(active_ops,n)
            result,guides=self.copy_and_operate(mats[n],mats[n+1],op,prefix+f'_step_{n+1}',name=labels[n+1] if labels else None,name_size=name_size,name_buff=name_buff,ghost_y=ghost_y)
            self.play(FadeOut(guides),run_time=.25)
            if final_box and n==len(operations)-1:
                box=self.result_box(result)
                self.play(Create(box),run_time=.35)
            self.hold(prefix+f'_operation_{n+1}')
        return mats


# Default base for the next elementary-operation lectures. Existing Chapter 1
# classes remain untouched; new lectures inherit all approved behaviours here.
from .lecture_base import CourseLecture

class ElementaryOperationsLectureBase(ElementaryOperationsMixin, CourseLecture):
    def hold(self,stage):
        self.stop(stage)
        # Chapter 2 stops are explicit: no changes to Chapter 1 policy.
        self.teaching_pause(stage)
        if os.getenv('LECTURE_GEOMETRY_AUDIT') and self.qa_dir:
            import json
            from pathlib import Path
            violations=[]
            for mob in self.mobjects:
                if mob is self.header and getattr(self,'board_mode',False):continue
                bounds=[float(mob.get_left()[0]),float(mob.get_right()[0]),float(mob.get_bottom()[1]),float(mob.get_top()[1])]
                if bounds[0]<-7.12 or bounds[1]>7.12 or bounds[2]<-4.01 or bounds[3]>4.01:
                    violations.append({'object':type(mob).__name__,'bounds':bounds})
            if not hasattr(self,'geometry_audit'):self.geometry_audit=[]
            active=getattr(self,'active_operation_arrow',None)
            self.geometry_audit.append({'stage':stage,'outside_frame':violations,
                'active_operation_color':active[1].get_color().to_hex() if active is not None else None})
            (Path(self.qa_dir)/'geometry_audit.json').write_text(json.dumps(self.geometry_audit,indent=2))

    def formula(self,tex,y=0,size=40,color=WHITE):
        return self.fit_width(math(tex,size,color),12.0).move_to([0,y,0])


    def stop(self,stage,purpose='explanation'):
        super().stop(stage,purpose)
        if stage=='I01_intro':self.teaching_pause(stage,purpose)

    def page(self,title,related=False):
        self.clean(keep=tuple(x for x in (self.header,self.heading if related else None) if x is not None))
        if getattr(self,'board_mode',False):
            target=ar(title,32,ACCENT,WEIGHT_BOLD).to_edge(RIGHT,buff=.68).set_y(3.12)
            if self.heading is not None:self.play(ReplacementTransform(self.heading,target),run_time=.3)
            else:self.show(target)
            self.heading=target
        else:
            self.title(title)
        self.fit_width(self.heading,12.4).to_edge(RIGHT,buff=.68)

    def text(self,text,y=1.5,size=29,width=12.1):
        p=self.definition_paragraph(text,max_width=width,max_height=1.35,font_size=size,min_font_size=24)
        return p.to_edge(RIGHT,buff=.68).set_y(y)

    def rule(self,tex,y=.9,size=39):
        f=self.formula(tex,y,size);b=self.calculation_panel(f,min_width=5.6,color=WHITE)
        self.show(f,b);return VGroup(b,f)

    def formal_intro(self):
        # Both languages have the same actual font size and uniform scale.
        probe_ar=ar(self.TITLE_AR,44,WHITE,WEIGHT_BOLD)
        probe_en=en(self.TITLE_EN,44,WHITE,WEIGHT_BOLD)
        common_size=44*min(1,6.05/max(probe_ar.width,probe_en.width))
        return super().formal_intro(title_ar_size=common_size,title_en_size=common_size,header_title_scale=getattr(self,"HEADER_TITLE_SCALE",.53))
