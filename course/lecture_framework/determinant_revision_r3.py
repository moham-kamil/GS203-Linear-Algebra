"""Opt-in R3: sliding selections, progressive minors and attached determinant factors."""
from pathlib import Path
from fractions import Fraction
import json
from manim import *
from .determinant_revision import DeterminantRevisionBase
from .determinant_teaching import determinant,det_tex
from .visual_system import ar,math,math_parts,ACCENT,WARM,COEFFICIENT
from .reduction import fraction_tex,row_operation_states
from .elementary_operations import numeric_fraction

class DeterminantRevisionR3Base(DeterminantRevisionBase):
    def hold(self,stage):
        super().hold(stage)
        if not self.qa_dir:return
        family={id(x):x for root in self.mobjects for x in root.get_family()}
        records=[]
        for m in family.values():
            if not hasattr(m,'det_prefactor') or id(m.det_prefactor) not in family:continue
            factor=m.det_prefactor;records.append({'value':str(m.det_factor_value),'factor_bounds':[float(factor.get_left()[0]),float(factor.get_right()[0]),float(factor.get_bottom()[1]),float(factor.get_top()[1])],'matrix_left':float(m.brackets.get_left()[0]),'gap':float(m.brackets.get_left()[0]-factor.get_right()[0])})
        a=getattr(self,'attached_factor_audit',[]);a.append({'stage':stage,'factors':records});self.attached_factor_audit=a
        (Path(self.qa_dir)/'attached_factor_audit.json').write_text(json.dumps(a,indent=2))

    def bilingual_title_lines(self,arabic,english,size=50):
        a,e=super().bilingual_title_lines(arabic,english,size)
        e.scale(.86);e.align_to(a,DOWN)
        self.intro_title_heights=[a.height*.85,e.height*.85]
        return a,e

    def end_selection(self,animate=True):
        selection=getattr(self,'cofactor_selection',None)
        if selection:
            boxes=[selection['row_box'],selection['col_box']]
            visible=[b for b in boxes if any(b is x for root in self.mobjects for x in root.get_family())]
            if visible and animate:self.play(*[FadeOut(b) for b in visible],run_time=.2)
            else:self.remove(*boxes)
        self.cofactor_selection=None

    def begin_selection(self,d,axis,index,prefix,pattern=True):
        self.end_selection()
        r=index if axis=='row' else 0;c=0 if axis=='row' else index
        rb=self.operation_box(d,r,WARM);cb=self.operation_box(d,c,COEFFICIENT,column=True)
        self.play(Create(rb),Create(cb),run_time=.3)
        self.cofactor_selection={'d':d,'row_box':rb,'col_box':cb,'row':r,'column':c,'axis':axis,'index':index}
        if pattern:
            coords=[(index,j) for j in range(d.ncols)] if axis=='row' else [(i,index) for i in range(d.nrows)]
            originals=[d.cell(i,j).copy() for i,j in coords]
            self.play(*[Transform(d.cell(i,j),math('+' if (i+j)%2==0 else '-',32,COEFFICIENT).move_to(d.cell(i,j))) for i,j in coords],run_time=.5)
            self.hold(prefix+'_sign_pattern')
            self.play(*[Transform(d.cell(i,j),o) for (i,j),o in zip(coords,originals)],run_time=.45)
        return self.cofactor_selection

    def minor_copy(self,d,r,c,prefix,*,center=(3.1,-.45,0)):
        state=getattr(self,'cofactor_selection',None)
        visible=state and any(state['row_box'] is x for root in self.mobjects for x in root.get_family())
        if not visible or state['d'] is not d:state=self.begin_selection(d,'row',r,prefix)
        moves=[]
        if r!=state['row']:moves.append(Transform(state['row_box'],self.operation_box(d,r,WARM)))
        if c!=state['column']:moves.append(Transform(state['col_box'],self.operation_box(d,c,COEFFICIENT,column=True)))
        if moves:self.play(*moves,run_time=.55)
        state.update(row=r,column=c)
        chosen=self.box(d.cell(r,c),ACCENT,buff=.06);self.play(Create(chosen),run_time=.2);self.hold(prefix+'_selected')
        values=[[d.values[i][j] for j in range(d.ncols) if j!=c] for i in range(d.nrows) if i!=r]
        m=determinant(values,size=36,h_buff=.38,v_buff=.30).move_to(center)
        name=math(rf'C_{{{r+1}{c+1}}}=',29).next_to(m,LEFT,buff=.65);sign=math('+' if (r+c)%2==0 else '-',34,COEFFICIENT).next_to(m,LEFT,buff=.22)
        original=d.cell(r,c).copy();self.play(Transform(d.cell(r,c),math('+' if (r+c)%2==0 else '-',34,COEFFICIENT).move_to(original)),run_time=.35);self.hold(prefix+'_position_sign')
        self.play(Create(m.brackets),FadeIn(name),TransformFromCopy(d.cell(r,c),sign),run_time=.5)
        sources=[d.cell(i,j) for i in range(d.nrows) if i!=r for j in range(d.ncols) if j!=c]
        self.play(*[TransformFromCopy(a,b) for a,b in zip(sources,m.entries)],run_time=.65);self.play(Transform(d.cell(r,c),original),run_time=.2)
        self.remove(*m.get_family());self.add(m);self.hold(prefix+'_minor')
        if self.qa_dir:
            records=getattr(self,'sign_flow_audit',[]);records.append({'prefix':prefix,'row':r,'column':c,'coefficient':d.values[r][c],'sign':'+' if (r+c)%2==0 else '-','minor':values,'row_box_id':id(state['row_box']),'col_box_id':id(state['col_box'])});self.sign_flow_audit=records
            (Path(self.qa_dir)/'sign_flow_audit.json').write_text(json.dumps(records,indent=2))
        return m,VGroup(name,sign,m),VGroup(chosen)

    def progressive_line(self,parts,stage,*,y=-2.35,size=33):
        row=math_parts(*parts,font_size=size);self.fit_width(row,12);row.move_to([0,y,0]);self.show(row);self.hold(stage)
        return row,list(parts)

    def replace_line_part(self,row,parts,index,tex,stage,*,size=33):
        newparts=list(parts);newparts[index]=tex
        target=math_parts(*newparts,font_size=size);self.fit_width(target,12);target.move_to(row)
        pristine=target.copy();animations=[]
        for i in range(len(parts)):
            if i==index:animations.append(ReplacementTransform(row[i],target[i]))
            else:animations.append(row[i].animate.move_to(target[i]))
        self.play(*animations,run_time=.55)
        self.remove(*row.get_family(),*target.get_family());self.add(pristine);self.hold(stage)
        return pristine,newparts

    def expansion(self,values,axis,index,prefix,*,keep=(),numeric=False,center=(-3.8,-.45,0),result=None,arithmetic_tex=None,answer_tex=None,given=None):
        d=given or determinant(values,size=37,h_buff=.36,v_buff=.30).move_to(center)
        if given is None:self.show(d)
        else:self.play(d.animate.move_to(center),run_time=.4)
        self.begin_selection(d,axis,index,prefix);self.hold(prefix+'_given')
        coords=[(index,j) for j in range(d.ncols)] if axis=='row' else [(i,index) for i in range(d.nrows)]
        terms=[];expanded=[];minors=[]
        for k,(r,c) in enumerate(coords):
            v=str(values[r][c]);sub=[[values[i][j] for j in range(d.ncols) if j!=c] for i in range(d.nrows) if i!=r]
            sign='' if k==0 and (r+c)%2==0 else '+' if (r+c)%2==0 else '-'
            coef=v if not numeric else '('+v+')'
            terms.append(sign+coef+det_tex(sub) if v!='0' else '+0');minors.append(sub)
            expanded.append(sign+coef+'('+str(sub[0][0])+str(sub[1][1])+'-'+str(sub[0][1])+str(sub[1][0])+')' if not numeric else sign+coef+'('+''.join([])+')')
        expression=math_parts(r'\det(A)=',*terms,font_size=30);self.fit_width(expression,12);expression.move_to([0,-2.35,0]);self.show(expression[0])
        for k,(r,c) in enumerate(coords):
            if str(values[r][c])=='0':self.show(expression[k+1]);self.hold(prefix+f'_zero_term_{k+1}');continue
            minor,unit,guide=self.minor_copy(d,r,c,prefix+f'_cofactor_{k+1}')
            diagonal=self.diagonal_guides(minor) if minor.nrows==2 else VGroup()
            temp=expression[k+1].copy();self.play(TransformFromCopy(VGroup(d.cell(r,c),unit),temp),run_time=.55);self.remove(*temp.get_family());self.add(expression[k+1]);self.hold(prefix+f'_term_{k+1}')
            self.play(FadeOut(unit),FadeOut(guide),FadeOut(diagonal),run_time=.2)
        self.end_selection()
        self.remove(*expression.get_family());self.add(expression)
        current=[r'\det(A)=',*terms]
        for k,(r,c) in enumerate(coords):
            if str(values[r][c])=='0':continue
            sub=minors[k];sgn='' if k==0 and (r+c)%2==0 else '+' if (r+c)%2==0 else '-';v=str(values[r][c])
            if numeric:
                product='('+sub[0][0]+')('+sub[1][1]+')-('+sub[0][1]+')('+sub[1][0]+')'
                tex=sgn+'('+v+')('+product+')'
            else:tex=expanded[k]
            expression,current=self.replace_line_part(expression,current,k+1,tex,prefix+f'_minor_{k+1}_expanded',size=30)
            if numeric:
                val=Fraction(sub[0][0])*Fraction(sub[1][1])-Fraction(sub[0][1])*Fraction(sub[1][0])
                expression,current=self.replace_line_part(expression,current,k+1,sgn+'('+v+')('+fraction_tex(val)+')',prefix+f'_minor_{k+1}_value',size=30)
        if numeric:
            for k,(r,c) in enumerate(coords):
                if str(values[r][c])=='0':continue
                sub=minors[k];val=(-1)**(r+c)*Fraction(values[r][c])*(Fraction(sub[0][0])*Fraction(sub[1][1])-Fraction(sub[0][1])*Fraction(sub[1][0]))
                term=('+' if k>0 and val>=0 else '')+fraction_tex(val)
                expression,current=self.replace_line_part(expression,current,k+1,term,prefix+f'_product_{k+1}',size=30)
            self.hold(prefix+'_arithmetic')
            total=sum((-1)**(r+c)*Fraction(values[r][c])*(Fraction(minors[k][0][0])*Fraction(minors[k][1][1])-Fraction(minors[k][0][1])*Fraction(minors[k][1][0])) for k,(r,c) in enumerate(coords))
            final=self.formula_line(answer_tex or r'\det(A)='+fraction_tex(total),-2.35,35)
            self.play(ReplacementTransform(expression,final),run_time=.5);self.play(Create(self.box(final)),run_time=.3);self.hold(prefix+'_answer')
        else:self.play(Create(self.box(expression)),run_time=.3);self.hold(prefix+'_formula')
        return d,expression

    def staged_small_result(self,small,prefix,parts,expanded,value,answer,*,y=-2.35):
        self.diagonal_guides(small)
        row,current=self.progressive_line(parts,prefix+'_determinant',y=y)
        row,current=self.replace_line_part(row,current,len(current)-1,expanded,prefix+'_expanded')
        row,current=self.replace_line_part(row,current,len(current)-1,value,prefix+'_value')
        result=self.formula_line(answer,y,35);self.play(ReplacementTransform(row,result),run_time=.5);self.play(Create(self.box(result)),run_time=.3);self.hold(prefix+'_answer')
        return result

    def attach_det_factor(self,m,value,*,gap=.95):
        label=math(fraction_tex(Fraction(value))+r'\cdot',29,COEFFICIENT)
        m.det_factor_value=Fraction(value);m.det_prefactor_gap=gap;m.det_prefactor=label
        label.add_updater(lambda l:l.next_to(m.brackets,LEFT,buff=m.det_prefactor_gap));label.update();self.add(label)
        return label

    def reframe(self,*keep):
        extra=[]
        for m in keep:
            if hasattr(m,'det_prefactor'):
                m.det_prefactor_gap=.25;extra.append(m.det_prefactor)
        return super().reframe(*keep,*extra)

    def copy_and_operate(self,source,final,op,prefix,*args,**kwargs):
        if hasattr(final,'det_prefactor') and kwargs.get('show_arrow',True):
            left=source.brackets.get_right()[0]+.28
            right=final.get_x()-max(source.width,final.width)/2-1.85
            arrow=self.operation_arrow(op[0],left,right,source.get_y())
            self.latest_operation_arrow=arrow;self.show(arrow,time=.3)
            kwargs.update(show_arrow=False,active_arrow=arrow)
        return super().copy_and_operate(source,final,op,prefix,*args,**kwargs)

    def determinant_operations(self,values,operations,prefix,*,keep=(),groups=None,goal='triangular',prepared_matrix=None):
        states,ops=row_operation_states(values,operations);groups=groups or [1]*len(ops)
        mats=[determinant(v,size=35,h_buff=.38,v_buff=.30) for v in states]
        scale=min(1,2.25/max(m.height for m in mats))
        for m in mats:m.scale(scale)
        left,right=-2.85,3.65;y=-.75
        current=mats[0].move_to([left,y,0]);indices=self.operation_indices(current,size=21)
        if prepared_matrix is not None:
            self.play(Transform(prepared_matrix,current),run_time=.6);self.remove(*prepared_matrix.get_family());self.add(current)
        else:self.show(current)
        self.show(indices);self.attach_det_factor(current,1);self.hold(prefix+'_start')
        correction=Fraction(1);audit=[];start=0;self.det_goal=goal
        for group,count in enumerate(groups,1):
            original=current;original_indices=indices;source_factor=current.det_prefactor
            target_left=right-max(m.width for m in mats)/2
            arrows=VGroup(*[self.operation_arrow(ops[n][0],original.brackets.get_right()[0]+.28,target_left-1.85,y+(count-1)/2*.72-(n-start)*.72) for n in range(start,start+count)])
            self.show(arrows,time=.3);work=current;work_indices=None;result=None
            for n in range(start,start+count):
                final=mats[n+1].move_to([right,y,0]);op=ops[n]
                if n>start and hasattr(work,'det_prefactor'):self.remove(work.det_prefactor)
                target_factor=self.attach_det_factor(final,correction)
                result,guides=self.copy_and_operate(work,final,op,prefix+f'_step_{n+1}',ghost_y=-3.15,show_arrow=False,active_arrow=arrows[n-start],copy_source=n==start,work_indices=work_indices)
                if op[1]=='swap':correction*=-1
                elif op[1]=='scale':
                    from .elementary_operations import operation_factor
                    correction/=Fraction(operation_factor(op[0],op[1]))
                result.det_factor_value=correction
                new_factor=math(fraction_tex(correction)+r'\cdot',29,COEFFICIENT).next_to(result.brackets,LEFT,buff=.95)
                self.play(Transform(target_factor,new_factor),run_time=.25)
                self.play(FadeOut(guides),run_time=.2);work=result;work_indices=self.latest_result_indices
                audit.append({'operation':op[0],'correction_factor':str(correction),'values':result.values})
                self.hold(prefix+f'_result_{n+1}')
            start+=count
            if start<len(ops):
                self.play(FadeOut(original),FadeOut(original_indices),FadeOut(source_factor),FadeOut(arrows),run_time=.3)
                target=work.copy().move_to([left,y,0]);target_indices=self.operation_indices(target,size=21)
                self.play(work.animate.move_to(target),Transform(work_indices,target_indices),run_time=.6);current=work;indices=work_indices
            else:
                self.play(FadeOut(arrows),run_time=.2);self.verify_form(result,False,prefix+'_verify_'+str(start));self.hold(prefix+'_checkpoint_'+str(start))
        if self.qa_dir:(Path(self.qa_dir)/(prefix+'_operations.json')).write_text(json.dumps(audit,indent=2))
        return result,correction,result.det_prefactor

    def sarrus(self,values,prefix,*,numeric=False,keep=(),center=(-2.8,-.10,0),result=None,given=None,reason=None):
        d=determinant(values,size=38,h_buff=.40,v_buff=.36);step=d.col(1).get_x()-d.col(0).get_x()
        duplicates=[d.col(k).copy().shift(RIGHT*3*step) for k in (0,1)]
        diagram=VGroup(d,*duplicates).move_to(center)
        cells=[[d.cell(r,c) if c<3 else duplicates[c-3][r] for c in range(5)] for r in range(3)]
        if given is None:self.show(d)
        else:
            self.play(TransformFromCopy(given,d),run_time=.6);self.play(FadeOut(given),run_time=.2)
        self.play(*[TransformFromCopy(d.col(k),duplicates[k]) for k in (0,1)],run_time=.65);self.hold(prefix+'_repeated_columns')
        pi=[[(r,c+r) for r in range(3)] for c in range(3)];ni=[[(r,c-r) for r in range(3)] for c in range(2,5)]
        def value(ix):
            total=Fraction(1)
            for r,c in ix:total*=numeric_fraction(values[r][c%3])
            return total
        def symbolic(ix):return ''.join(str(values[r][c%3]) for r,c in ix)
        positive=[fraction_tex(value(ix)) if numeric else symbolic(ix) for ix in pi];negative=[fraction_tex(value(ix)) if numeric else symbolic(ix) for ix in ni]
        if numeric:
            computed=sum(value(ix) for ix in pi)-sum(value(ix) for ix in ni)
            if result is not None:assert computed==numeric_fraction(result)
        pos=math_parts(positive[0],'+',positive[1],'+',positive[2],font_size=32).move_to([3.1,-.5,0]);neg=math_parts(negative[0],'+',negative[1],'+',negative[2],font_size=32).move_to([3.1,-1.55,0])
        self.fit_width(pos,5.4);self.fit_width(neg,5.4)
        labels=[ar('مجموع الأقطار الرئيسية',24,ACCENT).move_to([3.1,.1,0]),ar('مجموع الأقطار الفرعية',24,WARM).move_to([3.1,-.95,0])]
        for indices_list,target,color,label,terms,kind in [(pi,pos,ACCENT,labels[0],positive,'positive'),(ni,neg,WARM,labels[1],negative,'negative')]:
            self.show(label);guides=VGroup()
            for k,ix in enumerate(indices_list):
                chosen=VGroup(*[cells[r][c] for r,c in ix]);g=Line(chosen[0].get_center(),chosen[-1].get_center(),color=color,stroke_width=3,stroke_opacity=.65).set_z_index(-1);self.play(Create(g),run_time=.25);guides.add(g)
                if numeric:
                    product=''.join('('+str(values[r][c%3])+')' for r,c in ix)
                    calc=self.formula_line(product+'='+terms[k],-3.05,31);panel=self.calculation_panel(calc,min_width=6.4)
                    self.show(panel,time=.2);self.play(TransformFromCopy(chosen,calc),run_time=.55)
                    self.play(TransformFromCopy(calc,target[2*k]),*([FadeIn(target[2*k-1])] if k else []),run_time=.4);self.hold(prefix+f'_{kind}_{k+1}');self.play(FadeOut(calc),FadeOut(panel),run_time=.2)
                else:
                    self.play(TransformFromCopy(chosen,target[2*k]),*([FadeIn(target[2*k-1])] if k else []),run_time=.6);self.hold(prefix+f'_{kind}_{k+1}')
            self.play(FadeOut(guides),run_time=.2)
        tex=r'\det(A)=('+ '+'.join(positive)+')-('+ '+'.join(negative)+')'
        if numeric:tex+='='+fraction_tex(computed)
        if reason:tex+=r'\quad('+reason+')'
        f=self.formula_line(tex,-3.1,33);self.play(TransformFromCopy(VGroup(pos,neg),f),run_time=.65);self.play(Create(self.box(f)),run_time=.3);self.hold(prefix+'_result')
        return diagram,f

    def extract_row_factor(self,d,row,values,factor,prefix,*,factor_label=None,cumulative=None):
        if not prefix.startswith('E04_2_factor_'):return super().extract_row_factor(d,row,values,factor,prefix,factor_label=factor_label,cumulative=cumulative)
        if row==0:
            slots=VGroup(*[math(t,34,COEFFICIENT) for t in ['(3)','(-1)','(4)']]).arrange(RIGHT,buff=.08).next_to(d,LEFT,buff=.28)
            self.example4_slots=list(slots)
        slots=self.example4_slots
        target=determinant(values,size=35,h_buff=.38,v_buff=.30)
        for i in range(d.nrows):
            for j in range(d.ncols):target.cell(i,j).move_to(d.cell(i,j))
        target.remove(target.brackets);target.brackets=d.brackets.copy();target.add(target.brackets)
        guide=self.operation_box(d,row,ACCENT);self.play(Create(guide),run_time=.25)
        flying=[slots[row].copy() for _ in range(d.ncols)]
        self.play(*[TransformFromCopy(d.cell(row,j)[0][0],flying[j]) for j in range(d.ncols)],run_time=.6)
        self.remove(*flying);self.add(slots[row]);self.play(ReplacementTransform(d,target),run_time=.55);self.hold(prefix)
        self.play(FadeOut(guide),run_time=.2)
        if self.qa_dir:
            records=getattr(self,'factor_slot_audit',[]);records.append({'stage':prefix,'slot':row,'center':slots[row].get_center().tolist(),'planned_centers':[x.get_center().tolist() for x in slots]});self.factor_slot_audit=records
            (Path(self.qa_dir)/'factor_slot_audit.json').write_text(json.dumps(records,indent=2))
        return target,VGroup(*slots[:row+1])
