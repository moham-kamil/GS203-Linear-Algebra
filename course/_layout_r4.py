import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from lecture_4_1 import *
class LayoutReview(InverseMatrixLecture):
    def render(self,*args,**kwargs):
        return Scene.render(self,*args,**kwargs)
