"""
JNTUK CGPA calculation module
Supports R16, R19, R20 and R23 regulations
"""

from jntuk_r23_calculator import JNTUKR23Calculator

class JNTUKGradeCalculator:
    """JNTUK Grade Calculator with support for all regulations including R23"""
    
    def __init__(self):
        # Initialize R23 calculator
        self.r23_calculator = JNTUKR23Calculator()
        
        # Grade points for other regulations
        self.r20_grade_points = {
            'A+': 10.0, 'A': 9.0, 'B': 8.0, 'C': 7.0, 'D': 6.0, 'E': 5.0,
            'F': 0.0, 'ABSENT': 0.0, 'AB': 0.0, 'MP': 0.0, 'FAIL': 0.0
        }
        
        self.r16_grade_points = {
            'O': 10.0, 'S': 9.0, 'A': 8.0, 'B': 7.0, 'C': 6.0, 'D': 5.0, 
            'F': 0.0, 'ABSENT': 0.0, 'AB': 0.0, 'MP': 0.0, 'FAIL': 0.0
        }

    def detect_regulation(self, student_id, subject_codes=None):
        """Detect student's regulation from ID and subject codes"""
        if not student_id:
            return 'Unknown'
            
        year_prefix = student_id[:2]
        
        # Check subject code patterns if available
        if subject_codes:
            has_r23_pattern = any(code.startswith('23') or 'R23' in code for code in subject_codes)
            has_r20_pattern = any(code.startswith('R20') or code.startswith('20') for code in subject_codes)
            has_r16_pattern = any(code.startswith('R16') or code.startswith('16') for code in subject_codes)
            
            if has_r23_pattern:
                return 'R23'
            elif has_r20_pattern:
                return 'R20'
            elif has_r16_pattern:
                return 'R16'
        
        # Fallback to year-based detection
        if year_prefix in ['23', '24']:
            return 'R23'
        elif year_prefix in ['20', '21', '22']:
            return 'R20'
        elif year_prefix in ['16', '17', '18', '19']:
            return 'R16'
        
        return 'R23'  # Default to latest regulation

    def get_grade_points(self, grade, regulation, marks=None):
        """Get grade points based on regulation and grade/marks"""
        if regulation == 'R23':
            return self.r23_calculator.get_grade_point(marks=marks, grade=grade)
        elif regulation == 'R20':
            return self.r20_grade_points.get(grade.upper(), 0.0)
        else:  # R16/R19
            return self.r16_grade_points.get(grade.upper(), 0.0)

    def calculate_sgpa(self, semester_subjects, regulation):
        """Calculate SGPA for a semester based on regulation"""
        if regulation == 'R23':
            return self.r23_calculator.calculate_sgpa(semester_subjects)
            
        # For other regulations
        total_credits = 0
        total_weighted_points = 0
        
        for subject in semester_subjects:
            if subject.get('credits', 0) == 0:  # Skip zero-credit courses
                continue
                
            credits = float(subject.get('credits', 0))
            grade = subject.get('grade', 'F')
            grade_points = self.get_grade_points(grade, regulation)
            
            total_credits += credits
            total_weighted_points += (credits * grade_points)
        
        if total_credits > 0:
            return round(total_weighted_points / total_credits, 2), total_credits
        return 0.0, 0

    def calculate_cgpa(self, semester_results, regulation):
        """Calculate overall CGPA based on regulation"""
        if regulation == 'R23':
            return self.r23_calculator.calculate_cgpa(semester_results)
            
        # For other regulations
        total_weighted_sgpa = 0
        total_credits = 0
        
        for sem in semester_results:
            sgpa = sem.get('sgpa', 0)
            credits = sem.get('credits', 0)
            
            total_weighted_sgpa += (sgpa * credits)
            total_credits += credits
            
        if total_credits > 0:
            return round(total_weighted_sgpa / total_credits, 2)
        return 0.0

    def convert_cgpa_to_percentage(self, cgpa, regulation):
        """Convert CGPA to percentage based on regulation"""
        if regulation == 'R23':
            return self.r23_calculator.convert_cgpa_to_percentage(cgpa)
            
        # Other regulations use (CGPA - 0.75) × 10
        percentage = (cgpa - 0.75) * 10 if cgpa > 0 else 0
        return round(percentage, 2)

    def is_eligible_for_placements(self, cgpa, backlogs, regulation):
        """Check placement eligibility based on regulation"""
        if regulation == 'R23':
            return self.r23_calculator.is_eligible_for_placements(cgpa, backlogs)
            
        # Other regulations
        if regulation in ['R20', 'R19']:
            return cgpa >= 6.0 and backlogs <= 5
        else:  # R16
            return cgpa >= 6.0 and backlogs <= 5
