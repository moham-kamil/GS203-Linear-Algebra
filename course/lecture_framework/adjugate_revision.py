"""Opt-in applications revision: approved determinant R3 choreography and adjugates."""
from fractions import Fraction
from pathlib import Path
import json
from manim import *
from .determinant_revision_r3 import DeterminantRevisionR3Base
from .adjugate_teaching import AdjugateTeachingLectureBase,cofactors,exact_det
from .determinant_teaching import determinant,det_tex
from .matrix_components import matrix
from .visual_system import math,math_parts,ar,ACCENT,COEFFICIENT,MUTED
from .reduction import fraction_tex
from .adjugate_title_motion import merged_title_intro

class AdjugateRevisionBase(DeterminantRevisionR3Base,AdjugateTeachingLectureBase):
    def copy_pristine(self,source,target):
        pristine=target.copy();self.play(TransformFromCopy(source,target),run_time=.6)
        self.remove(*target.get_family());self.add(pristine);return pristine

    def hold(self,stage):
        super().hold(stage)
        if not self.qa_dir:return
        bank=getattr(self,'cramer_bank',[])
        family={id(x) for root in self.mobjects for x in root.get_family()}
        if bank:
            records=getattr(self,'cramer_bank_audit',[])
            records.append({'stage':stage,'values':[list(x.source_tex_strings) for x in bank],'centers':[x.get_center().tolist() for x in bank],'visible':[all(id(y) in family for y in x.family_members_with_points()) for x in bank]})
            self.cramer_bank_audit=records;(Path(self.qa_dir)/'cramer_bank_audit.json').write_text(json.dumps(records,indent=2))

    def formal_intro(self):
        return merged_title_intro(self)

    def cofactor_matrix(self,given,prefix,*,numeric=True,keep=()):
        n=given.nrows
        values=cofactors(given.values) if numeric else [[rf'C_{{{r+1}{c+1}}}' for c in range(n)] for r in range(n)]
        self.play(given.animate.move_to([-3.8,-.2,0]),run_time=.55)
        c=matrix(values,size=35,h_buff=.43,v_buff=.33).move_to([3.65,-.2,0]);name=math('C=',29).next_to(c,LEFT,buff=.2)
        self.show(name,c.brackets);self.begin_selection(given,'row',0,prefix,pattern=False)
        for r in range(n):
            for col in range(n):
                tag=prefix+f'_C{r+1}{col+1}'
                minor,unit,chosen=self.minor_copy(given,r,col,tag,center=(.7,-2.05,0))
                if numeric:
                    diagonals=self.diagonal_guides(minor)
                    a,b=minor.values[0];d,e=minor.values[1]
                    parity='-' if (r+col)%2 else '+'
                    calculation,parts=self.progressive_line([rf'C_{{{r+1}{col+1}}}=',parity+'(('+str(a)+')('+str(e)+')-('+str(b)+')('+str(d)+'))'],tag+'_products',y=-3.15,size=28)
                    calculation,parts=self.replace_line_part(calculation,parts,1,values[r][col],tag+'_value',size=28)
                    self.play(TransformFromCopy(calculation[1],c.cell(r,col)),run_time=.5)
                else:
                    diagonals=VGroup();calculation=VGroup();self.play(TransformFromCopy(unit,c.cell(r,col)),run_time=.6)
                self.hold(tag+'_placed')
                self.play(FadeOut(unit),FadeOut(chosen),FadeOut(diagonals),FadeOut(calculation),run_time=.25)
        self.end_selection();self.remove(*c.get_family());self.add(c);self.hold(prefix+'_cofactors_complete')
        return c,name

    def evaluate_determinant(self,values,prefix,*,lhs=r'\det(A)',keep=(),given=None):
        """Detailed numeric 2×2/3×3 calculation using the shared sliding/sign APIs."""
        values=[[str(v) for v in row] for row in values]
        self.reframe(*keep,*((given,) if given is not None else ()))
        d=given if given is not None else determinant(values,size=37,h_buff=.4,v_buff=.32)
        if given is None:d.move_to([-3.8,-.35,0]);self.show(d)
        else:self.play(d.animate.move_to([-3.8,-.35,0]),run_time=.55)
        total=exact_det(values)
        if len(values)==2:
            self.diagonal_guides(d)
            a,b=values[0];c,e=values[1]
            row,parts=self.progressive_line([lhs+'=',f'({a})({e})-({b})({c})'],prefix+'_products',y=-2.4,size=34)
            row,parts=self.replace_line_part(row,parts,1,fraction_tex(total),prefix+'_value',size=34)
        else:
            self.begin_selection(d,'row',0,prefix);self.hold(prefix+'_given')
            terms=[];subs=[]
            for j in range(3):
                sub=[[values[r][c] for c in range(3) if c!=j] for r in (1,2)];subs.append(sub)
                terms.append(('' if j==0 else '+' if j%2==0 else '-')+'('+values[0][j]+')'+det_tex(sub) if Fraction(values[0][j]) else ('0' if j==0 else '+0'))
            row=math_parts(lhs+'=',*terms,font_size=30);self.fit_width(row,12);row.move_to([0,-2.4,0]);self.show(row[0])
            for j in range(3):
                if Fraction(values[0][j])==0:
                    state=self.cofactor_selection
                    if state['column']!=j:
                        self.play(Transform(state['col_box'],self.operation_box(d,j,COEFFICIENT,column=True)),run_time=.55);state['column']=j
                    self.show(row[j+1]);self.hold(prefix+f'_zero_{j+1}');continue
                minor,unit,chosen=self.minor_copy(d,0,j,prefix+f'_cofactor_{j+1}',center=(3.15,-.35,0))
                guides=self.diagonal_guides(minor)
                target=row[j+1].copy();self.play(TransformFromCopy(VGroup(d.cell(0,j),unit),target),run_time=.55);self.remove(*target.get_family());self.add(row[j+1]);self.hold(prefix+f'_term_{j+1}')
                self.play(FadeOut(unit),FadeOut(chosen),FadeOut(guides),run_time=.25)
            self.end_selection();self.remove(*row.get_family());self.add(row);parts=[lhs+'=',*terms]
            for j,sub in enumerate(subs):
                if Fraction(values[0][j])==0:continue
                sign='' if j==0 else '+' if j%2==0 else '-';coef='('+values[0][j]+')'
                a,b=sub[0];c,e=sub[1];product=f'({a})({e})-({b})({c})'
                row,parts=self.replace_line_part(row,parts,j+1,sign+coef+'('+product+')',prefix+f'_minor_{j+1}_expanded',size=30)
                row,parts=self.replace_line_part(row,parts,j+1,sign+coef+'('+fraction_tex(exact_det(sub))+')',prefix+f'_minor_{j+1}_value',size=30)
            for j,sub in enumerate(subs):
                if Fraction(values[0][j])==0:continue
                value=(-1)**j*Fraction(values[0][j])*exact_det(sub)
                row,parts=self.replace_line_part(row,parts,j+1,('+' if j>0 and value>=0 else '')+fraction_tex(value),prefix+f'_product_{j+1}',size=30)
            final=self.formula_line(lhs+'='+fraction_tex(total),-2.4,35);self.play(ReplacementTransform(row,final),run_time=.5);row=final
        self.play(Create(self.box(row)),run_time=.3);self.hold(prefix+'_calculation')
        return d,row,total

    def shortcut_adjugate(self,a,prefix,*,center=(3.4,-.25,0),size=42):
        target=matrix(a.values,size=size,h_buff=.5,v_buff=.4).move_to(center)
        self.play(TransformFromCopy(a,target),run_time=.65);self.hold(prefix+'_copy')
        self.play(Swap(target.cell(0,0),target.cell(1,1),path_arc=PI/2),run_time=.8)
        swapped=matrix([[a.values[1][1],a.values[0][1]],[a.values[1][0],a.values[0][0]]],size=size,h_buff=.5,v_buff=.4).move_to(center)
        self.remove(*target.get_family());self.add(swapped);target=swapped;self.hold(prefix+'_swap_diagonal')
        values=[[a.values[1][1],'-('+str(a.values[0][1])+')'],['-('+str(a.values[1][0])+')',a.values[0][0]]]
        numeric=all(str(v).lstrip('-').isdigit() for row in a.values for v in row)
        if numeric:values=[[a.values[1][1],str(-int(a.values[0][1]))],[str(-int(a.values[1][0])),a.values[0][0]]]
        else:values=[[a.values[1][1],'-'+str(a.values[0][1])],['-'+str(a.values[1][0]),a.values[0][0]]]
        final=matrix(values,size=size,h_buff=.5,v_buff=.4).move_to(target)
        self.play(Transform(target.cell(0,1),final.cell(0,1)),Transform(target.cell(1,0),final.cell(1,0)),run_time=.65)
        self.remove(*target.get_family());self.add(final)
        label=math(r'\operatorname{adj}(A)=',29).next_to(final,LEFT,buff=.2);self.show(label);self.hold(prefix+'_negate_off_diagonal')
        return final,label
