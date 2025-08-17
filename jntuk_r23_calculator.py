"""
JNTUK R23 Regulation CGPA Calculator
Implements the new R23 grading system and CGPA calculation rules
"""

class JNTUKR23Calculator:
    def __init__(self):
        # R23 grade point mapping (based on marks)
        self.grade_points = {
            'S': 10.0,  # 90-100
            'A': 9.0,   # 80-89
            'B': 8.0,   # 70-79
            'C': 7.0,   # 60-69
            'D': 6.0,   # 50-59
            'E': 5.0,   # 40-49
            'F': 0.0,   # < 40
            'ABSENT': 0.0,
            'AB': 0.0,
            'MP': 0.0,
            'FAIL': 0.0
        }

    def get_grade_point(self, marks=None, grade=None):
        """
        Get grade point based on either marks or letter grade
        For R23: Uses marks-based grading if marks are provided
        """
        if marks is not None:
            # Convert marks to grade points per R23 rules
            if marks >= 90:
                return 10.0  # S grade
            elif marks >= 80:
                return 9.0   # A grade
            elif marks >= 70:
                return 8.0   # B grade
            elif marks >= 60:
                return 7.0   # C grade
            elif marks >= 50:
                return 6.0   # D grade
            elif marks >= 40:
                return 5.0   # E grade
            else:
                return 0.0   # F grade
        elif grade:
            # Use letter grade if marks not provided
            return self.grade_points.get(grade.upper(), 0.0)
        return 0.0

    def calculate_sgpa(self, semester_subjects):
        """
        Calculate SGPA for a single semester
        semester_subjects: List of dicts with 'credits', 'grade'/'marks' keys
        Returns: (sgpa, total_credits)
        """
        total_credits = 0
        total_weighted_points = 0

        for subject in semester_subjects:
            credits = float(subject.get('credits', 0))
            if credits == 0:  # Skip zero-credit courses
                continue

            # Get grade points (prefer marks-based if available)
            marks = subject.get('marks')
            grade = subject.get('grade')
            grade_points = self.get_grade_point(marks, grade)

            total_credits += credits
            total_weighted_points += (credits * grade_points)

        if total_credits > 0:
            sgpa = round(total_weighted_points / total_credits, 2)
            return sgpa, total_credits
        return 0.0, 0

    def calculate_cgpa(self, semester_results):
        """
        Calculate CGPA across all semesters
        semester_results: List of dicts with 'sgpa', 'credits' keys
        """
        total_weighted_sgpa = 0
        total_credits = 0

        for sem in semester_results:
            sgpa = sem.get('sgpa', 0)
            credits = sem.get('credits', 0)
            
            total_weighted_sgpa += (sgpa * credits)
            total_credits += credits

        if total_credits > 0:
            cgpa = round(total_weighted_sgpa / total_credits, 2)
            return cgpa
        return 0.0

    def convert_cgpa_to_percentage(self, cgpa):
        """
        Convert CGPA to percentage using R23 formula:
        Percentage = (CGPA - 0.5) × 10
        """
        if cgpa <= 0:
            return 0.0
        percentage = (cgpa - 0.5) * 10
        return round(percentage, 2)

    def is_eligible_for_placements(self, cgpa, backlogs):
        """
        Check placement eligibility per R23 rules:
        - CGPA ≥ 6.0
        - Backlogs ≤ 3
        """
        return cgpa >= 6.0 and backlogs <= 3
