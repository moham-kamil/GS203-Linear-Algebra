"""Opt-in title-to-header motion using the existing glyph outlines.
Layout and all text factories come from the approved SystemsTeaching base.
Earlier lectures do not import this helper and keep their existing behavior.
"""
from manim import *
from .visual_system import ar,en,place_back_to_back,start_from_center,ACCENT,MUTED

def existing_glyph_intro(scene):
    chapter=ar(scene.CHAPTER_AR,24,MUTED).move_to([0,2.25,0])
    lar=ar(scene.LECTURE_AR,27,ACCENT);le=en(scene.LECTURE_EN,25,ACCENT)
    ta,te=scene.bilingual_title_lines(scene.TITLE_AR_LINES,scene.TITLE_EN_LINES)
    for t in [ta,te]:scene.fit_width(t,6.05);t.scale(.85)
    course=ar('رياضة 3 | GS203',31).move_to([0,-1.65,0]);instructor=ar(scene.INSTRUCTOR_AR,29,MUTED).move_to([0,-2.28,0])
    place_back_to_back(lar,le,1.20,gap=.28);place_back_to_back(ta,te,-.20,gap=.34)
    mobs=[lar,le,ta,te];targets=[m.get_center().copy() for m in mobs]
    seam=Line([0,-1.02,0],[0,1.65,0],color=MUTED,stroke_width=1,stroke_opacity=.16)
    scene.show(chapter,time=.55)
    for m,side,y in [(lar,'ar',1.2),(le,'en',1.2),(ta,'ar',-.2),(te,'en',-.2)]:start_from_center(m,side,y)
    scene.play(Create(seam),*[m.animate.move_to(t).set_opacity(1) for m,t in zip(mobs,targets)],run_time=.9)
    scene.show(course,instructor,time=.6);scene.stop('I01_intro')
    header=scene.header_template()
    lines=list(ta)
    destinations=VGroup(*[line.copy() for line in lines]).arrange(LEFT,buff=.12)
    destinations.scale_to_fit_width(header[1][1][0].width).move_to(header[1][1][0])
    animations=[]
    for line,target in zip(lines,destinations):
        animations.append(line.animate.scale(target.width/line.width).move_to(target))
    for original,target in [(lar,header[1][1][2]),(chapter,header[1][0]),(course,header[0][0]),(instructor,header[0][1])]:
        animations.append(original.animate.scale(target.height/original.height).move_to(target))
    dash=header[1][1][1];divider=header[2]
    scene.play(*animations,FadeOut(le),FadeOut(te),FadeOut(seam),FadeIn(dash),Create(divider),run_time=1.15)
    title=VGroup(*lines)
    for m in [chapter,lar,ta,course,instructor]:scene.remove(*m.get_family())
    scene.header=VGroup(VGroup(course,instructor),VGroup(chapter,VGroup(title,dash,lar)),divider).set_z_index(20)
    scene.remove(dash,divider);scene.add(scene.header);scene.stop('I02_header')
    return scene.header
