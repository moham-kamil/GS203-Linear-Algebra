"""Application animations with explicit mathematical source/destination links.

Only relevant operands or addressed cells are copied. Matrix arithmetic is
performed in one batch; scalar equations retain their derivation steps.
"""
from manim import *
import numpy as np
from lecture_framework import math,matrix,ACCENT
from chapter_applications import question_page,side_question,solution_title,result_box


def mat(values,size=30):
    return matrix(values,size=size,h_buff=.30,v_buff=.22)


def eq(*parts,size=30):
    return VGroup(*[math(p,size) if isinstance(p,str) else p for p in parts]).arrange(RIGHT,buff=.14)


def slots(scene,rows,x=2.8,width=7,top=1.28,bottom=-3.2):
    for row in rows:scene.fit_width(row,width)
    stack=VGroup(*rows).arrange(DOWN,buff=.25)
    if stack.height>top-bottom:stack.scale((top-bottom)/stack.height)
    stack.move_to([x,(top+bottom)/2,0])
    return rows


def assemble(scene,row,links=(),focus=False,time=.75):
    """Copy linked cells/operands; introduce only new notation with FadeIn."""
    targets={id(m) for source,target in links for m in target.get_family()}
    guides=VGroup(*[SurroundingRectangle(source,color=ACCENT,buff=.06,stroke_width=1.6)
        for source,target in links]) if focus else None
    if guides is not None and len(guides):
        scene.play(*[Create(box,rate_func=smooth) for box in guides],run_time=.4)
    animations=[TransformFromCopy(source,target) for source,target in links]
    def fresh(part):
        if id(part) in targets:return []
        if any(id(m) in targets for m in part.get_family()):
            return [a for child in part for a in fresh(child)]
        return [FadeIn(part)]
    animations.extend(a for part in row for a in fresh(part))
    scene.play(*animations,run_time=time,rate_func=smooth)
    scene.remove(*row.submobjects,*[target for source,target in links]);scene.add(row)
    if guides is not None and len(guides):scene.play(FadeOut(guides),run_time=.25)
    scene.wait(.45)


def replace(scene,old,new,links=(),time=.7,copies=()):
    """Transform corresponding operands, not an entire line into one symbol."""
    used=set()
    for source,target in links:
        used.update(id(m) for m in source.get_family())
    targets={id(m) for source,target in [*links,*copies] for m in target.get_family()}
    animations=[ReplacementTransform(source,target) for source,target in links]
    animations.extend(TransformFromCopy(source,target) for source,target in copies)
    animations.extend(FadeOut(p) for p in old if id(p) not in used)
    animations.extend(FadeIn(p) for p in new if id(p) not in targets)
    scene.play(*animations,run_time=time,rate_func=smooth)
    scene.remove(old,*new.submobjects);scene.add(new)
    scene.wait(.5)


def in_slot(scene,row,slot,width=7):
    scene.fit_width(row,width)
    if row.height>slot.height:row.scale(slot.height/row.height)
    row.move_to(slot);return row


def copy_transpose(scene,source,target,label):
    flying=source.copy()
    if flying.height>target.height:flying.scale(target.height/flying.height)
    flying.move_to(target)
    scene.play(TransformFromCopy(source,flying),run_time=.6)
    scene.play(Rotate(flying,angle=PI,axis=np.array([1.0,-1.0,0.0]),about_point=flying.get_center()),run_time=.8)
    scene.play(ReplacementTransform(flying,target),FadeIn(label),run_time=.4)


