"""720p-only sample of the requested geometry finishing changes."""
from lecture_3_1 import LinearSystemsLecture

class GeometryTouchup(LinearSystemsLecture):
    def construct(self):
        self.header=self.header_template();self.add(self.header)
        for title,method in [('Equation geometry','equation_geometry'),
            ('Geometric solution','intersecting_lines'),('Homogeneous','types_lines'),
            ('Nonhomogeneous','types_planes')]:
            self.next_section(title);getattr(self,method)()
