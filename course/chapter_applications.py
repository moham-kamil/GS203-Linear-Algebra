"""One-page applications: centered countdown, clear retained steps, brief arithmetic."""
from manim import *
from lecture_framework import (ar, math, matrix, ACCENT, COEFFICIENT,
    WEIGHT_BOLD, WEIGHT_REGULAR, bracket_pair)


def application_timer(scene, center=(0,-1.5,0)):
    ring=Circle(radius=.5,color=ACCENT,stroke_width=2.3).set_stroke(opacity=.72).move_to(center)
    number=math('3',42,WHITE).move_to(center)
    scene.play(FadeIn(ring),FadeIn(number),run_time=.2)
    for value in ['2','1','0']:
        scene.wait(.72)
        new=math(value,42,WHITE).move_to(center)
        scene.play(ReplacementTransform(number,new),run_time=.28)
        number=new
    scene.wait(.1)
    scene.play(FadeOut(number),FadeOut(ring),run_time=.22)


def question_page(scene,number,given,ask,stage,prompt=None,size=37):
    scene.clean();scene.application(number)
    pieces=[tex if isinstance(tex,Mobject) else math(tex,size) for tex in (given if isinstance(given,list) else [given])]
    data=VGroup(*pieces).arrange(DOWN,buff=.24)
    request=math(ask,size,COEFFICIENT)
    parts=[]
    if prompt:parts.append(ar(prompt,27,WHITE,WEIGHT_REGULAR))
    parts.extend([data,request])
    question=VGroup(*parts).arrange(DOWN,buff=.28)
    scene.fit_width(question,12)
    if question.height>2.55:question.scale(2.55/question.height)
    question.move_to([0,.7,0])
    scene.show(question,time=.65);scene.stop(stage+'_question','student attempt')
    center=[0,question.get_bottom()[1]-.85,0]
    application_timer(scene,center=center)
    return question


def solution_title(scene,x=3.05,y=1.9):
    title=ar('الحل',34,ACCENT,WEIGHT_BOLD).move_to([x,y,0])
    rule=Line([x-.8,y-.3,0],[x+.8,y-.3,0],color=ACCENT,stroke_width=1.6).set_opacity(.52)
    scene.play(FadeIn(title),Create(rule),run_time=.4)
    return VGroup(title,rule)


def side_question(scene,question,width=4.9,x=-3.8):
    target=question.copy()
    if target.width>width:target.scale(width/target.width)
    if target.height>3.5:target.scale(3.5/target.height)
    target.move_to([x,.05,0])
    scene.play(Transform(question,target),run_time=.7,rate_func=smooth)
    solution_title(scene)


def result_box(scene,result,stage):
    box=SurroundingRectangle(result,color=ACCENT,stroke_width=1.7,buff=.16)
    scene.play(Create(box),run_time=.65,rate_func=smooth)
    scene.wait(.65);scene.stop(stage+'_solution')
    return box


def retained_steps(scene,question,steps,answer,stage,x=2.8,width=7,top=1.28,bottom=-3.2,size=30):
    sequences=[tex if isinstance(tex,(list,tuple)) else [tex] for tex in [*steps,answer]]
    rows=[math(sequence[-1],size) for sequence in sequences]
    for row in rows:scene.fit_width(row,width)
    stack=VGroup(*rows).arrange(DOWN,buff=.22)
    if stack.height>top-bottom:stack.scale((top-bottom)/stack.height)
    stack.move_to([x,(top+bottom)/2,0])
    previous=question
    for i,row in enumerate(rows):
        # Each next line is visibly derived from a copy, keeping earlier steps.
        sequence=sequences[i]
        first=row if len(sequence)==1 else math(sequence[0],size)
        scene.fit_width(first,width)
        if first.height>row.height and len(sequence)>1:first.scale(row.height/first.height)
        first.move_to(row)
        scene.play(Write(first),run_time=.75,rate_func=smooth)
        scene.wait(.55)
        for j,tex in enumerate(sequence[1:],1):
            next_row=row if j==len(sequence)-1 else scene.fit_width(math(tex,size),width).move_to(row)
            scene.play(ReplacementTransform(first,next_row),run_time=.7,rate_func=smooth)
            scene.wait(.6);scene.stop(stage+f'_step_{i+1}_calculation_{j}')
            first=next_row
        if len(sequence)==1:
            scene.remove(first);scene.add(row)
        if i<len(steps):scene.stop(stage+f'_step_{i+1}')
        previous=row
    result_box(scene,rows[-1],stage)
    return rows