def matrix_equation_application(scene):
    stage='APP01_matrix_equation'
    M=mat([[0,1],[-2,3],[1,-1]],37);N=mat([[2,-2],[1,0],[-3,4]],37)
    data=eq('M=',M,r',\quad N=',N,size=37)
    question=question_page(scene,1,[data,r'4(A-2M)=N-2A'],r'A=?',stage)
    side_question(scene,question)
    row=math(r'4(A-2M)=N-2A',34).move_to([2.8,-.45,0])
    scene.play(TransformFromCopy(question[-2][1],row),run_time=.8);scene.stop(stage+'_step_1')
    # Substitute exactly M and N, retaining the scalar equation's role.
    left=math('(',34).stretch_to_fit_height(1.35);right=math(')',34).stretch_to_fit_height(1.35)
    r2=eq('4',left,'A-2',mat([[0,1],[-2,3],[1,-1]],34),right,'=',mat([[2,-2],[1,0],[-3,4]],34),'-2A',size=34)
    scene.fit_width(r2,6.8);r2.move_to([2.8,-.45,0])
    scene.play(FadeOut(row),run_time=.3)
    assemble(scene,r2,[(M,r2[3]),(N,r2[6])]);scene.stop(stage+'_step_2')
    arrays=[
        eq('4A-8',mat([[0,1],[-2,3],[1,-1]],34),'=',mat([[2,-2],[1,0],[-3,4]],34),'-2A',size=34),
        eq('4A-',mat([[0,8],[-16,24],[8,-8]],34),'=',mat([[2,-2],[1,0],[-3,4]],34),'-2A',size=34),
        eq('4A+2A=',mat([[2,-2],[1,0],[-3,4]],34),'+',mat([[0,8],[-16,24],[8,-8]],34),size=34),
        eq('6A=',mat([[2,6],[-15,24],[5,-4]],34),size=34),
        eq(r'A=\frac16',mat([[2,6],[-15,24],[5,-4]],34),size=34),
        eq('A=',mat([[r'\frac13',1],[r'-\frac52',4],[r'\frac56',r'-\frac23']],34),size=34),
    ]
    for new in arrays:scene.fit_width(new,6.8);new.move_to([2.8,-.45,0])
    links=[[(r2[3],arrays[0][1]),(r2[6],arrays[0][3])],
        [(arrays[0][1],arrays[1][1]),(arrays[0][3],arrays[1][3])],
        [(arrays[1][3],arrays[2][1]),(arrays[1][1],arrays[2][3])],
        [(VGroup(arrays[2][1],arrays[2][2],arrays[2][3]),arrays[3][1])],
        [(arrays[3][1],arrays[4][1])],[(arrays[4][1],arrays[5][1])]]
    previous=r2
    for i,(new,mapping) in enumerate(zip(arrays,links),3):
        replace(scene,previous,new,mapping,time=.8);scene.stop(stage+f'_step_{i}');previous=new
    result_box(scene,previous,stage)


def product_equation_application(scene):
    stage='APP02_product_equation'
    av=[['a',-1,2],[3,'b',-2],[-1,2,'c']];bv=[[2,1,-1],[-1,2,1],[1,-1,2]];cv=[[5,-3,2],[1,11,-4],[-2,1,7]]
    A=mat(av,39);B=mat(bv,39);C=mat(cv,39);data=eq(A,B,'=',C,size=39)
    question=question_page(scene,2,data,r'a,b,c=?',stage,size=39)
    target=question.copy();scene.fit_width(target,11.8)
    if target.height>1.45:target.scale(1.45/target.height)
    target.move_to([0,1.35,0]);scene.play(Transform(question,target),run_time=.75)
    solution_title(scene,x=0,y=.25)
    working=eq(mat(av,34),mat(bv,34),'=',mat(cv,34),size=34)
    scene.fit_width(working,11.8);working.move_to([0,-1.3,0])
    assemble(scene,working,[(A,working[0]),(B,working[1]),(C,working[3])]);scene.stop(stage+'_copied')
    P=mat([['2a+3','a-4','3-a'],['4-b','2b+5','b-7'],['c-4','3-c','2c+3']],34);R=mat(cv,34)
    expanded=eq(P,'=',R,size=34);scene.fit_width(expanded,11.8);expanded.move_to(working)
    replace(scene,working,expanded,[(VGroup(working[0],working[1]),P),(working[2],expanded[1]),(working[3],R)])
    scene.stop(stage+'_product')
    target=expanded.copy();scene.fit_width(target,6.2);target.move_to([-3.2,-1.6,0]);scene.play(Transform(expanded,target),run_time=.7)
    rows=[eq('a-4','=','-3',r'\Longrightarrow','a','=','1',size=31),
        eq('4-b','=','1',r'\Longrightarrow','b','=','3',size=31),
        eq('3-c','=','1',r'\Longrightarrow','c','=','2',size=31)]
    VGroup(*rows).arrange(DOWN,buff=.48).move_to([3.3,-1.2,0])
    for i,(row,ij) in enumerate(zip(rows,[(0,1),(1,0),(2,1)]),1):
        scene.fit_width(row,5.6)
        base=VGroup(*row[:3]);assemble(scene,base,[(P.cell(*ij),row[0]),(R.cell(*ij),row[2])],focus=True)
        scene.play(Write(VGroup(*row[3:])),run_time=.55);scene.remove(base,*row[3:]);scene.add(row)
        scene.stop(stage+f'_comparison_{i}')
    result=eq('a','=','1',r',\qquad','b','=','3',r',\qquad','c','=','2',size=35)
    scene.fit_width(result,5.6);result.move_to([3.3,-2.8,0])
    assemble(scene,result,[(VGroup(*rows[i][4:]),VGroup(*result[i*4:i*4+3])) for i in range(3)])
    result_box(scene,result,stage)


