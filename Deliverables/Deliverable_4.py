import os
import unittest

from Deliverable_1 import validateData, read_csv_file, save_data_to_csv
from Deliverable_2 import (
    calculate_final_grade,
    calculate_all_grades,
    calculate_grades_multithreaded,
    QUIZ_WEIGHT,
    PROJECT_WEIGHT,
    EXAM_WEIGHT,
    PRACTICAL_WEIGHT,
)

TEST_CSV_FILE = "test_studentData.csv"


def make_student(student_id = "Eduv0001", name = "Test", surname = "Student", module = "C++ Programming", quiz = 0, project = 0, final_exam = 0, practical = 0):
   
    return {
        "StudentID":    student_id,
        "Name":         name,
        "Surname":      surname,
        "Module":       module,
        "Quiz":         quiz,
        "Project":      project,
        "FinalExam":    final_exam,
        "Practical":    practical,
    }


class TestValidateDataNormalCases(unittest.TestCase):

    def test_valid_marks_are_kept_and_converted_to_float(self):
        student = make_student(quiz="96", project="85", final_exam="78", practical="85")
        result = validateData([student])[0]

        self.assertEqual(result["Quiz"], 96.0)
        self.assertEqual(result["Project"], 85.0)
        self.assertEqual(result["FinalExam"], 78.0)
        self.assertEqual(result["Practical"], 85.0)
        self.assertEqual(result["DataIssue"], "No")

    def test_boundary_values_zero_and_hundred_are_valid(self):
        student = make_student(quiz = "0", project = "100", final_exam = "0", practical = "100")
        result = validateData([student])[0]

        self.assertEqual(result["Quiz"], 0.0)
        self.assertEqual(result["Project"], 100.0)
        self.assertEqual(result["DataIssue"], "No")

    def test_multiple_records_are_all_validated_independently(self):
        students = [
            make_student(student_id ="Eduv0001", quiz = "50", project = "50", final_exam = "50", practical = "50"),
            make_student(student_id ="Eduv0002", quiz = "200", project = "50", final_exam = "50", practical = "50"),
        ]
        results = validateData(students)

        self.assertEqual(results[0]["DataIssue"], "No")
        self.assertEqual(results[1]["DataIssue"], "Yes")
        self.assertEqual(results[1]["Quiz"], 0)  


class TestValidateDataEdgeCases(unittest.TestCase):
    

    def test_missing_mark_is_set_to_zero_and_flagged(self):
        student = make_student(quiz = " ", project = "80", final_exam = "70", practical = "60")
        result = validateData([student])[0]

        self.assertEqual(result["Quiz"], 0)
        self.assertEqual(result["DataIssue"], "Yes")

    def test_none_mark_is_treated_as_missing(self):
        student = make_student(project=None)
        result = validateData([student])[0]

        self.assertEqual(result["Project"], 0)
        self.assertEqual(result["DataIssue"], "Yes")

    def test_non_numeric_mark_is_set_to_zero_and_flagged(self):
        student = make_student(final_exam = "not-a-number")
        result = validateData([student])[0]

        self.assertEqual(result["FinalExam"], 0)
        self.assertEqual(result["DataIssue"], "Yes")

    def test_negative_mark_is_out_of_range(self):
        student = make_student(practical="-5")
        result = validateData([student])[0]

        self.assertEqual(result["Practical"], 0)
        self.assertEqual(result["DataIssue"], "Yes")

    def test_mark_over_hundred_is_out_of_range(self):
        student = make_student(quiz = "150")
        result = validateData([student])[0]

        self.assertEqual(result["Quiz"], 0)
        self.assertEqual(result["DataIssue"], "Yes")

    def test_empty_record_list_returns_empty_list(self):
        self.assertEqual(validateData([]), [])


class TestCsvFileHandling(unittest.TestCase):

    def tearDown(self):
        if os.path.exists(TEST_CSV_FILE):
            os.remove(TEST_CSV_FILE)

    def test_read_missing_file_returns_empty_list(self):
        self.assertFalse(os.path.exists(TEST_CSV_FILE))
        result = read_csv_file(TEST_CSV_FILE)
        self.assertEqual(result, [])

    def test_read_file_missing_required_column_returns_empty_list(self):
        with open(TEST_CSV_FILE, "w", newline="") as f:
            f.write("StudentID,Name,Surname,Quiz,Project,FinalExam,Practical\n")
            f.write("Eduv0001,Test,Student,90,90,90,90\n")

        result = read_csv_file(TEST_CSV_FILE)
        self.assertEqual(result, [])

    def test_save_then_read_round_trip_preserves_data(self):
        students = [make_student(student_id = "Eduv0001", quiz = 90, project = 80, final_exam = 70, practical = 60)]
        save_data_to_csv(students, TEST_CSV_FILE)

        reloaded = read_csv_file(TEST_CSV_FILE)
        self.assertEqual(len(reloaded), 1)
        self.assertEqual(reloaded[0]["StudentID"], "Eduv0001")
        self.assertEqual(reloaded[0]["Quiz"], "90")  

    def test_save_empty_list_does_not_create_file(self):
        save_data_to_csv([], TEST_CSV_FILE)
        self.assertFalse(os.path.exists(TEST_CSV_FILE))


