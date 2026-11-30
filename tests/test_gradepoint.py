import tempfile
import unittest
from pathlib import Path
from core.calculations import (grade_points, calculate_sgpa, calculate_cgpa,
                               percentage_from_cgpa, find_backlogs, DEFAULT_GRADES)
from core.database import Database
from core.validation import validate_subject


class CalculationTests(unittest.TestCase):
    def test_grade_conversion_and_case_normalization(self):
        self.assertEqual(grade_points("a+"), 9)
        self.assertEqual(grade_points("f"), 0)

    def test_sgpa_weighted_average(self):
        credits, weighted, sgpa = calculate_sgpa([{"credits": 4, "grade": "A"}, {"credits": 2, "grade": "B"}])
        self.assertEqual(credits, 6)
        self.assertEqual(weighted, 44)
        self.assertAlmostEqual(sgpa, 44 / 6)

    def test_cgpa_unequal_semester_credits(self):
        semesters = [{"subjects": [{"credits": 3, "grade": "O"}]}, {"subjects": [{"credits": 1, "grade": "F"}]}]
        credits, weighted, cgpa = calculate_cgpa(semesters)
        self.assertEqual(credits, 4)
        self.assertEqual(weighted, 30)
        self.assertEqual(cgpa, 7.5)

    def test_percentage_conversion(self):
        self.assertEqual(percentage_from_cgpa(8, 9.5), 76)

    def test_backlog_detection(self):
        semesters = [{"name": "Sem 1", "subjects": [{"name": "Math", "credits": 4, "grade": "f"}, {"name": "Art", "credits": 2, "grade": "A"}]}]
        self.assertEqual(find_backlogs(semesters)[0]["name"], "Math")

    def test_invalid_grade(self):
        with self.assertRaises(ValueError): grade_points("Z")
        with self.assertRaises(ValueError): validate_subject("Math", 3, "Z")

    def test_zero_negative_credits(self):
        for value in (0, -1):
            with self.subTest(value=value), self.assertRaises(ValueError): validate_subject("Math", value, "A")

    def test_empty_semester(self):
        with self.assertRaises(ValueError): calculate_sgpa([])
        with self.assertRaises(ValueError): calculate_cgpa([{"subjects": []}])


class PersistenceTests(unittest.TestCase):
    def test_database_persistence(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "gradepoint.db"
            db = Database(path)
            semester_id = db.add_semester("Semester 1", "Year 1")
            db.add_subject(semester_id, "Mathematics", 4, "A")
            reopened = Database(path)
            saved = reopened.list_semesters()
            self.assertEqual(saved[0]["subjects"][0]["name"], "Mathematics")
            self.assertEqual(saved[0]["subjects"][0]["credits"], 4)


if __name__ == "__main__":
    unittest.main()
