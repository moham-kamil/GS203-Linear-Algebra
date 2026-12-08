"""Reusable, source-led system/equation/matrix choreography approved for 3-1.

Opt-in base: earlier lecture classes keep their existing presentation behaviour.
"""
import json
from pathlib import Path
import numpy as np
from manim import *
from .visual_system import ar,en,math,math_parts,rtl_text_box,ACCENT,MUTED,WARM,COEFFICIENT,VARIABLE,WEIGHT_BOLD
from .linear_systems import LinearSystemsLectureBase,EquationSystem,augmented_matrix,AugmentedMatrix
from .matrix_components import matrix


def white_augmented_matrix(values,*args,**kwargs):
    m=augmented_matrix(values,*args,**kwargs);m.divider.set_color(WHITE);return m


class SystemsTeachingMixin:
    reduction_matrix=staticmethod(white_augmented_matrix)
    BOX_OPACITY=.07
    DEFINITION_FONT=29

    def header_template(self):
        chapter=ar(self.CHAPTER_AR,17.28,MUTED).to_edge(RIGHT,buff=.45).set_y(3.42)
        title=ar(self.TITLE_AR,19.5,WHITE,WEIGHT_BOLD)
        dash=en('—',18,MUTED);lecture=ar(self.LECTURE_AR,19.44,ACCENT)
        line=VGroup(title,dash,lecture).arrange(RIGHT,buff=.16).to_edge(RIGHT,buff=.45).set_y(3.08)
        course=ar('رياضة 3 | GS203',17.05).to_edge(LEFT,buff=.45).set_y(3.42)
        instructor=ar(self.INSTRUCTOR_AR,16.82,MUTED).to_edge(LEFT,buff=.45).set_y(3.08)
        divider=Line([-6.65,2.8,0],[6.65,2.8,0],color=MUTED,stroke_width=.9,stroke_opacity=.16)
        return VGroup(VGroup(course,instructor),VGroup(chapter,line),divider).set_z_index(20)

    def formal_intro(self):
        from .visual_system import place_back_to_back,start_from_center
        chapter=ar(self.CHAPTER_AR,24,MUTED).move_to([0,2.25,0])
        lar=ar(self.LECTURE_AR,27,ACCENT);le=en(self.LECTURE_EN,25,ACCENT)
        ta,te=self.bilingual_title_lines(getattr(self,'TITLE_AR_LINES',[self.TITLE_AR]),getattr(self,'TITLE_EN_LINES',[self.TITLE_EN]))
        for t in [ta,te]:self.fit_width(t,6.05);t.scale(.85)
        course=ar('رياضة 3 | GS203',31).move_to([0,-1.65,0]);instructor=ar(self.INSTRUCTOR_AR,29,MUTED).move_to([0,-2.28,0])
        place_back_to_back(lar,le,1.20,gap=.28);place_back_to_back(ta,te,-.20,gap=.34)
        mobs=[lar,le,ta,te];targets=[m.get_center().copy() for m in mobs]
        seam=Line([0,-1.02,0],[0,1.65,0],color=MUTED,stroke_width=1,stroke_opacity=.16)
        self.show(chapter,time=.55)
        for m,side,y in [(lar,'ar',1.2),(le,'en',1.2),(ta,'ar',-.2),(te,'en',-.2)]:start_from_center(m,side,y)
        self.play(Create(seam),*[m.animate.move_to(t).set_opacity(1) for m,t in zip(mobs,targets)],run_time=.9)
        self.show(course,instructor,time=.6);self.stop('I01_intro')
        h=self.header_template()
        self.play(ReplacementTransform(ta,h[1][1][0]),ReplacementTransform(lar,h[1][1][2]),ReplacementTransform(chapter,h[1][0]),
                  ReplacementTransform(course,h[0][0]),ReplacementTransform(instructor,h[0][1]),FadeOut(le),FadeOut(te),FadeOut(seam),
                  FadeIn(h[1][1][1]),Create(h[2]),run_time=1.15)
        self.remove(*h.get_family());self.header=h;self.add(h);self.stop('I02_header')

    def bilingual_title_lines(self,arabic,english,size=44):
        """Internal line alignment follows the language, preserving the intro anchors."""
        a=VGroup(*[ar(t,size,WHITE,WEIGHT_BOLD) for t in arabic]).arrange(DOWN,buff=.18,aligned_edge=RIGHT)
        e=VGroup(*[en(t,size,WHITE,WEIGHT_BOLD) for t in english]).arrange(DOWN,buff=.18,aligned_edge=LEFT)
        return a,e

    def point_annotation(self,position,label='(x,y)',offset=(1.0,-.42,0)):
        """Plain white point and nearby white coordinates; no text/point halos."""
        p=np.asarray(position,dtype=float)
        dot=Dot(p,radius=.08,color=WHITE)
        text=math(label,27,WHITE).move_to(p+np.asarray(offset,dtype=float))
        group=VGroup(dot,text).set_z_index(12)
        group.is_point_annotation=True
        return group

    def text(self,text,y=1.45,size=29,width=12.1):
        p=rtl_text_box(text,max_width=width,max_height=2.05,font_size=size,min_font_size=size,line_spacing=.16)
        p.to_edge(RIGHT,buff=.68).set_y(y)
        if y>0 and self.heading is not None:
            ceiling=self.heading.get_bottom()[1]-.25
            if p.get_top()[1]>ceiling:p.shift(DOWN*(p.get_top()[1]-ceiling))
        return p

    def definition_text(self,text):
        p=self.text(text,0,self.DEFINITION_FONT)
        assert len(p)<=3,(text,len(p))
        p.to_edge(RIGHT,buff=.68)
        p.shift(UP*(self.heading.get_bottom()[1]-.25-p.get_top()[1]))
        p.is_definition=True;p.definition_font=self.DEFINITION_FONT
        return p

    def box(self,mob,color=ACCENT,buff=.14):
        return SurroundingRectangle(mob,color=color,buff=buff,stroke_width=1.4,fill_color=color,fill_opacity=self.BOX_OPACITY)

    def result_box(self,m):return self.box(m)

    def calculation_panel(self,content,**kwargs):
        panel=super().calculation_panel(content,**kwargs)
        panel.set_fill(panel.get_color(),opacity=self.BOX_OPACITY)
        if panel.get_bottom()[1]<-3.40:
            delta=UP*(-3.40-panel.get_bottom()[1]);content.shift(delta);panel.shift(delta)
        return panel

    def copy_and_operate(self,*args,**kwargs):
        kwargs['ghost_y']=-3.02
        return super().copy_and_operate(*args,**kwargs)

    def matrix_caption(self,matrix,name,size=27,direction=UP):
        brace=Brace(matrix.brackets,direction,buff=.12,color=MUTED)
        label=math(name,size,WHITE).next_to(brace,direction,buff=.07)
        caption=VGroup(brace,label);caption.is_matrix_caption=True;caption.caption_name=name
        return caption

    def reveal_matrix_caption(self,m,name,stage=None,size=27):
        caption=self.matrix_caption(m,name,size)
        self.play(GrowFromCenter(caption[0]),FadeIn(caption[1]),run_time=.45)
        self.remove(*caption.get_family());self.add(caption)
        if stage:self.hold(stage)
        return caption

    def symbol_legend(self,source,items,prefix,y=-2.0,symbol_y=-2.75):
        """Copy each symbol category to its column, then reveal its name above."""
        legends=VGroup()
        for k,(name,tex,color,objects,x) in enumerate(items):
            symbols=math(tex,37,color).move_to([x,symbol_y,0]);self.fit_width(symbols,3.85)
            label=ar(name,27,color,WEIGHT_BOLD).move_to([x,y,0]);self.fit_width(label,4.0)
            self.play(*[obj.animate.set_color(color) for obj in objects],run_time=.35)
            self.play(TransformFromCopy(VGroup(*objects),symbols),run_time=.75)
            self.play(FadeIn(label),run_time=.3)
            legends.add(VGroup(label,symbols));self.hold(prefix+['_variables','_coefficients','_constants'][k])
        return legends

    def alignment_guides(self,system,prefix):
        for c in range(len(system.terms[0])):
            boxes=VGroup(*[self.box(row[c],color=ACCENT,buff=.08) for row in system.terms])
            self.play(Create(boxes),run_time=.35);self.hold(prefix+f'_aligned_column_{c+1}')
            self.play(FadeOut(boxes),run_time=.2)

    def reorder_system(self,system,coefficients,rhs,prefix,*,variables=None,size=35,guides=True):
        canonical=EquationSystem(coefficients,rhs,variables=variables,size=size,orders=[list(range(len(coefficients[0]))) for _ in coefficients])
        self.fit_width(canonical,system.width if system.width>5.5 else 6.0);canonical.move_to(system)
        for r,order in enumerate(system.term_orders):
            if order==list(range(len(order))):continue
            animations=[]
            for c in range(len(order)):
                old_slot=order.index(c);new_slot=c
                arc=(PI/2 if old_slot<new_slot else -PI/2) if old_slot!=new_slot else 0
                animations.append(Transform(system.terms[r][c],canonical.terms[r][c],path_arc=arc))
            animations.extend([Transform(system.equal_signs[r],canonical.equal_signs[r]),Transform(system.rhs[r],canonical.rhs[r])])
            self.play(*animations,run_time=.95);self.hold(prefix+f'_reordered_row_{r+1}')
        # Align all unchanged rows and the common brace at the same final anchors.
        self.play(Transform(system.left_brace,canonical.left_brace),run_time=.25)
        self.remove(*system.get_family());self.add(canonical)
        if guides:self.alignment_guides(canonical,prefix)
        return canonical

    def system_to_augmented(self,system,values,prefix,*,center=(3.3,-.3,0),size=34,name=r'[A\mid B]'):
        target=white_augmented_matrix(values,size=size,h_buff=.33,v_buff=.27).move_to(center)
        self.fit_width(target,5.6)
        self.play(Create(target.brackets),run_time=.35)
        for r,terms in enumerate(system.terms):
            guide=self.box(system.equations[r],COEFFICIENT,buff=.1)
            self.play(Create(guide),run_time=.25)
            self.play(*[TransformFromCopy(t,target.cell(r,c)) for c,t in enumerate(terms)],
                      TransformFromCopy(system.rhs[r],target.cell(r,target.ncols-1)),run_time=.8)
            self.play(FadeOut(guide),run_time=.18);self.hold(prefix+f'_to_matrix_row_{r+1}')
        self.remove(*target.get_family());self.add(target)
        caption=self.reveal_matrix_caption(target,name)
        self.hold(prefix+'_matrix_ready')
        return target,caption

    def merge_augmented(self,a,b,prefix,*,center=(3.2,-.6,0),size=33,captions=()):
        vals=[row+[b.values[r][0]] for r,row in enumerate(a.values)]
        target=white_augmented_matrix(vals,size=size,h_buff=.34,v_buff=.27).move_to(center)
        self.fit_width(target,5.9)
        movements=[Transform(a.cell(r,c),target.cell(r,c)) for r in range(a.nrows) for c in range(a.ncols)]
        movements.extend(Transform(b.cell(r,0),target.cell(r,target.ncols-1)) for r in range(b.nrows))
        self.play(*movements,FadeOut(a.brackets),FadeOut(b.brackets),
                  *[FadeOut(c) for c in captions],Create(target.brackets),run_time=1.)
        self.remove(*a.get_family(),*b.get_family());self.add(target)
        cap=self.reveal_matrix_caption(target,r'[A\mid B]')
        self.hold(prefix+'_merged_augmented');return target,cap

    def reduction_from_prepared(self,matrix,caption,values,operations,prefix,**kwargs):
        self.clean(keep=(self.header,self.heading,matrix))
        return self.reduction_run(values,operations,prefix,prepared_matrix=matrix,**kwargs)

    def matrix_to_system(self,m,coefficients,rhs,prefix):
        box=getattr(self,'latest_form_box',None);cap=getattr(self,'latest_form_caption',None)
        keep=tuple(x for x in (self.header,self.heading,m,box,cap) if x is not None)
        self.clean(keep=keep)
        delta=np.array([-3.35,.08,0])-m.get_center()
        self.play(m.animate.shift(delta),*([box.animate.shift(delta)] if box is not None else []),
                  *([cap.animate.shift(delta)] if cap is not None else []),run_time=.7)
        system=EquationSystem(coefficients,rhs,size=34).move_to([3.05,.08,0]);self.fit_width(system,5.5)
        self.play(GrowFromCenter(system.left_brace),run_time=.3)
        for r in range(len(rhs)):
            self.play(TransformFromCopy(m.row(r),system.equations[r]),run_time=.75)
            self.hold(prefix+f'_from_matrix_row_{r+1}')
        self.remove(*system.get_family());self.add(system)
        self.play(FadeOut(m),*([FadeOut(box)] if box is not None else []),
                  *([FadeOut(cap)] if cap is not None else []),system.animate.move_to([-3.2,-.35,0]),run_time=.7)
        return system

    def back_substitute(self,coefficients,rhs,steps,solution,prefix,source_matrix=None,source_system=None,keep=()):
        if source_matrix is not None:system=self.matrix_to_system(source_matrix,coefficients,rhs,prefix)
        elif source_system is not None:
            system=source_system
            self.clean(keep=(self.header,self.heading,source_system,*keep))
            # Translate the original glyphs without a system-to-system morph.
            self.play(system.animate.shift(RIGHT*(-3.2-system.get_x())),run_time=.7)
            self.hold(prefix+'_moved_original')
            zeros=[system.terms[r][c] for r,row in enumerate(coefficients) for c,q in enumerate(row) if not q]
            signs=[]
            if getattr(system,'show_zeros',False):
                for r,row in enumerate(coefficients):
                    c=next((c for c,q in enumerate(row) if q),None)
                    if c is not None and c>0 and row[c]>0:
                        signs.append(system.terms[r][c][0][0])
            if zeros or signs:self.play(*[m.animate.set_opacity(0) for m in zeros+signs],run_time=.45)
        else:
            self.clean(keep=(self.header,self.heading))
            system=EquationSystem(coefficients,rhs,size=34).move_to([-3.2,-.35,0]);self.show(system)
        self.hold(prefix+'_triangular_system')
        marker=None
        for k,(row,formula,value_tex) in enumerate(steps):
            target=self.box(system.equations[row],COEFFICIENT,buff=.1)
            if marker is None:marker=target;self.play(Create(marker),run_time=.3)
            else:self.play(Transform(marker,target),run_time=.3)
            calc=math(formula,30).move_to([2.85,.46-k*.77,0]);self.fit_width(calc,5.55)
            self.play(TransformFromCopy(system.equations[row],calc),run_time=.65)
            answer=math(value_tex,37,ACCENT).move_to(calc)
            self.play(ReplacementTransform(calc,answer),run_time=.5);self.hold(prefix+f'_value_{k+1}')
        self.play(FadeOut(marker),run_time=.2)
        result=math(r'X=\begin{bmatrix}'+r'\\'.join(map(str,solution))+r'\end{bmatrix}\qquad S=\{('+','.join(map(str,solution))+r')\}',34).move_to([0,-2.61,0])
        self.show(result);self.play(Create(self.result_box(result)),run_time=.35);self.hold(prefix+'_solution')
        return system

    def hold(self,stage):
        super().hold(stage)
        if self.qa_dir:
            violations=[]
            ceiling=2.80 if getattr(self,'board_mode',False) else 2.15
            for mob in self.mobjects:
                if mob is self.header or mob is self.heading:continue
                if mob.width<1e-6 or mob.height<1e-6:continue
                bounds=[float(mob.get_left()[0]),float(mob.get_right()[0]),float(mob.get_bottom()[1]),float(mob.get_top()[1])]
                if bounds[0]<-6.70 or bounds[1]>6.70 or bounds[2]<-3.72 or bounds[3]>ceiling:
                    violations.append({'type':type(mob).__name__,'bounds':bounds})
            family={id(x):x for root in self.mobjects for x in root.get_family()}
            dividers=[x.divider.get_color().to_hex() for x in family.values() if isinstance(x,AugmentedMatrix)]
            captions=[{'name':x.caption_name,'color':x[1].get_color().to_hex()} for x in family.values() if getattr(x,'is_matrix_caption',False)]
            definitions=[{'font':x.definition_font,'lines':len(x),'gap':float(self.heading.get_bottom()[1]-x.get_top()[1])} for x in family.values() if getattr(x,'is_definition',False)]
            solution=getattr(self,'app_solution_heading',None)
            record={'stage':stage,'violations':violations,'divider_colors':dividers,'matrix_captions':captions,'definitions':definitions}
            if stage.startswith(('SOL_','EQ_back','TYPE_','INT_')):
                record['definition_count']=len(definitions)
                record['points']=[{'point':x[0].get_center().tolist(),'color':x[0].get_color().to_hex(),
                    'label_color':x[1].get_color().to_hex(),'label_bounds':[float(x[1].get_left()[0]),float(x[1].get_right()[0]),float(x[1].get_bottom()[1]),float(x[1].get_top()[1])]} for x in family.values() if getattr(x,'is_point_annotation',False)]
                from .coordinate_diagrams import CoordinatePlanes
                record['plane_views']=[]
                for x in family.values():
                    if not isinstance(x,CoordinatePlanes):continue
                    v={'visible_planes':x.visible_planes,'axes':x.axes_visible,'azimuth':x.azimuth,'offsets':list(map(float,x.offsets)),
                       'point_visible':x.intersection_enabled and x.visible_planes==len(x.normals)}
                    if v['point_visible']:
                        v.update(intersection=x.intersection().tolist(),screen_expected=x.project(x.intersection()).tolist(),screen_actual=x.intersection_annotation[0].get_center().tolist(),
                                 point_color=x.intersection_annotation[0].get_color().to_hex(),label_color=x.intersection_annotation[2].get_color().to_hex())
                    record['plane_views'].append(v)
            if stage.startswith('APP01') and solution is not None:record['solution_heading_visible']=all(id(x) in family for x in solution)
            report=getattr(self,'safe_audit',[]);report.append(record);self.safe_audit=report
            (Path(self.qa_dir)/'safe_area.json').write_text(json.dumps(report,indent=2))

    def read_reduced_solution(self,m,solution,prefix):
        # Keep V1's approved identity-row -> scalar-solution animation.
        self.clean(keep=(self.header,self.heading))
        note=self.definition_text('نقرأ حل المنظومة مباشرة من الصورة الدرجية المختزلة:');self.show(note)
        left=m.copy().set_color(WHITE).move_to([-3.2,-.5,0]);self.show(left)
        self.reveal_matrix_caption(left,r'\operatorname{RREF}([A\mid B])',size=25)
        n=len(solution);names=['x','y','z'][:n] if n<=3 else [rf'x_{{{i+1}}}' for i in range(n)];guide=None
        for r,(name,value) in enumerate(zip(names,solution)):
            marker=self.operation_box(left,r,COEFFICIENT)
            if guide is None:guide=marker;self.play(Create(guide),run_time=.3)
            else:self.play(Transform(guide,marker),run_time=.3)
            answer=math(name+'='+str(value),34,ACCENT).move_to([2.5,.30-r*.82,0])
            self.play(TransformFromCopy(left.row(r),answer),run_time=.55);self.hold(prefix+f'_read_{r+1}')
        self.play(FadeOut(guide),run_time=.2)
        result=math(r'X=\begin{bmatrix}'+r'\\'.join(map(str,solution))+r'\end{bmatrix}\qquad S=\{('+','.join(map(str,solution))+r')\}',32).move_to([0,-2.65,0])
        self.show(result);self.play(Create(self.result_box(result)),run_time=.4);self.hold(prefix+'_solution')


    def method_chain(self,reduced,y=-1.50):
        a=white_augmented_matrix([[r'a_{11}',r'a_{12}',r'a_{13}',r'b_1'],[r'a_{21}',r'a_{22}',r'a_{23}',r'b_2'],[r'a_{31}',r'a_{32}',r'a_{33}',r'b_3']],size=27,h_buff=.24,v_buff=.25)
        vals=([[1,0,0,'*'],[0,1,0,'*'],[0,0,1,'*']] if reduced else [[r'c_1','*','*','*'],[0,r'c_2','*','*'],[0,0,r'c_3','*']])
        end=white_augmented_matrix(vals,size=29,h_buff=.26,v_buff=.25);x=matrix([[r'x_1'],[r'x_2'],[r'x_3']],size=32,v_buff=.3)
        a.move_to([-4.8,y,0]);end.move_to([.45,y,0]);x.move_to([5.05,y,0])
        self.show(a);self.reveal_matrix_caption(a,r'[A\mid B]',size=25)
        arrow1=Arrow(a.get_right()+RIGHT*.17,end.get_left()-RIGHT*.17,color=WHITE,buff=0,stroke_width=1.4,max_tip_length_to_length_ratio=.12)
        label=ar('عمليات صف أولية',22).next_to(arrow1,UP,buff=.18);self.play(GrowArrow(arrow1),FadeIn(label),run_time=.45)
        stable_end=end.copy()
        self.play(TransformFromCopy(a,end),run_time=.8)
        self.remove(*end.get_family());end=stable_end;self.add(end)
        self.reveal_matrix_caption(end,r'\operatorname{'+('RREF' if reduced else 'REF')+r'}([A\mid B])',size=25)
        self.hold('METHOD_'+('jordan' if reduced else 'gauss')+'_form')
        arrow2=Arrow(end.get_right()+RIGHT*.2,x.get_left()-RIGHT*.2,buff=0,color=WHITE,stroke_width=1.4,max_tip_length_to_length_ratio=.12)
        text=ar('قراءة الحل مباشرة' if reduced else 'التعويض العكسي',22).next_to(arrow2,UP,buff=.18)
        self.play(GrowArrow(arrow2),FadeIn(text),run_time=.45)
        stable_x=x.copy();self.play(TransformFromCopy(end,x),run_time=.7)
        self.remove(*x.get_family());x=stable_x;self.add(x)
        self.reveal_matrix_caption(x,'X',size=27);self.hold('METHOD_'+('jordan' if reduced else 'gauss')+'_solution')



class SystemsTeachingLectureBase(SystemsTeachingMixin,LinearSystemsLectureBase):
    """Default for future system lectures using the 3-1 review choreography."""
    pass
