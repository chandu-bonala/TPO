#!/usr/bin/env python3
"""
Comprehensive CGPA Calculator for JNTUK R23 and R20 Regulations
"""

import re
from typing import List, Dict, Any, Tuple

class JNTUKCGPACalculator:
    """
    CGPA Calculator supporting both R23 and R20 JNTUK regulations
    """
    
    def __init__(self):
        # Grade points mapping for both regulations
        self.grade_points_r23 = {
            'S': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6,
            'C+': 5, 'C': 4, 'D': 3, 'F': 0, 'MP': 0, 'ABSENT': 0, 'W': 0
        }
        
        self.grade_points_r20 = {
            'O': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6,
            'C': 5, 'D': 4, 'F': 0, 'MP': 0, 'ABSENT': 0, 'W': 0
        }
        
        # Credit structure for different regulations
        self.r23_credit_structure = {
            'theory': 3,
            'practical': 1,
            'design': 2,
            'seminar': 1,
            'project': 3
        }
        
        self.r20_credit_structure = {
            'theory': 4,
            'practical': 1.5,
            'design': 3,
            'seminar': 2,
            'project': 6
        }
    
    def consolidate_duplicate_subjects(self, subjects: List[Dict], regulation: str) -> List[Dict]:
        """
        Consolidate duplicate subjects, keeping the best grade for each subject code
        """
        subject_dict = {}
        
        # Grade hierarchy for comparison (higher is better)
        if regulation == 'R23':
            grade_hierarchy = {'S': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C+': 5, 'C': 4, 'D': 3, 'F': 0, 'MP': 0, 'ABSENT': 0, 'W': 0}
        else:  # R20 and others
            grade_hierarchy = {'O': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C': 5, 'D': 4, 'F': 0, 'MP': 0, 'ABSENT': 0, 'W': 0}
        
        for subject in subjects:
            if not isinstance(subject, dict):
                continue
                
            code = subject.get('code', '').strip()
            name = subject.get('subject', '').strip()
            grade = subject.get('grade', 'F').strip().upper()
            credits = self.get_credits_for_subject(subject, regulation)
            
            # Create a unique key for the subject (prefer subject code, fallback to name)
            key = code if code else name
            if not key:
                continue
                
            # Normalize grade for regulation compatibility
            if regulation == 'R23' and grade == 'O':
                grade = 'S'
            elif regulation == 'R20' and grade == 'S':
                grade = 'O'
                
            grade_points = grade_hierarchy.get(grade, 0)
            
            # If subject already exists, keep the better grade
            if key in subject_dict:
                existing_grade_points = grade_hierarchy.get(subject_dict[key]['grade'], 0)
                if grade_points > existing_grade_points:
                    subject_dict[key] = {
                        'code': code,
                        'subject': name,
                        'grade': grade,
                        'credits': credits,
                        'exam_type': subject.get('examType', 'regular'),
                        'semester': subject.get('semester', '1'),
                        'updated_from': 'supply' if subject.get('examType', '').lower() in ['supplementary', 'supply'] else 'better_grade'
                    }
            else:
                subject_dict[key] = {
                    'code': code,
                    'subject': name,
                    'grade': grade,
                    'credits': credits,
                    'exam_type': subject.get('examType', 'regular'),
                    'semester': subject.get('semester', '1'),
                    'updated_from': 'original'
                }
        
        return list(subject_dict.values())

    def detect_regulation(self, student_id: str, subjects: List[Dict]) -> str:
        """
        Detect whether student follows R23 or R20 regulation
        """
        # Extract year from student ID
        if len(student_id) >= 2:
            year_prefix = student_id[:2]
            try:
                year = int(year_prefix)
                if year >= 23:  # 23xx onwards is R23
                    return "R23"
                elif year >= 20:  # 20xx to 22xx is R20
                    return "R20"
                elif year >= 16:  # 16xx to 19xx is R20 (older batches)
                    return "R20"
            except ValueError:
                pass
        
        # Check subject codes for regulation detection
        subject_codes = [s.get('code', '') for s in subjects]
        
        # R23 subject codes typically start with year + semester format
        r23_pattern = r'^23[A-Z]{2}\d{4}$'
        r20_pattern = r'^[A-Z]{2}\d{4}$'
        
        r23_matches = sum(1 for code in subject_codes if re.match(r23_pattern, code))
        r20_matches = sum(1 for code in subject_codes if re.match(r20_pattern, code))
        
        if r23_matches > r20_matches:
            return "R23"
        else:
            return "R20"
    
    def detect_subject_type(self, subject_code: str, subject_name: str) -> str:
        """
        Detect subject type based on code and name
        """
        subject_name_lower = subject_name.lower()
        
        # Practical/Lab indicators
        if any(keyword in subject_name_lower for keyword in ['lab', 'laboratory', 'practical', 'workshop']):
            return 'practical'
        
        # Design/Drawing indicators
        if any(keyword in subject_name_lower for keyword in ['design', 'drawing', 'cad', 'graphics']):
            return 'design'
        
        # Seminar indicators
        if any(keyword in subject_name_lower for keyword in ['seminar', 'presentation', 'communication']):
            return 'seminar'
        
        # Project indicators
        if any(keyword in subject_name_lower for keyword in ['project', 'thesis', 'dissertation']):
            return 'project'
        
        # Default to theory
        return 'theory'
    
    def get_credits_for_subject(self, subject: Dict, regulation: str) -> float:
        """
        Get credits for a subject based on regulation and subject type
        """
        # First try to use credits from the subject data itself
        if 'credits' in subject and subject['credits'] is not None:
            try:
                return float(subject['credits'])
            except (ValueError, TypeError):
                pass
        
        # Fall back to regulation-based credit assignment
        subject_type = self.detect_subject_type(
            subject.get('code', ''), 
            subject.get('subject', '')
        )
        
        if regulation == "R23":
            return self.r23_credit_structure.get(subject_type, 3)
        else:
            return self.r20_credit_structure.get(subject_type, 4)
    
    def calculate_sgpa(self, subjects: List[Dict], regulation: str) -> float:
        """
        Calculate SGPA for a semester with duplicate subject handling
        Each subject code should appear only once (best grade)
        """
        if regulation == "R23":
            grade_points = self.grade_points_r23
        else:
            grade_points = self.grade_points_r20
        
        # First, consolidate subjects to ensure each subject code appears only once
        consolidated_subjects = self.consolidate_duplicate_subjects(subjects, regulation)
        
        total_points = 0
        total_credits = 0
        
        for subject in consolidated_subjects:
            grade = subject.get('grade', 'F').upper().strip()
            credits = self.get_credits_for_subject(subject, regulation)
            
            # Skip invalid grades
            if grade not in grade_points:
                continue
            
            points = grade_points[grade]
            total_points += points * credits
            total_credits += credits
        
        if total_credits == 0:
            return 0.0
        
        sgpa = total_points / total_credits
        return round(sgpa, 2)
    
    def calculate_cgpa(self, all_semester_data: List[Dict]) -> Tuple[float, Dict]:
        """
        Calculate CGPA across all semesters with duplicate subject handling
        Args:
            all_semester_data: List of semester data dictionaries
        Returns:
            Tuple of (cgpa, detailed_info)
        """
        # Detect regulation from first semester data
        if all_semester_data:
            first_semester = all_semester_data[0]
            student_id = first_semester.get('student_id', '')
            subjects = first_semester.get('subjectGrades', [])
            regulation = self.detect_regulation(student_id, subjects)
        else:
            regulation = "R20"  # Default
        
        # Collect all subjects across all semesters
        all_subjects = []
        for semester_data in all_semester_data:
            subjects = semester_data.get('subjectGrades', [])
            for subject in subjects:
                if isinstance(subject, dict):
                    # Add semester info for context
                    subject_with_meta = subject.copy()
                    subject_with_meta['semester'] = semester_data.get('semester', 'Unknown')
                    subject_with_meta['examType'] = semester_data.get('examType', 'regular')
                    all_subjects.append(subject_with_meta)
        
        # Consolidate subjects to handle duplicates and supply exams
        consolidated_subjects = self.consolidate_duplicate_subjects(all_subjects, regulation)
        
        # Calculate CGPA from consolidated subjects
        total_points = 0
        total_credits = 0
        
        if regulation == "R23":
            grade_points = self.grade_points_r23
        else:
            grade_points = self.grade_points_r20
        
        for subject in consolidated_subjects:
            grade = subject.get('grade', 'F').upper().strip()
            credits = self.get_credits_for_subject(subject, regulation)
            
            # Skip invalid grades
            if grade not in grade_points:
                continue
            
            points = grade_points[grade]
            total_points += points * credits
            total_credits += credits
        
        if total_credits == 0:
            cgpa = 0.0
        else:
            cgpa = total_points / total_credits
        
        # Prepare detailed information
        semester_details = []
        for semester_data in all_semester_data:
            subjects = semester_data.get('subjectGrades', [])
            if subjects:
                # Calculate SGPA for this individual semester
                sgpa = self.calculate_sgpa(subjects, regulation)
                semester_credits = sum(
                    self.get_credits_for_subject(subject, regulation) 
                    for subject in subjects
                )
                
                semester_details.append({
                    'semester': semester_data.get('semester', 'Unknown'),
                    'sgpa': sgpa,
                    'credits': semester_credits,
                    'subjects_count': len(subjects)
                })
        
        detailed_info = {
            'regulation': regulation,
            'total_credits': total_credits,
            'consolidated_subjects_count': len(consolidated_subjects),
            'original_subjects_count': len(all_subjects),
            'duplicates_resolved': len(all_subjects) - len(consolidated_subjects),
            'semesters': semester_details,
            'semesters_completed': len(semester_details)
        }
        
        return round(cgpa, 2), detailed_info
    
    def validate_and_fix_grades(self, subjects: List[Dict], regulation: str) -> List[Dict]:
        """
        Validate and fix grade data
        """
        if regulation == "R23":
            valid_grades = set(self.grade_points_r23.keys())
        else:
            valid_grades = set(self.grade_points_r20.keys())
        
        fixed_subjects = []
        
        for subject in subjects:
            grade = str(subject.get('grade', 'F')).upper().strip()
            
            # Fix common grade variations
            grade_fixes = {
                'PASS': 'D', 'FAIL': 'F', 'ABS': 'ABSENT',
                'MALPRACTICE': 'MP', 'WITHHOLD': 'W'
            }
            
            if grade in grade_fixes:
                grade = grade_fixes[grade]
            
            # For R20, convert S to O if present
            if regulation == "R20" and grade == 'S':
                grade = 'O'
            
            # For R23, convert O to S if present
            if regulation == "R23" and grade == 'O':
                grade = 'S'
            
            # If grade is still invalid, default to F
            if grade not in valid_grades:
                grade = 'F'
            
            # Create fixed subject entry
            fixed_subject = subject.copy()
            fixed_subject['grade'] = grade
            fixed_subject['regulation'] = regulation
            
            # Ensure credits are properly set
            if not fixed_subject.get('credits'):
                fixed_subject['credits'] = self.get_credits_for_subject(fixed_subject, regulation)
            
            fixed_subjects.append(fixed_subject)
        
        return fixed_subjects
    
    def get_grade_classification(self, cgpa: float, regulation: str) -> str:
        """
        Get grade classification based on CGPA
        """
        if regulation == "R23":
            if cgpa >= 9.0:
                return "Outstanding"
            elif cgpa >= 8.0:
                return "Excellent"
            elif cgpa >= 7.0:
                return "Very Good"
            elif cgpa >= 6.0:
                return "Good"
            elif cgpa >= 5.0:
                return "Average"
            elif cgpa >= 4.0:
                return "Below Average"
            else:
                return "Poor"
        else:  # R20
            if cgpa >= 9.0:
                return "Outstanding"
            elif cgpa >= 8.0:
                return "Excellent"
            elif cgpa >= 7.0:
                return "Very Good"
            elif cgpa >= 6.0:
                return "Good"
            elif cgpa >= 5.0:
                return "Average"
            elif cgpa >= 4.0:
                return "Satisfactory"
            else:
                return "Unsatisfactory"


def update_student_with_correct_cgpa(student_data: Dict) -> Dict:
    """
    Update student data with correct CGPA calculation
    """
    calculator = JNTUKCGPACalculator()
    
    # Detect regulation
    student_id = student_data.get('student_id', '')
    subjects = student_data.get('subjectGrades', [])
    regulation = calculator.detect_regulation(student_id, subjects)
    
    # Fix and validate grades
    fixed_subjects = calculator.validate_and_fix_grades(subjects, regulation)
    
    # Calculate SGPA
    sgpa = calculator.calculate_sgpa(fixed_subjects, regulation)
    
    # Update student data
    updated_student = student_data.copy()
    updated_student['subjectGrades'] = fixed_subjects
    updated_student['sgpa'] = sgpa
    updated_student['regulation'] = regulation
    updated_student['grade_classification'] = calculator.get_grade_classification(sgpa, regulation)
    
    return updated_student


def calculate_cgpa_for_multiple_semesters(student_records: List[Dict]) -> Dict:
    """
    Calculate CGPA for a student across multiple semesters
    """
    calculator = JNTUKCGPACalculator()
    
    # Group records by student ID
    student_groups = {}
    for record in student_records:
        student_id = record.get('student_id')
        if student_id not in student_groups:
            student_groups[student_id] = []
        student_groups[student_id].append(record)
    
    results = {}
    
    for student_id, semesters in student_groups.items():
        # Sort semesters by semester number
        semesters.sort(key=lambda x: x.get('semester', ''))
        
        # Calculate CGPA
        cgpa, detailed_info = calculator.calculate_cgpa(semesters)
        
        results[student_id] = {
            'student_id': student_id,
            'cgpa': cgpa,
            'regulation': detailed_info['regulation'],
            'total_credits': detailed_info['total_credits'],
            'semesters_completed': detailed_info['semesters_completed'],
            'semester_details': detailed_info['semesters'],
            'grade_classification': calculator.get_grade_classification(cgpa, detailed_info['regulation'])
        }
    
    return results


if __name__ == "__main__":
    # Test the calculator
    calculator = JNTUKCGPACalculator()
    
    # Test data for R23 student
    r23_subjects = [
        {'code': '23BS1001', 'subject': 'Mathematics', 'grade': 'A', 'credits': 3},
        {'code': '23CS1002', 'subject': 'Programming', 'grade': 'S', 'credits': 3},
        {'code': '23CS1003', 'subject': 'Programming Lab', 'grade': 'A+', 'credits': 1}
    ]
    
    r23_sgpa = calculator.calculate_sgpa(r23_subjects, "R23")
    print(f"R23 SGPA: {r23_sgpa}")
    
    # Test data for R20 student
    r20_subjects = [
        {'code': 'CS101', 'subject': 'Mathematics', 'grade': 'A', 'credits': 4},
        {'code': 'CS102', 'subject': 'Programming', 'grade': 'O', 'credits': 4},
        {'code': 'CS103', 'subject': 'Programming Lab', 'grade': 'A+', 'credits': 1.5}
    ]
    
    r20_sgpa = calculator.calculate_sgpa(r20_subjects, "R20")
    print(f"R20 SGPA: {r20_sgpa}")
