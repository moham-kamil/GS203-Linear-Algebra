"""Teaching holds: complete concepts, individually selected examples and key derivations.
Tiny repeated arithmetic remains grouped. Loops are explicitly declared at call sites.
"""
HOLDS = {
 'Lecture 1-1': set('''
P01_table P03_matrix P04_position_32 IMG01_values_matrix IMG02_return_image SYS01_diagram SYS02_flow
P05_system P06_sides P08_columns P10_coeff P10_rhs P10_matrix_names P11_final P12_matrix_system_bridge
I01_intro D01_definition_only D02_dimensions D03_entries D04_index_sequence D05_element_types
E1_batch_1_complete E1_batch_2_complete E1_complete E2_A_general E2_A_result E2_B_general E2_complete
APP01_entry_rule_question APP01_entry_rule_symbolic APP01_entry_rule_entry_11_power APP01_entry_rule_entry_11_value APP01_entry_rule_entry_12_value APP01_entry_rule_solution
E3_matrix E3_numbering E3_all_entries A2_question A2_solution V01_row_definition V01_column_definition V02_comparison
S01_square_degree S01_main_diagonal S01_secondary_diagonal S02_example5 SM01_source SM01_concept SM03_result SM06_complete
EQ01_same_order EQ02_question EQ03_entry EQ06_result EX01_all_parts EX01_final_request EX02_question
T01_prompt T01_question T02_prompt T02_question T03_prompt T03_question H01_question H02_question
'''.split()),
 'Lecture 1-2': set('''
I01_intro S01_definition S02_example1_setup S02_example1_result A01_condition A01_general_sum A02_addition_setup A02_addition A03_twoA_minus_B_setup A03_twoA_minus_B
AP01_original_order AP01_commutativity AP02_closure AP02_associativity AP02_distributive Z01_zero_matrix Z02_additive_inverse
APP01_matrix_equation_question APP01_matrix_equation_step_1 APP01_matrix_equation_step_2 APP01_matrix_equation_step_4 APP01_matrix_equation_step_5 APP01_matrix_equation_step_6 APP01_matrix_equation_solution
M01_condition M01_invalid M02_row_column M02_summation M02_mapping_11 M02_mapping_32
M03_example3_matrices M03_example3_dimensions M03_example3_setup M04_example3_result M05_BA_not_defined
APP02_product_equation_question APP02_product_equation_copied APP02_product_equation_product APP02_product_equation_comparison_1 APP02_product_equation_comparison_2 APP02_product_equation_solution
MP01_noncommutative MP02_commuting_case MP02_dimension_implication MP03_associativity MP03_distributive I03_identity_matrix I04_identity_zero_properties
PW01_repeated_multiplication PW01_definition PW02_square_reason PW03_A2_setup PW03_A2_result PW03_A3_result PW03_example4_pattern
PI01_square_expansion PI02_order_matters PI02_commuting_powers PI02_special_cases PI03_zero_product
EX01_overview EX01_part1 EX01_part2 EX02_question EX03_question EX04_question EX05_question
T01_prompt T01_question T02_prompt T02_question T03_prompt T03_question H01_question H02_dimensions H03_parts12 H03_question H04_question
'''.split()),
 'Lecture 1-3': set('''
I01_intro T01_general_row_4_to_column T01_dimensions T01_definition E01_given E01_result
TP01_first_rotation TP01_involution TP02_sum_left_step_2 TP02_sum_right_step_2 TP02_sum_equal_results
TP03_product_left_step_2 TP03_product_right_step_2 TP03_product_equal_results TP03_reverse_product TP04_special_and_general
TP05_scalar_left_step_2 TP05_scalar_right_step_2 TP05_scalar_equal_results TP06_powers TP07_identity
APP01_transpose_question APP01_transpose_step_1 APP01_transpose_step_2 APP01_transpose_step_3 APP01_transpose_step_4 APP01_transpose_solution
TR01_definition E02_given E02_trace_result
TRP01_sum_left_step_2 TRP01_sum_right_step_1 TRP01_sum_equal_results
TRP02_transpose_left_step_2 TRP02_transpose_right_step_1 TRP02_transpose_equal_results
TRP03_scalar_left_step_2 TRP03_scalar_right_step_1 TRP03_scalar_equal_results
TRP04_product_left_step_2 TRP04_product_right_step_2 TRP04_product_equal_results
APP02_trace_question APP02_trace_step_2 APP02_trace_step_3 APP02_trace_step_4 APP02_trace_solution
P01_scalar P01_constant_identity E03_substitute E03_A2_result E03_polynomial_result PP01_property PP02_property PP03_property
EX01_question EX02_question EX03_question EX04_question EX05_question EX06_question EX07_question H01_question H02_question
'''.split()),
 'Lecture 1-4': set('''
I01_intro D01_full_condition_first D01_canonical D02_three_by_three_examples D02_all_examples D02_general_n_by_n D03_power_pattern
E01_given E01_power_2 E01_general_power APP01_diagonal_power_question APP01_diagonal_power_step_1 APP01_diagonal_power_step_2 APP01_diagonal_power_solution
D04_product_given D04_general_product E02_product_given E02_product_result D05_AB D05_equal_products
S01_general_condition_first S01_three_by_three_examples S01_all_examples S01_general_n_by_n S02_k_times_identity S02_scalar_product_result
T01_condition_first T01_zero_region T01_three_by_three_examples T01_all_examples T01_general_n_by_n
T02_condition_first T02_zero_region T02_three_by_three_examples T02_all_examples T02_general_n_by_n T02_upper_lower_comparison
SY01_condition_first SY01_mirrored_pair_1 SY01_three_by_three_examples SY01_all_examples SY01_general_n_by_n
SK01_condition_first SK01_zero_diagonal SK01_opposite_pair_1 SK01_three_by_three_examples SK01_all_examples SK01_general_n_by_n
APP02_skew_question APP02_skew_condition APP02_skew_step_1 APP02_skew_step_2 APP02_skew_step_3 APP02_skew_step_4 APP02_skew_solution
ID01_given ID01_equal_result ID01_identity_zero N01_all_three_visible N02_symmetric_transpose N02_skew_negative_transpose
N03_sum_definition N03_sum_proof N03_symmetric_result N04_product_left N04_both_products N05_difference_definition N05_difference_proof N05_skew_result
DEC01_original DEC01_transpose DEC01_two_branches DEC01_parts DEC01_final_decomposition
E03_given_transpose E03_X_sum_or_difference E03_X_half_result E03_Y_sum_or_difference E03_Y_half_result E03_final_structure_verification
CL01_structure_1 CL01_structure_3 APP03_lower_triangular_question APP03_lower_triangular_step_1 APP03_lower_triangular_step_2 APP03_lower_triangular_step_3 APP03_lower_triangular_step_4 APP03_lower_triangular_step_5 APP03_lower_triangular_solution
EX01_question EX02_question EX03_question EX04_question
T01_question T01_answer T02_question T02_answer T03_question T03_answer T04_question T04_answer T05_question T05_answer T06_question T06_answer T07_question T07_answer T08_question T08_answer H01_question
'''.split()),
}

