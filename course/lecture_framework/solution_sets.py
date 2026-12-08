"""Opt-in solution-set teaching helpers; previously recorded classes stay unchanged.

Count coefficient and augmented pivots separately before comparison. Parameter
constraints sit beside the final vector inside its box. Question matrices use
inline equality labels; teaching matrices keep the approved top braces.
"""
import json
from pathlib import Path
import numpy as np
from manim import *
from .visual_system import math,ar,ACCENT,WARM,DELETE
from .matrix_components import matrix

class SolutionSetTeachingMixin:
    def vector(self,entries,size=32):
        m=matrix([[v] for v in entries],size=size,h_buff=.25,v_buff=.16)
        label=math('X=',size).next_to(m,LEFT,buff=.2)
        group=VGroup(label,m);group.vec_matrix=m
        return group


    def copy_vector(self,answer,sources):
        m=answer.vec_matrix
        self.play(FadeIn(answer[0]),Create(m.brackets),run_time=.3)
        for i,source in enumerate(sources):self.play(TransformFromCopy(source,m.cell(i,0)),run_time=.5)
        if hasattr(answer,'domain'):self.show(answer.domain,time=.3)
        self.remove(*answer.get_family());self.add(answer)


    def solution_vector(self,entries,domain,size=30,center=(3.05,-2.6,0),width=5.7):
        answer=self.vector(entries,size)
        answer.domain=math(r',\quad '+domain,size-3).next_to(answer,RIGHT,buff=.12)
        answer.add(answer.domain);self.fit_width(answer,width);answer.move_to(center)
        return answer


    def mark_variables(self,m,headers,variables,pivots,prefix):
        for suffix,cols,color in [('basic',pivots,ACCENT),('free',[c for c in range(len(variables)) if c not in pivots],WARM)]:
            if not cols:continue
            guides=VGroup(*[self.box(m.col(c),color,buff=.07) for c in cols])
            self.play(Create(guides),*[headers[c].animate.set_color(color) for c in cols],run_time=.4)
            self.hold(prefix+'_'+suffix+'_columns');self.play(FadeOut(guides),run_time=.2)


    def rank_comparison(self,m,values,prefix,*,center=(3.0,-.35,0),size=29,compact=False):
        """Select each matrix region, count its pivots, then compare the ranks."""
        n=len(values[0])-1;labels=[];positions=[]
        for key,width,name,color,y in [('A',n,'A',ACCENT,center[1]+.9),('augmented',n+1,r'[A\mid B]',WARM,center[1])]:
            pivots=[(r,next(c for c in range(width) if str(row[c])!='0')) for r,row in enumerate(values) if any(str(q)!='0' for q in row[:width])]
            positions.append(pivots)
            region=VGroup(*[m.cell(r,c) for r in range(len(values)) for c in range(width)])
            outline=self.box(region,color,buff=.10);self.play(Create(outline),run_time=.3)
            counter=math(r'\#\,\text{pivots}=0',size).move_to([center[0],y,0]);self.show(counter,time=.25)
            markers=VGroup()
            for count,(r,c) in enumerate(pivots,1):
                marker=self.box(m.cell(r,c),color,buff=.08);markers.add(marker)
                new=math(r'\#\,\text{pivots}='+str(count),size).move_to(counter)
                self.play(Create(marker),Transform(counter,new),run_time=.30)
            final=math(r'\operatorname{rank}('+name+')='+str(len(pivots)),size).move_to(counter)
            self.play(Transform(counter,final),run_time=.45);labels.append(counter)
            self.hold(prefix+'_rank_'+key)
            self.play(FadeOut(markers),FadeOut(outline),run_time=.25)
        ra,rb=map(len,positions)
        comparison=(rf'\operatorname{{rank}}(A)={ra}<{rb}=\operatorname{{rank}}([A\mid B])' if ra!=rb else
            rf'\operatorname{{rank}}(A)=\operatorname{{rank}}([A\mid B])={ra}'+('<'+str(n) if ra<n else '=n'))
        result=math(comparison,size).move_to([center[0],center[1]-1.05,0]);self.fit_width(result,5.9)
        self.play(TransformFromCopy(VGroup(*labels),result),run_time=.65)
        box=self.box(result,DELETE if ra!=rb else ACCENT)
        self.play(Create(box),run_time=.3);self.hold(prefix+'_rank')
        if self.qa_dir:
            records=getattr(self,'rank_audit',[]);records.append({'prefix':prefix,'rank_A':ra,'rank_augmented':rb,'pivots_A':positions[0],'pivots_augmented':positions[1]})
            self.rank_audit=records;(Path(self.qa_dir)/'rank_audit.json').write_text(json.dumps(records,indent=2))
        if compact:
            target=np.array([3.1,.85,0]);delta=target-result.get_center()
            self.play(*[FadeOut(x) for x in labels],result.animate.shift(delta),box.animate.shift(delta),run_time=.5)
            return VGroup(result,box)
        return VGroup(*labels,result,box)


    def inline_question(self,segments,size=27,math_size=31,width=12.1):
        parts=[math(text,math_size) if kind=='m' else ar(text,size) for kind,text in segments]
        group=VGroup(*reversed(parts)).arrange(RIGHT,buff=.14)
        self.fit_width(group,width);return group


    def question_matrix(self,values,name,size=29,**kwargs):
        m=matrix(values,size=size,**kwargs)
        group=VGroup(math(name+'=',size).next_to(m,LEFT,buff=.18),m)
        group.is_question_matrix=True;group.question_matrix_name=name
        return group

