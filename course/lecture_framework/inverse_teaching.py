"""Opt-in inverse-matrix teaching tools, preserving earlier recorded lectures."""
import json
from pathlib import Path
import numpy as np
from manim import *
from .matrix_components import EntryMatrix,bracket_pair,matrix
from .systems_teaching import SystemsTeachingLectureBase
from .visual_system import math,math_parts,ar,en,ACCENT,WARM,COEFFICIENT,MUTED,WEIGHT_BOLD

class InverseAugmentedMatrix(EntryMatrix):
    """Two equally sized blocks; the WHITE divider belongs to every matrix copy."""
    def __init__(self,values,**kwargs):
        super().__init__(values,**kwargs)
        assert self.ncols==2*self.nrows
        self.split=self.nrows
        for row in self.cells:
            for cell in row[self.split:]:cell.shift(RIGHT*.18)
        self.remove(self.brackets)
        self.brackets=bracket_pair(self.entries.get_left()[0]-.23,self.entries.get_right()[0]+.23,
            self.entries.get_bottom()[1]-.14,self.entries.get_top()[1]+.14)
        x=(max(self.cell(r,self.split-1).get_right()[0] for r in range(self.nrows))+
           min(self.cell(r,self.split).get_left()[0] for r in range(self.nrows)))/2
        self.divider=Line([x,self.brackets.get_bottom()[1]+.06,0],[x,self.brackets.get_top()[1]-.06,0],color=WHITE,stroke_width=1.4)
        self.brackets.add(self.divider);self.add(self.brackets);self.move_to(ORIGIN)
    def block(self,index):
        return VGroup(*[self.cell(r,c) for r in range(self.nrows) for c in range(index*self.split,(index+1)*self.split)])

def inverse_augmented_matrix(values,**kwargs):return InverseAugmentedMatrix(values,**kwargs)