def application_steps(scene,number,given,ask,steps,answer,stage,replace=False,prompt=None):
    question=question_page(scene,number,given,ask,stage,prompt)
    side_question(scene,question)
    return retained_steps(scene,question,steps,answer,stage)


def entry_rule_application(scene):
    stage='APP01_entry_rule'
    question=question_page(scene,1,r'A=[a_{ij}]_{3\times2},\quad a_{ij}=3^{i-j}',r'A=?',stage,size=40)
    side_question(scene,question,width=5.1,x=-3.6)
    A=matrix([[r'3^{3-1}',r'3^{3-1}'],[r'3^{3-1}',r'3^{3-1}'],[r'3^{3-1}',r'3^{3-1}']],
        x=3.0,y=-.7,size=40,h_buff=1.1,v_buff=.7)
    for i in range(3):
        for j in range(2):
            A.cell(i,j).become(math(rf'a_{{{i+1}{j+1}}}',40).move_to(A.cell(i,j)))
    A.brackets.become(bracket_pair(A.brackets.get_left()[0],A.brackets.get_right()[0],
        A.brackets.get_bottom()[1]-.15,A.brackets.get_top()[1]+.35))
    # Fixed roomy cells accommodate the powers and fractions without moving the brackets.
    label=math('A=',40).next_to(A,LEFT,buff=.25)
    scene.play(FadeIn(label),Create(A.brackets),FadeIn(A.entries),run_time=.8)
    scene.add(A);scene.stop(stage+'_symbolic')
    index=None
    values=[['1',r'\frac13'],['3','1'],['9','3']]
    for i in range(3):
        for j in range(2):
            new_index=MathTex(rf'i={i+1}',r'\qquad',rf'j={j+1}',font_size=32).move_to([3,1.12,0])
            new_index[0].set_color(COEFFICIENT);new_index[2].set_color(ACCENT)
            scene.play(FadeIn(new_index) if index is None else ReplacementTransform(index,new_index),run_time=.45)
            index=new_index
            cell=A.cell(i,j)
            law=math(r'3^{i-j}',36).move_to(cell)
            substitution=math(rf'3^{{{i+1}-{j+1}}}',36).move_to(cell)
            value=math(values[i][j],40).move_to(cell)
            scene.play(Transform(cell,law),run_time=.5);scene.wait(.4)
            scene.play(Transform(cell,substitution),run_time=.5);scene.wait(.4)
            scene.stop(stage+f'_entry_{i+1}{j+1}_power')
            scene.play(Transform(cell,value),run_time=.55);scene.wait(.45)
            scene.stop(stage+f'_entry_{i+1}{j+1}_value')
    scene.play(FadeOut(index),run_time=.3)
    final=VGroup(label,A)
    scene.play(final.animate.scale(.82),run_time=.65,rate_func=smooth)
    result_box(scene,final,stage)










def word_theory_line(scene,segments,y):
    """Read Arabic in original Word order, with separate inline MathTex tokens."""
    parts=[math(value,32) if kind=='m' else ar(value,27,WHITE,WEIGHT_REGULAR)
        for kind,value in segments]
    line=VGroup(*reversed(parts)).arrange(RIGHT,buff=.12)
    scene.fit_width(line,12);line.move_to([0,y,0]);return line
