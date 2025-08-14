"""
Training & Placement Logic Module
Handles CGPA calculation, regulation detection, and student filtering
"""

import json
import logging
from typing import Dict, List, Optional, Tuple
from collections import defaultdict

logger = logging.getLogger(__name__)

class TNPLogic:
    """Core logic for Training & Placement calculations"""
    
    def __init__(self):
        self.grade_points = {
            'O': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C': 5, 'F': 0, 'Ab': 0, 'MP': 0
        }
        
        # Credit structures for different regulations
        self.credit_structures = {
            'R23': {
                'semester_credits': [22, 22, 22, 22, 22, 22, 18, 16],  # Credits per semester
                'total_semesters': 8
            },
            'R20': {
                'semester_credits': [26, 23, 24, 24, 24, 21, 18, 12],  # Credits per semester  
                'total_semesters': 8
            },
            'R19': {
                'semester_credits': [26, 23, 24, 24, 24, 21, 18, 12],  # Credits per semester
                'total_semesters': 8
            },
            'R16': {
                'semester_credits': [26, 23, 24, 24, 24, 21, 18, 12],  # Credits per semester
                'total_semesters': 8
            }
        }
    
    def detect_regulation(self, student_id: str) -> str:
        """
        Detect regulation based on student ID pattern
        Format: YYBXXAXXXx where YY is year
        """
        try:
            if len(student_id) < 2:
                return 'R20'  # Default
                
            year_code = student_id[:2]
            year = int('20' + year_code)
            
            if year >= 2023:
                return 'R23'
            elif year >= 2020:
                return 'R20'
            elif year >= 2019:
                return 'R19'
            else:
                return 'R16'
                
        except (ValueError, IndexError):
            logger.warning(f"Could not detect regulation for student ID: {student_id}")
            return 'R20'  # Default fallback
    
    def process_duplicate_subjects(self, subjects: List[Dict]) -> List[Dict]:
        """
        Handle duplicate subjects by selecting the best grade
        Groups by subject code and keeps the best result
        """
        subject_groups = defaultdict(list)
        
        # Group subjects by subject code
        for subject in subjects:
            subject_code = subject.get('subject_code', '').strip()
            if subject_code:
                subject_groups[subject_code].append(subject)
        
        processed_subjects = []
        
        for subject_code, subject_list in subject_groups.items():
            if len(subject_list) == 1:
                # No duplicates, add as is
                processed_subjects.append(subject_list[0])
            else:
                # Multiple entries for same subject, select best grade
                best_subject = self.select_best_grade(subject_list)
                processed_subjects.append(best_subject)
                
                logger.info(f"Processed duplicate subject {subject_code}: "
                           f"kept grade {best_subject.get('grade')} from {len(subject_list)} attempts")
        
        return processed_subjects
    
    def select_best_grade(self, subject_list: List[Dict]) -> Dict:
        """
        Select the subject entry with the best grade
        """
        best_subject = subject_list[0]
        best_points = self.grade_points.get(best_subject.get('grade', 'F'), 0)
        
        for subject in subject_list[1:]:
            grade = subject.get('grade', 'F')
            points = self.grade_points.get(grade, 0)
            
            if points > best_points:
                best_subject = subject
                best_points = points
        
        return best_subject
    
    def calculate_cgpa_and_backlogs(self, student_data: Dict) -> Dict:
        """
        Calculate CGPA and count backlogs based on regulation
        Handles duplicate subjects automatically
        """
        student_id = student_data.get('student_id', '')
        regulation = self.detect_regulation(student_id)
        
        # Get all subjects for the student
        all_subjects = []
        semesters = student_data.get('semesters', {})
        
        for sem_num, sem_data in semesters.items():
            if isinstance(sem_data, dict) and 'subjects' in sem_data:
                for subject in sem_data['subjects']:
                    subject_with_sem = subject.copy()
                    subject_with_sem['semester'] = int(sem_num)
                    all_subjects.append(subject_with_sem)
        
        # Process duplicates - keep only best grades
        processed_subjects = self.process_duplicate_subjects(all_subjects)
        
        # Calculate CGPA
        total_credits = 0
        total_grade_points = 0
        backlogs = 0
        semester_sgpas = {}
        
        # Group processed subjects by semester
        semester_subjects = defaultdict(list)
        for subject in processed_subjects:
            sem_num = subject.get('semester', 1)
            semester_subjects[sem_num].append(subject)
        
        # Calculate semester-wise SGPA and overall CGPA
        for sem_num in sorted(semester_subjects.keys()):
            subjects = semester_subjects[sem_num]
            
            sem_credits = 0
            sem_grade_points = 0
            sem_backlogs = 0
            
            for subject in subjects:
                credits = float(subject.get('credits', 3))  # Default 3 credits
                grade = subject.get('grade', 'F').strip()
                
                grade_points = self.grade_points.get(grade, 0)
                
                sem_credits += credits
                sem_grade_points += (grade_points * credits)
                
                # Count backlogs (F, Ab, MP grades)
                if grade in ['F', 'Ab', 'MP']:
                    sem_backlogs += 1
                    backlogs += 1
            
            # Calculate semester SGPA
            if sem_credits > 0:
                semester_sgpas[sem_num] = round(sem_grade_points / sem_credits, 2)
            else:
                semester_sgpas[sem_num] = 0.0
            
            total_credits += sem_credits
            total_grade_points += sem_grade_points
        
        # Calculate overall CGPA
        cgpa = round(total_grade_points / total_credits, 2) if total_credits > 0 else 0.0
        
        # Determine eligibility based on regulation rules
        eligible = self.determine_eligibility(cgpa, backlogs, regulation)
        
        return {
            'student_id': student_id,
            'regulation': regulation,
            'cgpa': cgpa,
            'backlogs': backlogs,
            'semester_sgpas': semester_sgpas,
            'total_credits': total_credits,
            'total_subjects': len(processed_subjects),
            'eligible': eligible,
            'duplicate_subjects_processed': len(all_subjects) - len(processed_subjects)
        }
    
    def determine_eligibility(self, cgpa: float, backlogs: int, regulation: str) -> bool:
        """
        Determine placement eligibility based on regulation-specific criteria
        """
        if regulation == 'R23':
            # R23 criteria: CGPA >= 6.5 and backlogs <= 2
            return cgpa >= 6.5 and backlogs <= 2
        elif regulation in ['R20', 'R19']:
            # R20/R19 criteria: CGPA >= 6.0 and backlogs <= 3
            return cgpa >= 6.0 and backlogs <= 3
        else:
            # R16 and older: CGPA >= 6.0 and backlogs <= 5
            return cgpa >= 6.0 and backlogs <= 5
    
    def filter_students_by_range(self, students_data: Dict, start_reg: str, end_reg: str) -> List[Dict]:
        """
        Filter students by register number range
        """
        filtered_students = []
        
        for student_id, student_data in students_data.items():
            if start_reg <= student_id <= end_reg:
                # Calculate CGPA and backlogs with duplicate handling
                student_result = self.calculate_cgpa_and_backlogs(student_data)
                
                # Add additional student info
                student_result.update({
                    'name': student_data.get('name', 'N/A'),
                    'branch': student_data.get('branch', 'N/A'),
                    'year': student_data.get('year', 'N/A'),
                    'section': student_data.get('section', 'N/A')
                })
                
                filtered_students.append(student_result)
        
        return sorted(filtered_students, key=lambda x: x['student_id'])
    
    def apply_filters(self, students: List[Dict], min_cgpa: Optional[float] = None, 
                     max_backlogs: Optional[int] = None, eligibility: Optional[str] = None) -> List[Dict]:
        """
        Apply additional filters to student list
        """
        filtered = students.copy()
        
        if min_cgpa is not None:
            filtered = [s for s in filtered if s['cgpa'] >= min_cgpa]
        
        if max_backlogs is not None:
            filtered = [s for s in filtered if s['backlogs'] <= max_backlogs]
        
        if eligibility == 'eligible':
            filtered = [s for s in filtered if s['eligible']]
        elif eligibility == 'not_eligible':
            filtered = [s for s in filtered if not s['eligible']]
        
        return filtered
    
    def get_cgpa_range(self, students: List[Dict]) -> Dict:
        """
        Get CGPA statistics for the student list
        """
        if not students:
            return {'min': 0, 'max': 0, 'avg': 0, 'count': 0}
        
        cgpas = [s['cgpa'] for s in students]
        
        return {
            'min': round(min(cgpas), 2),
            'max': round(max(cgpas), 2),
            'avg': round(sum(cgpas) / len(cgpas), 2),
            'count': len(students)
        }
    
    def get_backlog_distribution(self, students: List[Dict]) -> Dict:
        """
        Get backlog distribution statistics
        """
        backlog_counts = defaultdict(int)
        
        for student in students:
            backlogs = student['backlogs']
            backlog_counts[backlogs] += 1
        
        return dict(backlog_counts)
    
    def generate_summary_report(self, students: List[Dict]) -> Dict:
        """
        Generate comprehensive summary report
        """
        if not students:
            return {
                'total_students': 0,
                'eligible_count': 0,
                'cgpa_stats': {'min': 0, 'max': 0, 'avg': 0},
                'backlog_distribution': {},
                'regulation_distribution': {}
            }
        
        eligible_count = sum(1 for s in students if s['eligible'])
        cgpa_stats = self.get_cgpa_range(students)
        backlog_dist = self.get_backlog_distribution(students)
        
        regulation_dist = defaultdict(int)
        for student in students:
            regulation_dist[student['regulation']] += 1
        
        return {
            'total_students': len(students),
            'eligible_count': eligible_count,
            'eligibility_percentage': round((eligible_count / len(students)) * 100, 1),
            'cgpa_stats': cgpa_stats,
            'backlog_distribution': dict(backlog_dist),
            'regulation_distribution': dict(regulation_dist),
            'zero_backlogs': sum(1 for s in students if s['backlogs'] == 0),
            'duplicate_subjects_handled': sum(s.get('duplicate_subjects_processed', 0) for s in students)
        }