def transpose_application(scene):
    stage='APP01_transpose'
    xv=[[2,-1],[1,0],[3,-2]];yv=[[-1,0,2],[1,2,-1]];zv=[[1,2,1],[-1,3,0]]
    xt=[[2,1,3],[-1,0,-2]];yt=[[-1,1],[0,2],[2,-1]];pv=[[-2,1,-1],[-2,6,0],[3,1,2]];qv=[[-4,1,-1],[-2,4,0],[3,1,0]]
    X=mat(xv,37);Y=mat(yv,37);Z=mat(zv,37)
    question=question_page(scene,1,[eq('X=',X,r',\quad Y=',Y,size=37),eq('Z=',Z,size=37)],r'X^T(Y^TZ-2I)=?',stage)
    side_question(scene,question)
    XT=mat(xt);YT=mat(yt);P=mat(pv);Q=mat(qv)
    rows=slots(scene,[eq('X^T=',XT,r',\quad Y^T=',YT),eq('Y^TZ=',P),eq('Y^TZ-2I=',Q),
        eq(r'X^T(Y^TZ-2I)=',mat(xt),mat(qv)),eq(r'X^T(Y^TZ-2I)=',mat([[-1,9,-2],[-2,-3,1]]))])
    copy_transpose(scene,X,XT,rows[0][0]);scene.teaching_pause(stage+'_X_transpose');copy_transpose(scene,Y,YT,rows[0][2]);scene.remove(*rows[0].submobjects);scene.add(rows[0]);scene.stop(stage+'_step_1')
    r2=in_slot(scene,eq('Y^TZ=',mat(yt),mat(zv)),rows[1])
    assemble(scene,r2,[(YT,r2[1]),(Z,r2[2])]);scene.stop(stage+'_step_2_operands')
    replace(scene,r2,rows[1],[(r2[0],rows[1][0]),(VGroup(r2[1],r2[2]),P)]);scene.stop(stage+'_step_2')
    r3=in_slot(scene,eq('Y^TZ-2I=',mat(pv),'-2',mat([[1,0,0],[0,1,0],[0,0,1]])),rows[2])
    assemble(scene,r3,[(P,r3[1])]);scene.stop(stage+'_step_3_operands')
    replace(scene,r3,rows[2],[(r3[0],rows[2][0]),(VGroup(*r3[1:]),Q)]);scene.stop(stage+'_step_3')
    assemble(scene,rows[3],[(XT,rows[3][1]),(Q,rows[3][2])]);scene.stop(stage+'_step_4')
    assemble(scene,rows[4],[(rows[3][0],rows[4][0]),(VGroup(rows[3][1],rows[3][2]),rows[4][1])])
    result_box(scene,rows[4],stage)


def trace_application(scene):
    stage='APP02_trace'
    av=[[6,1,3],[-1,1,2],[4,1,3]];bv=[[1,5,2],[-1,0,1],[3,2,4]];b3=[[3,15,6],[-3,0,3],[9,6,12]];dv=[[3,-14,-3],[2,1,-1],[-5,-5,-9]]
    A=mat(av,37);B=mat(bv,37)
    question=question_page(scene,2,[eq('A=',A,size=37),eq('B=',B,size=37)],r'\operatorname{tr}(A-3B)=?',stage)
    side_question(scene,question)
    D=mat(dv)
    rows=slots(scene,[eq('A-3B=',mat(av),'-3',mat(bv)),eq('A-3B=',mat(av),'-',mat(b3)),
        eq('A-3B=',D),eq(r'\operatorname{tr}(A-3B)=','3','+','1','+','(-9)'),eq(r'\operatorname{tr}(A-3B)=','-5')])
    assemble(scene,rows[0],[(A,rows[0][1]),(B,rows[0][3])]);scene.stop(stage+'_step_1')
    assemble(scene,rows[1],[(rows[0][1],rows[1][1]),(VGroup(rows[0][2],rows[0][3]),rows[1][3])]);scene.stop(stage+'_step_2')
    assemble(scene,rows[2],[(rows[1][0],rows[2][0]),(VGroup(*rows[1][1:]),D)]);scene.stop(stage+'_step_3')
    assemble(scene,rows[3],[(D.cell(0,0),rows[3][1]),(D.cell(1,1),rows[3][3]),(D.cell(2,2),rows[3][5])],focus=True)
    scene.stop(stage+'_step_4')
    assemble(scene,rows[4],[(rows[3][0],rows[4][0]),(VGroup(*rows[3][1:]),rows[4][1])]);result_box(scene,rows[4],stage)


