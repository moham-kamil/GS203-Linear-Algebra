"""Opt-in manual-work pages, matching the approved 4-2 R3 choreography."""
from manim import *
from .visual_system import ar,math,ACCENT,COEFFICIENT,WEIGHT_BOLD
from .solution_sets import SolutionSetTeachingMixin

class ManualBoardMixin:
    inline_question=SolutionSetTeachingMixin.inline_question

    def board_intro(self,label='تمارين متنوعة'):
        self.active_definition=None;self.clean(keep=(self.header,))
        self.play(self.header.animate.shift(UP*.42).set_opacity(0),run_time=.35)
        title=ar(label,46,WHITE,WEIGHT_BOLD).move_to([0,.2,0]);self.show(title)
        target=ar(label,32,ACCENT,WEIGHT_BOLD).to_edge(RIGHT,buff=.68).set_y(3.12)
        self.play(Transform(title,target),run_time=.6)
        self.heading=title;self.board_mode=True;self.board_prompt=None

    def restore_header(self):
        self.active_definition=None;self.clean(keep=(self.header,))
        if getattr(self,'board_mode',False):self.play(self.header.animate.shift(DOWN*.42).set_opacity(1),run_time=.4)
        self.board_mode=False;self.heading=None;self.board_prompt=None

    def question_line(self,segments,size=27,math_size=31):
        if isinstance(segments,str):segments=[('a',segments)]
        q=self.inline_question(segments,size,math_size,width=12.05)
        return q.next_to(self.heading,DOWN,buff=.26).align_to(self.heading,RIGHT)

    def manual_question(self,title,segments,stage,content,*,continuation=False,simultaneous=False):
        if continuation:
            self.clean(keep=(self.header,self.heading,self.board_prompt));q=self.board_prompt
        else:
            self.page(title,related=True);q=self.question_line(segments);self.board_prompt=q
            if not simultaneous:self.show(q)
        objects=content(q)
        if not isinstance(objects,(tuple,list)):objects=[objects]
        self.show(*([q] if simultaneous else []),*objects,time=.65)
        self.hold(stage)
        return q,objects

    def under_question(self,q,*objects,left=True,buff=.30):
        row=VGroup(*objects).arrange(RIGHT,buff=.25);self.fit_width(row,12.0)
        row.next_to(q,DOWN,buff=buff)
        return row.to_edge(LEFT,buff=.72) if left else row.set_x(0)
