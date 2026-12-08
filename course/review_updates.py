from lecture_1_1 import MatrixLecture
from lecture_1_2 import MatrixOperationsLecture
from lecture_1_3 import TransposeTraceLecture
from lecture_1_4 import MatrixTypesLecture

class Review11(MatrixLecture):
    def construct(self):
        self.header=self.header_template();self.add(self.header)
        self.entry_rule_application()
        self.application_one()

class Review12(MatrixOperationsLecture):
    def construct(self):
        self.header=self.header_template();self.add(self.header)
        self.matrix_equation_application()
        self.product_equation_application()
        self.homework_section()

class Review13(TransposeTraceLecture):
    def construct(self):
        self.header=self.header_template();self.add(self.header)
        self.transpose_application()
        self.trace_application()
        self.homework_section()

class Review14(MatrixTypesLecture):
    def construct(self):
        self.header=self.header_template();self.add(self.header)
        self.diagonal_power_application()
        self.skew_application()
        self.lower_triangular_application()
        self.theoretical_test()
        self.homework_section()
