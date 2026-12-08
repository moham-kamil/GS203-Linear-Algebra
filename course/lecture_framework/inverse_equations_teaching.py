"""Opt-in teaching choreography for matrix equations; previous lectures unchanged."""
from manim import *
from .visual_system import math,math_parts,ACCENT,WARM,COEFFICIENT
from .matrix_components import matrix
from .inverse_teaching import inverse_augmented_matrix

class InverseEquationTeachingMixin:
    def detach(self,mob):
        """Retain an actual child before clearing its former product/group."""
        for root in list(self.mobjects):
            if root is mob:return mob
            for parent in list(root.get_family()):
                if any(mob is child for child in parent.submobjects):
                    parent.remove(mob);self.add(mob);return mob
        self.add(mob);return mob

    def reframe(self,*keep):
        rule=getattr(self,'persistent_inverse_rule',None)
        if rule is not None and all(rule is not x for x in keep):keep=(*keep,rule)
        for mob in keep:self.detach(mob)
        self.clean(keep=(self.header,self.heading,*keep))

    def unit(self,*objects):
        for m in objects:self.detach(m)
        g=VGroup(*objects);self.remove(*g.get_family());self.add(g);return g

    def equation_isolation(self,kind,prefix,*,original=None,application=False,keep=(),unknown='X',ys=None):
        specs={
          'left':(['A','X','=','B'],[r'A^{-1}','A','X','=',r'A^{-1}','B'],[(0,1)],['I','X','=',r'A^{-1}','B'],[(0,1),(1,2),(2,3),(3,5)],[(0,2),(1,3),(2,4)],[(3,4),(4,5)],[r'X','=',r'A^{-1}','B']),
          'right':(['X','A','=','B'],['X','A',r'A^{-1}','=','B',r'A^{-1}'],[(1,2)],['X','I','=','B',r'A^{-1}'],[(0,0),(1,1),(2,3),(3,4)],[(0,0),(2,3),(3,4)],[(4,4),(5,5)],['X','=','B',r'A^{-1}']),
          'both':(['A','X','B','=','C'],[r'A^{-1}','A','X','B',r'B^{-1}','=',r'A^{-1}','C',r'B^{-1}'],[(0,1),(3,4)],['I','X','I','=',r'A^{-1}','C',r'B^{-1}'],[(0,1),(1,2),(2,3),(3,5),(4,7)],[(1,2),(3,5),(4,6),(5,7),(6,8)],[],['X','=',r'A^{-1}','C',r'B^{-1}']),
          'transpose':([r'A^T','X','B','=','E'],[r'(A^T)^{-1}',r'A^T','X','B',r'B^{-1}','=',r'(A^T)^{-1}','E',r'B^{-1}'],[(0,1),(3,4)],['I','X','I','=',r'(A^T)^{-1}','E',r'B^{-1}'],[(0,1),(1,2),(2,3),(3,5),(4,7)],[(1,2),(3,5),(4,6),(5,7),(6,8)],[],['X','=',r'(A^T)^{-1}','E',r'B^{-1}'])}
        initial,expanded,pairs,simple,copy_map,unused,unused2,final=specs[kind]
        if unknown!='X':
            initial,expanded,simple,final=([unknown if t=='X' else t for t in row] for row in (initial,expanded,simple,final))
        ys=ys or ((.65,-.35,-1.45,-2.55) if application else (.05,-1.0,-2.05,-3.02))
        size=37 if kind in ('both','transpose') else 40
        old=original if original is not None else math_parts(*initial,font_size=size)
        if original is None:self.show(old.move_to([0,ys[0],0]))
        else:self.play(old.animate.move_to([0,ys[0],0]),run_time=.55)
        self.hold(prefix+'_given')
        row=math_parts(*expanded,font_size=size).move_to([0,ys[1],0]);self.fit_width(row,12)
        copied={j for i,j in copy_map}
        anim=[TransformFromCopy(old[i],row[j]) for i,j in copy_map]
        for j in range(len(row)):
            if j not in copied:row[j].set_color(COEFFICIENT);anim.append(FadeIn(row[j]))
        self.play(*anim,run_time=.8);self.hold(prefix+'_multiply_correct_side')
        self.play(*[row[j].animate.set_color(WHITE) for j in range(len(row)) if j not in copied],run_time=.2)
        reduced=math_parts(*simple,font_size=size).move_to([0,ys[2],0]);self.fit_width(reduced,12)
        if kind=='left':remaining=[(2,1),(3,2),(4,3),(5,4)];ids=[0]
        elif kind=='right':remaining=[(0,0),(3,2),(4,3),(5,4)];ids=[1]
        else:remaining=[(2,1),(5,3),(6,4),(7,5),(8,6)];ids=[0,2]
        for k,(pair,dest) in enumerate(zip(pairs,ids)):
            selection=VGroup(*[row[i] for i in pair]);guide=self.box(selection,ACCENT if k==0 else WARM,buff=.08)
            self.play(Create(guide),run_time=.25);self.hold(prefix+f'_adjacent_pair_{k+1}')
            copied_pair=selection.copy().move_to(reduced[dest])
            self.play(TransformFromCopy(selection,copied_pair),run_time=.5)
            self.play(ReplacementTransform(copied_pair,reduced[dest]),*([TransformFromCopy(row[i],reduced[j]) for i,j in remaining] if k==len(pairs)-1 else []),run_time=.6)
            self.hold(prefix+f'_identity_{k+1}');self.play(FadeOut(guide),run_time=.2)
        result=math_parts(*final,font_size=size).move_to([0,ys[3],0]);self.fit_width(result,12)
        source_indices=([1,2,3,4] if kind=='left' else [0,2,3,4] if kind=='right' else [1,3,4,5,6])
        self.play(*[TransformFromCopy(reduced[i],result[j]) for j,i in enumerate(source_indices)],run_time=.7)
        frame=self.box(result);self.play(Create(frame),run_time=.3);self.hold(prefix+'_result')
        return result,frame

    def named_answer(self,m,name,prefix):
        self.detach(m);cap=self.reveal_matrix_tag(m,name,size=31,style='inline')
        unit=self.unit(cap,m);frame=self.box(unit);self.play(Create(frame),run_time=.3);self.hold(prefix)
        return unit,frame

    def derive_application_inverse(self,given,name,operations,prefix,solution):
        rule=getattr(self,'persistent_inverse_rule',None)
        retained=tuple(x for x in (solution,rule) if x is not None)
        self.reframe(*retained,given)
        self.play(given.animate.move_to([-3.7,-.65,0]),run_time=.65)
        n=given.nrows;values=[row+[str(int(i==j)) for j in range(n)] for i,row in enumerate(given.values)]
        prepared=inverse_augmented_matrix(values,size=33,h_buff=.3,v_buff=.25).move_to([3.1,-.65,0])
        self.play(Create(prepared.brackets),TransformFromCopy(given.entries,prepared.block(0)),run_time=.8)
        self.show(prepared.block(1));self.remove(*prepared.get_family());self.add(prepared);self.hold(prefix+'_augmented')
        self.reframe(*retained,prepared)
        result,states,_=self.reduction_run(values,operations,prefix,keep=retained,application=True,prepared_matrix=prepared,
          groups=[1]*len(operations),initial_name=r'['+name+r'\mid I_2]',result_name=r'[I_2\mid ('+name+r')^{-1}]')
        self.inverse_caption_override='('+name+r')^{-1}' if '^' in name else name+r'^{-1}'
        try:answer=self.extract_inverse(result,prefix,keep=retained)
        finally:self.inverse_caption_override=None
        return answer,answer.answer_unit

    def matrix_tag(self,m,name,*args,**kwargs):
        if name==r'A^{-1}' and getattr(self,'inverse_caption_override',None):name=self.inverse_caption_override
        return super().matrix_tag(m,name,*args,**kwargs)