def diagonal_power_application(scene):
    stage='APP01_diagonal_power';av=[[-1,0,0],[0,-1,0],[0,0,1]]
    A=mat(av,37);question=question_page(scene,1,eq('A=',A,size=37),r'A^{77}=?',stage)
    side_question(scene,question)
    powers=mat([[r'(-1)^{77}',0,0],[0,r'(-1)^{77}',0],[0,0,r'1^{77}']])
    rows=slots(scene,[eq('A^{77}=',powers),eq(r'(-1)^{77}','=','-1',r',\qquad','1^{77}','=','1'),
        eq('A^{77}=',mat(av)),eq('A^{77}=','A')])
    assemble(scene,rows[0],[(A.cell(i,j),powers.cell(i,j)) for i in range(3) for j in range(3)])
    scene.stop(stage+'_step_1')
    assemble(scene,rows[1],[(powers.cell(0,0),rows[1][0]),(powers.cell(2,2),rows[1][4])],focus=True)
    scene.stop(stage+'_step_2')
    assemble(scene,rows[2],[(rows[0][0],rows[2][0]),(powers,rows[2][1])]);scene.stop(stage+'_step_3')
    guides=VGroup(SurroundingRectangle(A,color=ACCENT,buff=.08),SurroundingRectangle(rows[2][1],color=ACCENT,buff=.08))
    scene.play(*[Create(g) for g in guides],run_time=.4)
    assemble(scene,rows[3],[(rows[2][0],rows[3][0])])
    scene.play(FadeOut(guides),run_time=.25);result_box(scene,rows[3],stage)


def skew_application(scene):
    stage='APP02_skew';av=[['a-b',5,'b+c'],['-a',0,'c-d'],[-14,-4,'d-b']]
    A=mat(av,37);question=question_page(scene,2,eq('A=',A,size=37),r'a,b,c,d=?',stage,
        prompt='اذا كانت المصفوفة الآتية ملتوية التماثل فأوجد :')
    side_question(scene,question)
    rows=slots(scene,[eq('A=-A^T',r'\Longrightarrow',r'a_{ij}=-a_{ji}',r',\quad a_{ii}=','0'),
        eq('-a','=','-','5',r'\Longrightarrow','a','=','5'),
        eq('5','-b','=','0',r'\Longrightarrow','b','=','5'),
        eq('5','+c','=','14',r'\Longrightarrow','c','=','9'),
        eq('d-','5','=','0',r'\Longrightarrow','d','=','5'),
        eq('9','-','5','=','4'),
        eq('a','=','5',r',\quad','b','=','5',r',\quad','c','=','9',r',\quad','d','=','5')])
    scene.play(Write(rows[0]),run_time=.7);scene.stop(stage+'_condition')
    first=VGroup(*rows[1][:4]);assemble(scene,first,[(A.cell(1,0),rows[1][0]),(A.cell(0,1),rows[1][3])],focus=True)
    scene.play(Write(VGroup(*rows[1][4:])),run_time=.6);scene.remove(first,*rows[1][4:]);scene.add(rows[1]);scene.stop(stage+'_step_1')
    b=in_slot(scene,eq('a-b','=','0'),rows[2]);assemble(scene,b,[(A.cell(0,0),b[0]),(rows[0][4],b[2])],focus=True)
    scene.stop(stage+'_step_2_equation')
    replace(scene,b,rows[2],[(b[1],rows[2][2]),(b[2],rows[2][3])],copies=[(rows[1][7],rows[2][0])]);scene.stop(stage+'_step_2')
    c=in_slot(scene,eq('b+c','=','-(','-14',')'),rows[3]);assemble(scene,c,[(A.cell(0,2),c[0]),(A.cell(2,0),c[3])],focus=True)
    scene.stop(stage+'_step_3_equation')
    replace(scene,c,rows[3],[(c[1],rows[3][2]),(VGroup(*c[2:]),rows[3][3])],copies=[(rows[2][7],rows[3][0])]);scene.stop(stage+'_step_3')
    d=in_slot(scene,eq('d-b','=','0'),rows[4]);assemble(scene,d,[(A.cell(2,2),d[0]),(rows[0][4],d[2])],focus=True)
    scene.stop(stage+'_step_4_equation')
    replace(scene,d,rows[4],[(d[1],rows[4][2]),(d[2],rows[4][3])],copies=[(rows[2][7],rows[4][1])]);scene.stop(stage+'_step_4')
    check=in_slot(scene,eq('c-d','=','-(','-4',')'),rows[5]);assemble(scene,check,[(A.cell(1,2),check[0]),(A.cell(2,1),check[3])],focus=True)
    replace(scene,check,rows[5],[(check[1],rows[5][3]),(VGroup(*check[2:]),rows[5][4])],copies=[(rows[3][7],rows[5][0]),(rows[4][7],rows[5][2])]);scene.stop(stage+'_step_5')
    assemble(scene,rows[6],[(VGroup(*rows[i+1][5:]),VGroup(*rows[6][i*4:i*4+3])) for i in range(4)])
    result_box(scene,rows[6],stage)