# These named QA states are now useful lecturer-controlled teaching steps.
HOLDS['Lecture 1-1'].update(f'P04_position_{i}{j}' for i in range(1,4) for j in range(1,3))
HOLDS['Lecture 1-1'].update(f'E1_batch_{b}_matrix_{m}' for b in (1,2) for m in (1,2,3))
HOLDS['Lecture 1-1'].update('P10_var EQ01_definition_complete EQ04_entry EQ05_entry'.split())
HOLDS['Lecture 1-2'].update('P01_context P02_two_exams P03_matrix_addition_motivation P04_bridge M02_destination M02_mapping_23 M05_BA_matrices PW02_inner_condition PI01_four_terms'.split())
HOLDS['Lecture 1-3'].update(f'T01_general_row_{i}_to_column' for i in range(1,5))
HOLDS['Lecture 1-3'].update(f'TR01_diagonal_{i}' for i in range(1,5))
HOLDS['Lecture 1-3'].update(f'{prefix}_{side}_step_1' for prefix in ('TP02_sum','TP03_product','TP05_scalar','TRP01_sum','TRP02_transpose','TRP03_scalar','TRP04_product') for side in ('left','right'))
HOLDS['Lecture 1-4'].update('D01_diagonal_positions T02_comparison_upper T02_comparison_lower N01_symmetric_structure_1 N01_symmetric_structure_2 N02_skew_transpose N04_product_right DEC01_recombine E03_X_whole_operation E03_Y_whole_operation CL01_structure_2'.split())
HOLDS['Lecture 1-4'].update(f'{p}_{i}' for p in ('SY01_mirrored_pair','SK01_opposite_pair','S01_equal_diagonal','D03_power_entry','D04_product_diagonal','E02_product_diagonal') for i in (1,2,3))
HOLDS['Lecture 1-2'].update(f'{p}_cell_{i}{j}' for p in ('M04','PW03_A2') for i in (1,2) for j in (1,2,3) if not (p == 'PW03_A2' and j == 3))
# All computed entries have an independent stable hold.
# Every meaningful application operation has its own hold, operands then result.
APPLICATION_SUFFIXES = ('_operands', '_condition', '_comparison_3', '_step_1', '_step_3', '_step_5', '_step_7', '_step_8', '_equation')

def should_pause(lecture, stage):
    return (stage in HOLDS.get(lecture, set())
            or stage.startswith('APP01_entry_rule_entry_') and stage.endswith(('_power','_value'))
            or stage.startswith('APP') and stage.endswith(APPLICATION_SUFFIXES)
            or lecture == 'Lecture 1-2' and ('_cell_' in stage or '_fast_cell_' in stage)
            or stage.startswith('EX') and stage != 'EX00_section'
            or lecture == 'Lecture 1-1' and stage.startswith('SM0') and stage.endswith(('_result','_selection')))

# The boxed proof conclusions share their final animation segment.
HOLDS['Lecture 1-4'].difference_update({'N03_sum_proof', 'N05_difference_proof', 'N04_product_left', 'N04_product_right'})