class TestGradeCalculationNormalCases(unittest.TestCase):

    def test_weighted_grade_matches_expected_value(self):
        student = make_student(quiz = 96, project = 85, final_exam = 78, practical = 85)
        self.assertEqual(calculate_final_grade(student), 82.6)

    def test_weights_sum_to_one_hundred_percent(self):
        total_weight = QUIZ_WEIGHT + PROJECT_WEIGHT + EXAM_WEIGHT + PRACTICAL_WEIGHT
        self.assertAlmostEqual(total_weight, 1.0)

    def test_all_zero_marks_give_zero_grade(self):
        student = make_student(quiz = 0, project = 0, final_exam = 0, practical = 0)
        self.assertEqual(calculate_final_grade(student), 0.0)

    def test_all_full_marks_give_full_grade(self):
        student = make_student(quiz = 100, project = 100, final_exam = 100, practical = 100)
        self.assertEqual(calculate_final_grade(student), 100.0)

    def test_calculate_all_grades_adds_grade_and_status_to_every_record(self):
        students = [
            make_student(student_id = "Eduv0001", quiz = 96, project = 85, final_exam = 78, practical = 85),
            make_student(student_id = "Eduv0002", quiz = 50, project =66, final_exam = 56, practical = 45),
        ]
        results = calculate_all_grades(students)

        self.assertEqual(results[0]["FinalGrade"], 82.6)
        self.assertEqual(results[0]["Status"], "Pass")
        self.assertEqual(results[1]["FinalGrade"], 55.2)
        self.assertEqual(results[1]["Status"], "Pass")


class TestGradeCalculationEdgeCases(unittest.TestCase):

    def test_missing_marks_are_treated_as_zero_not_an_error(self):
        student = make_student(quiz = None, project = " ", final_exam = 70, practical = 70)
        grade = calculate_final_grade(student)
        expected = (0 * QUIZ_WEIGHT) + (0 * PROJECT_WEIGHT) + (70 * EXAM_WEIGHT) + (70 * PRACTICAL_WEIGHT)
        self.assertEqual(grade, round(expected, 2))

    def test_non_numeric_marks_are_treated_as_zero(self):
        student = make_student(quiz = "not-a-number", project = 80, final_exam = 80, practical = 80)
        grade = calculate_final_grade(student)
        expected = (0 * QUIZ_WEIGHT) + (80 * PROJECT_WEIGHT) + (80 * EXAM_WEIGHT) + (80 * PRACTICAL_WEIGHT)
        self.assertEqual(grade, round(expected, 2))

    def test_boundary_exactly_fifty_is_a_pass(self):
        student = make_student(quiz = 50, project = 50, final_exam = 50, practical = 50)
        result = calculate_all_grades([student])[0]
        self.assertEqual(result["FinalGrade"], 50.0)
        self.assertEqual(result["Status"], "Pass")

    def test_just_below_fifty_is_a_fail(self):
        student = make_student(quiz = 49, project = 49, final_exam = 49, practical = 49)
        result = calculate_all_grades([student])[0]
        self.assertLess(result["FinalGrade"], 50)
        self.assertEqual(result["Status"], "Fail")

    def test_empty_record_list_returns_empty_list(self):
        self.assertEqual(calculate_all_grades([]), [])


class TestMultithreadedGradeCalculation(unittest.TestCase):

    def test_multithreaded_result_matches_single_threaded_result(self):
        students_a = [
            make_student(student_id = "Eduv0001", quiz = 96, project = 85, final_exam = 78, practical = 85),
            make_student(student_id = "Eduv0002", quiz = 50, project = 66, final_exam = 56, practical = 45),
            make_student(student_id = "Eduv0003", quiz = 0, project = 0, final_exam = 0, practical = 0),
        ]
        students_b = [dict(s) for s in students_a]  

        single_threaded = calculate_all_grades(students_a)
        multithreaded = calculate_grades_multithreaded(students_b, number_of_threads=2)

        single_grades = {s["StudentID"]: s["FinalGrade"] for s in single_threaded}
        multi_grades = {s["StudentID"]: s["FinalGrade"] for s in multithreaded}
        self.assertEqual(single_grades, multi_grades)

    def test_multithreaded_handles_empty_list_without_error(self):
        self.assertEqual(calculate_grades_multithreaded([]), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