def lower_triangular_application(scene):
    stage='APP03_lower_triangular';gv=[[8,0],[12,-1]];av=[['a',0],['b','d']];a2v=[['a^2',0],['b(a+d)','d^2']];a3v=[['a^3',0],[r'b(a^2+ad+d^2)','d^3']]
    G=mat(gv,37);question=question_page(scene,3,eq('A^3=',G,size=37),r'A=?',stage,
        prompt='اذا كانت A مصفوفة مثلثية سفلية وكانت :');side_question(scene,question)
    A=mat(av);A2=mat(a2v);P3=mat(a3v);C=mat(gv);answer=mat([[2,0],[4,-1]])
    rows=slots(scene,[eq('A=',A),eq('A^2=',A2),eq('A^3=',P3,'=',C),
        eq('a^3','=','8',r'\Longrightarrow','a','=','2',r',\quad','d^3','=','-1',r'\Longrightarrow','d','=','-1'),
        eq(r'b(a^2+ad+d^2)','=','12',r'\Longrightarrow','b(4-2+1)=12',r'\Longrightarrow','b','=','4'),eq('A=',answer)])
    scene.play(Write(rows[0]),run_time=.75);scene.stop(stage+'_step_1')
    r2=in_slot(scene,eq('A^2=',mat(av),mat(av)),rows[1]);assemble(scene,r2,[(A,r2[1]),(A,r2[2])]);scene.stop(stage+'_step_2_operands')
    replace(scene,r2,rows[1],[(r2[0],rows[1][0]),(VGroup(r2[1],r2[2]),A2)]);scene.stop(stage+'_step_2')
    r3=in_slot(scene,eq('A^3=A^2A=',mat(a2v),mat(av),'=',mat(gv)),rows[2])
    assemble(scene,r3,[(A2,r3[1]),(A,r3[2]),(G,r3[4])]);scene.stop(stage+'_step_3_operands')
    replace(scene,r3,rows[2],[(VGroup(r3[1],r3[2]),P3),(r3[3],rows[2][2]),(r3[4],C)]);scene.stop(stage+'_step_3')
    pairs=[(P3.cell(0,0),rows[3][0]),(C.cell(0,0),rows[3][2]),(P3.cell(1,1),rows[3][7]),(C.cell(1,1),rows[3][9])]
    assemble(scene,rows[3],pairs,focus=True);scene.stop(stage+'_step_4')
    first=VGroup(*rows[4][:3]);assemble(scene,first,[(P3.cell(1,0),rows[4][0]),(C.cell(1,0),rows[4][2])],focus=True)
    scene.play(Write(VGroup(*rows[4][3:])),run_time=.7);scene.remove(first,*rows[4][3:]);scene.add(rows[4]);scene.stop(stage+'_step_5')
    assemble(scene,rows[5],[(rows[3][5],answer.cell(0,0)),(A.cell(0,1),answer.cell(0,1)),
        (rows[4][8],answer.cell(1,0)),(rows[3][12],answer.cell(1,1))],focus=True)
    result_box(scene,rows[5],stage)