class InverseTeachingLectureBase(SystemsTeachingLectureBase):
    reduction_matrix=staticmethod(inverse_augmented_matrix)

    def page(self,*args,**kwargs):
        self.active_definition=None;self.tracked_layout_units=[]
        title=args[0] if args else kwargs.get('title')
        if title==getattr(self,'inverse_page_title',None) and self.heading is not None:
            self.clean(keep=(self.header,self.heading));return
        result=super().page(*args,**kwargs);self.inverse_page_title=title
        return result

    def bilingual_title_lines(self,arabic,english,size=44):
        a,e=super().bilingual_title_lines(arabic,english,size)
        height=max(a.height,e.height)
        for mob in [a,e]:mob.scale_to_fit_height(height)
        factor=min(1,5.8/max(a.width,e.width))
        for mob in [a,e]:mob.scale(factor)
        self.intro_title_heights=[a.height*.85,e.height*.85]
        return a,e

    def formal_intro(self):
        return super().formal_intro()

    def inline_ar_symbol(self,text,symbol,text_size=29,symbol_size=34,color=WHITE):
        label=ar(text,text_size,color,WEIGHT_BOLD);letter=math(symbol,symbol_size,color)
        letter.scale_to_fit_height(label.height*.70)
        group=VGroup(letter,label).arrange(RIGHT,buff=.16)
        letter.set_y(label.get_y()+.025)
        return group

    def visible_definition(self):
        definition=getattr(self,'active_definition',None)
        if definition is None:return None
        return definition if any(definition is x for m in self.mobjects for x in m.get_family()) else None

    def definition_text(self,text):
        if getattr(self,'allow_extended_definition',False):
            p=self.text(text,0,self.DEFINITION_FONT,width=12.8);assert len(p)<=3
            p.to_edge(RIGHT,buff=.68)
            p.shift(UP*(self.heading.get_bottom()[1]-.25-p.get_top()[1]))
            p.is_definition=True;p.definition_font=self.DEFINITION_FONT
        else:p=super().definition_text(text)
        p.shift(DOWN*.10)
        self.active_definition=p
        return p

    def text(self,*args,**kwargs):
        p=super().text(*args,**kwargs);p.is_explanatory_text=True
        definition=self.visible_definition()
        if definition is not None:
            ceiling=definition.get_bottom()[1]-.32
            if p.get_top()[1]>ceiling:p.shift(DOWN*(p.get_top()[1]-ceiling))
        return p

    def fit_below_explanation(self,group,gap=.32):
        texts=[x for x in self.mobjects if getattr(x,'is_explanatory_text',False)
               and x.get_y()>group.get_y() and x.get_right()[0]>group.get_left()[0]
               and x.get_left()[0]<group.get_right()[0]]
        if texts:
            ceiling=min(t.get_bottom()[1] for t in texts)-gap
            if group.get_top()[1]>ceiling:group.shift(DOWN*(group.get_top()[1]-ceiling))
        if group.get_bottom()[1]<-3.45:raise ValueError('Rearrange the page instead of crowding the bottom',group.get_bottom())
        return group

    def matrix_tag(self,m,name,size=25,style='above'):
        if style=='brace':return self.matrix_caption(m,name,size)
        label=math(name+('=' if style=='inline' else ''),size,WHITE)
        label.next_to(m.brackets,LEFT if style=='inline' else UP,buff=.20 if style=='inline' else .10)
        label.is_inline_matrix_name=style=='inline'
        return label

    def reveal_matrix_tag(self,m,name,size=27,style='inline'):
        tag=self.matrix_tag(m,name,size,style);self.show(tag,time=.35);return tag

    def hold(self,stage):
        super().hold(stage)
        if self.qa_dir:
            family={id(x):x for root in self.mobjects for x in root.get_family()}
            blocks=[m for m in family.values() if isinstance(m,InverseAugmentedMatrix)]
            record={'stage':stage,'heading_identity':id(self.heading),'dividers':[m.divider.get_color().to_hex() for m in blocks],
                    'block_sizes':[[m.nrows,m.split,m.ncols-m.split] for m in blocks],
                    'intro_title_heights':getattr(self,'intro_title_heights',None),
                    'retained_units':[{'name':name,'registered_as_unit':any(unit is root for root in self.mobjects)} for name,unit in getattr(self,'tracked_layout_units',[])],
                    'inline_matrix_names':sum(bool(getattr(x,'is_inline_matrix_name',False)) for x in family.values())}
            solution=getattr(self,'app_solution_heading',None)
            if stage.startswith('APP01') and solution is not None:
                record['solution_heading_visible']=all(id(x) in family for x in solution.get_family())
                record['solution_heading_center']=solution.get_center().tolist()
            records=getattr(self,'inverse_audit',[]);records.append(record);self.inverse_audit=records
            (Path(self.qa_dir)/'inverse_audit.json').write_text(json.dumps(records,indent=2))
            texts=[x for x in family.values() if getattr(x,'is_explanatory_text',False)]
            maths=[x for x in family.values() if isinstance(x,(MathTex,EntryMatrix))]
            conflicts=[]
            for text in texts:
                for formula in maths:
                    if any(formula is member for member in text.get_family()):continue
                    points=formula.family_members_with_points()
                    if not points or max(float(x.get_fill_opacity()) for x in points)<.01:continue
                    if formula.get_left()[0]>=text.get_right()[0] or formula.get_right()[0]<=text.get_left()[0]:continue
                    overlap=min(text.get_top()[1],formula.get_top()[1])-max(text.get_bottom()[1],formula.get_bottom()[1])
                    if overlap>.025:conflicts.append({'type':'overlap','text':getattr(text,'text','Arabic paragraph'),'math':getattr(formula,'tex_string',type(formula).__name__),'depth':float(overlap)})
                    elif formula.get_y()<text.get_y():
                        gap=float(text.get_bottom()[1]-formula.get_top()[1])
                        if 0<=gap<.18:conflicts.append({'type':'tight_gap','text':getattr(text,'text','Arabic paragraph'),'math':getattr(formula,'tex_string',type(formula).__name__),'gap':gap})
            panels=[x for x in family.values() if getattr(x,'is_product_calculation_panel',False)]
            page={'stage':stage,'conflicts':conflicts,'product_panels':len(panels)}
            pages=getattr(self,'spacing_audit',[]);pages.append(page);self.spacing_audit=pages
            (Path(self.qa_dir)/'spacing_audit.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2))


    def verify_form(self,m,reduced,prefix):
        # The inversion goal is the LEFT identity block, not RREF of all 2n columns.
        n=m.nrows
        identity=all(m.values[r][c]==str(int(r==c)) for r in range(n) for c in range(n))
        if identity:
            g=self.box(m.block(0),ACCENT,buff=.1)
        else:
            rows=[r for r in range(n) if all(m.values[r][c]=='0' for c in range(n))]
            g=VGroup(*[self.box(VGroup(*[m.cell(r,c) for c in range(n)]),color='#FF6B6B',buff=.1) for r in rows])
        self.play(Create(g),run_time=.35);self.hold(prefix+'_left_block')
        if identity:self.inverse_identity_marker=g
        else:self.singular_row_marker=g

    def result_box(self,m):
        if isinstance(m,InverseAugmentedMatrix) and any(all(q=='0' for q in row[:m.nrows]) for row in m.values):
            return self.singular_row_marker
        if isinstance(m,InverseAugmentedMatrix):return self.inverse_identity_marker
        return super().result_box(m)

    def transpose_copy(self,source,target,time=.7):
        flying=source.copy().move_to(target)
        self.play(TransformFromCopy(source,flying),run_time=.35)
        self.play(Rotate(flying,PI,axis=np.array([1.,-1.,0.]),about_point=flying.get_center()),run_time=time)
        self.play(ReplacementTransform(flying,target),run_time=.3)

    def labelled(self,values,name,center,size=33):
        m=matrix(values,size=size,h_buff=.32,v_buff=.26).move_to(center)
        cap=self.matrix_tag(m,name,size=29,style='inline')
        VGroup(cap,m).arrange(RIGHT,buff=.20).move_to(center)
        return m,cap

    def boxed_formula(self,tex,center=(0,0,0),size=36,color=ACCENT):
        f=math(tex,size).move_to(center);self.fit_width(f,12)
        box=self.box(f,color);self.fit_below_explanation(VGroup(f,box));self.show(f);self.play(Create(box),run_time=.3)
        return f,box

    def product_grid(self,a,b,values,center,y_calc,prefix,*,size=31,cellwise=True,sources=None,transition='copy'):
        """Keep addressable row/column operands; copy their entries into each dot product."""
        c=matrix(values,size=size,h_buff=.32,v_buff=.26)
        expression=VGroup(a,b,math('=',size),c).arrange(RIGHT,buff=.44).move_to(center)
        self.fit_width(expression,11.8)
        early=[]
        for operand in [a,b]:
            if hasattr(operand,'operand_name'):
                operand.early_caption=self.matrix_tag(operand,operand.operand_name,size=24,style='above')
                early.append(operand.early_caption)
        if sources is not None:
            if transition=='move':
                self.play(Transform(sources[0],a),Transform(sources[1],b),run_time=.8)
                self.remove(*sources[0].get_family(),*sources[1].get_family());self.add(a,b)
            elif transition=='reverse_copy':
                copies=[sources[0].copy().move_to(a),sources[1].copy().move_to(b)]
                self.play(TransformFromCopy(sources[0],copies[0]),TransformFromCopy(sources[1],copies[1]),run_time=.75)
                self.hold(prefix+'_copied')
                self.play(copies[0].animate.shift(DOWN*1.20),run_time=.35)
                self.play(copies[0].animate.set_x(b.get_x()),copies[1].animate.move_to(a),run_time=.65)
                self.play(copies[0].animate.move_to(b),run_time=.35)
                self.remove(*copies[0].get_family(),*copies[1].get_family());self.add(a,b);self.hold(prefix+'_reversed')
            else:self.play(TransformFromCopy(sources[0],a),TransformFromCopy(sources[1],b),run_time=.75)
            self.show(expression[2],*early)
        else:self.show(a,b,expression[2],*early)
        self.play(Create(c.brackets),run_time=.3)
        guide=None
        for i in range(c.nrows):
            for j in range(c.ncols):
                target=VGroup(self.operation_box(a,i,WARM),self.operation_box(b,j,ACCENT,column=True),self.box(c.cell(i,j),COEFFICIENT,buff=.06))
                if guide is None:guide=target;self.play(Create(guide),run_time=.22)
                else:self.play(Transform(guide,target),run_time=.22)
                tokens=[]
                for k in range(a.ncols):
                    if k:tokens.append('+')
                    tokens.extend(['('+a.values[i][k]+')',r'\cdot','('+b.values[k][j]+')'])
                tokens.extend(['=',str(values[i][j])])
                calc=math_parts(*tokens,font_size=27).move_to([0,y_calc,0]);self.fit_width(calc,11.9)
                panel=self.calculation_panel(calc,min_width=7.3,color=ACCENT,padding=(.65,.55))
                panel.is_product_calculation_panel=True
                anim=[Create(panel)];idx=0
                for k in range(a.ncols):
                    if k:anim.append(FadeIn(calc[idx]));idx+=1
                    anim.extend([TransformFromCopy(a.cell(i,k),calc[idx]),FadeIn(calc[idx+1]),TransformFromCopy(b.cell(k,j),calc[idx+2])]);idx+=3
                self.play(*anim,run_time=.5);self.show(calc[-2:],time=.2)
                self.play(TransformFromCopy(calc[-1],c.cell(i,j)),run_time=.45)
                if cellwise:self.hold(prefix+f'_cell_{i+1}{j+1}')
                self.play(FadeOut(calc),FadeOut(panel),run_time=.18)
            if not cellwise:self.hold(prefix+f'_row_{i+1}')
        self.play(FadeOut(guide),run_time=.2)
        self.remove(*expression.get_family());self.add(expression)
        return expression,c

    def reduction_run(self,*args,**kwargs):
        self.explain_application_operations=False
        self.inverse_application_no_notes=bool(kwargs.get('application'))
        try:return super().reduction_run(*args,**kwargs)
        finally:self.explain_application_operations=False

    def extract_inverse(self,m,prefix,keep=()):
        self.clean(keep=(self.header,self.heading,m,*keep))
        self.play(m.animate.move_to([-3.2,-.8,0]),run_time=.65)
        right=self.box(m.block(1),WARM,buff=.12)
        self.play(Create(right),run_time=.3);self.hold(prefix+'_inverse_block')
        vals=[row[m.nrows:] for row in m.values]
        result=matrix(vals,size=37,h_buff=.38,v_buff=.30).move_to([3.25,-.8,0]);self.fit_width(result,4.8)
        self.play(Create(result.brackets),run_time=.3)
        for r in range(m.nrows):
            self.play(*[TransformFromCopy(m.cell(r,m.nrows+c),result.cell(r,c)) for c in range(m.nrows)],run_time=.55)
        self.remove(*result.get_family());self.add(result)
        cap=self.reveal_matrix_tag(result,r'A^{-1}',size=31,style='inline')
        unit=VGroup(cap,result);self.remove(*unit.get_family());self.add(unit)
        result.answer_unit=unit
        self.tracked_layout_units.append((prefix+'_inverse_unit',unit))
        box=self.result_box(unit);self.play(Create(box),run_time=.3);self.hold(prefix+'_inverse')
        return result
