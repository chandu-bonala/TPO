#!/usr/bin/env python3
"""
Enhanced CGPA Calculator for JNTUK R23 and R20 Regulations
Version: 2.0 - Optimized with Advanced Error Handling and Accuracy Improvements
"""

import re
import logging
from typing import List, Dict, Any, Tuple, Optional, Union
from functools import lru_cache
from dataclasses import dataclass
from enum import Enum

# Setup logging
logger = logging.getLogger(__name__)

class Regulation(Enum):
    """Enum for different regulations"""
    R23 = "R23"
    R20 = "R20"
    R19 = "R19"
    R16 = "R16"

@dataclass
class SubjectResult:
    """Data class for subject result with validation"""
    subject_code: str
    subject_name: str
    grade: str
    credits: float
    grade_points: float
    
    def __post_init__(self):
        """Validate subject result data"""
        if not isinstance(self.credits, (int, float)) or self.credits < 0:
            raise ValueError(f"Invalid credits: {self.credits}")
        if not isinstance(self.grade_points, (int, float)) or self.grade_points < 0:
            raise ValueError(f"Invalid grade points: {self.grade_points}")

@dataclass
class CGPAResult:
    """Data class for CGPA calculation result"""
    sgpa: float
    cgpa: float
    total_credits: float
    total_grade_points: float
    subjects_count: int
    regulation: str
    calculation_status: str
    validation_errors: List[str]
    
class EnhancedJNTUKCGPACalculator:
    """
    Enhanced CGPA Calculator with improved accuracy, error handling, and validation
    """
    
    def __init__(self):
        # Enhanced grade points mapping with more comprehensive coverage
        self.grade_points_r23 = {
            'S': 10.0, 'A+': 9.0, 'A': 8.0, 'B+': 7.0, 'B': 6.0,
            'C+': 5.0, 'C': 4.0, 'D': 3.0, 'F': 0.0, 
            'MP': 0.0, 'ABSENT': 0.0, 'W': 0.0, 'I': 0.0,
            # Additional variations
            'O': 10.0,  # Sometimes used interchangeably with S
            'AB': 0.0,  # Abbreviation for ABSENT
            'WH': 0.0   # Withheld
        }
        
        self.grade_points_r20 = {
            'O': 10.0, 'A+': 9.0, 'A': 8.0, 'B+': 7.0, 'B': 6.0,
            'C': 5.0, 'D': 4.0, 'F': 0.0, 'MP': 0.0, 'ABSENT': 0.0, 
            'W': 0.0, 'I': 0.0,
            # Additional variations  
            'S': 10.0,  # Sometimes used interchangeably with O
            'AB': 0.0,  # Abbreviation for ABSENT
            'WH': 0.0   # Withheld
        }
        
        self.grade_points_r19 = {
            'O': 10.0, 'A+': 9.0, 'A': 8.0, 'B+': 7.0, 'B': 6.0,
            'C': 5.0, 'D': 4.0, 'F': 0.0, 'MP': 0.0, 'ABSENT': 0.0,
            'W': 0.0, 'I': 0.0, 'AB': 0.0, 'WH': 0.0
        }
        
        # Enhanced credit structure with more specific patterns
        self.credit_patterns = {
            'theory': {'credits': 3, 'patterns': ['theory', 'lecture', 'core', 'elective']},
            'practical': {'credits': 1, 'patterns': ['practical', 'lab', 'laboratory']},
            'project': {'credits': 6, 'patterns': ['project', 'dissertation', 'thesis']},
            'seminar': {'credits': 1, 'patterns': ['seminar', 'presentation']},
            'design': {'credits': 2, 'patterns': ['design', 'drawing']},
            'skill': {'credits': 1, 'patterns': ['skill', 'soft skill', 'communication']}
        }
        
        # Default credit values by regulation
        self.default_credits = {
            'R23': 3,
            'R20': 3, 
            'R19': 4,
            'R16': 4
        }
        
        # Common subject code patterns for credit detection
        self.subject_code_patterns = {
            'theory': re.compile(r'^[A-Z]{2,4}\d{3,4}[A-Z]?$'),
            'practical': re.compile(r'^[A-Z]{2,4}\d{3,4}[LP]$'),
            'project': re.compile(r'^[A-Z]{2,4}\d{3,4}[PX]$')
        }
    
    @lru_cache(maxsize=128)
    def get_grade_points_mapping(self, regulation: str) -> Dict[str, float]:
        """Get grade points mapping for regulation with caching"""
        regulation_upper = regulation.upper()
        
        if regulation_upper == 'R23':
            return self.grade_points_r23
        elif regulation_upper == 'R20':
            return self.grade_points_r20
        elif regulation_upper == 'R19':
            return self.grade_points_r19
        else:
            # Default to R20 for unknown regulations
            logger.warning(f"Unknown regulation {regulation}, defaulting to R20")
            return self.grade_points_r20
    
    def detect_regulation_advanced(self, student_id: str, subjects: List[Dict[str, Any]] = None) -> str:
        """
        Advanced regulation detection with multiple fallback methods
        """
        try:
            if not student_id:
                return "R20"  # Default fallback
            
            student_id = str(student_id).strip().upper()
            
            # Method 1: Year prefix detection
            if len(student_id) >= 2:
                year_prefix = student_id[:2]
                
                year_mapping = {
                    '24': 'R23', '23': 'R23',  # 2023-24 and 2024-25 batches
                    '22': 'R20', '21': 'R20', '20': 'R20',  # 2020-22 batches
                    '19': 'R19', '18': 'R19',  # 2018-19 batches
                    '17': 'R16', '16': 'R16'   # 2016-17 batches
                }
                
                if year_prefix in year_mapping:
                    return year_mapping[year_prefix]
            
            # Method 2: Subject analysis (if subjects provided)
            if subjects:
                regulation = self._detect_regulation_from_subjects(subjects)
                if regulation:
                    return regulation
            
            # Method 3: Pattern-based detection
            # R23 pattern: typically starts with 23 or 24
            if re.match(r'^2[34][A-Z0-9]+', student_id):
                return 'R23'
            
            # R20 pattern: typically starts with 20, 21, 22
            elif re.match(r'^2[012][A-Z0-9]+', student_id):
                return 'R20'
            
            # R19 pattern: typically starts with 19, 18
            elif re.match(r'^1[89][A-Z0-9]+', student_id):
                return 'R19'
            
            # Fallback to R20
            return 'R20'
            
        except Exception as e:
            logger.warning(f"Error detecting regulation for {student_id}: {e}")
            return 'R20'
    
    def _detect_regulation_from_subjects(self, subjects: List[Dict[str, Any]]) -> Optional[str]:
        """Detect regulation from subject patterns"""
        try:
            # Look for regulation-specific subject codes or patterns
            for subject in subjects[:5]:  # Check first 5 subjects
                subject_code = subject.get('subject', '') or subject.get('subjectCode', '')
                subject_name = subject.get('subjectName', '') or subject.get('name', '')
                
                # R23 often has specific patterns
                if 'R23' in subject_code or 'R23' in subject_name:
                    return 'R23'
                elif 'R20' in subject_code or 'R20' in subject_name:
                    return 'R20'
            
            return None
        except Exception:
            return None
    
    def normalize_grade(self, grade: str) -> str:
        """
        Normalize grade with comprehensive cleaning and validation
        """
        if not grade:
            return 'F'
        
        # Convert to string and clean
        grade_str = str(grade).strip().upper()
        
        # Remove common prefixes/suffixes
        grade_str = re.sub(r'^(GRADE|GR|G)[\s:]*', '', grade_str)
        grade_str = re.sub(r'[\s]*$', '', grade_str)
        
        # Handle common variations
        grade_mappings = {
            'OUTSTANDING': 'O',
            'EXCELLENT': 'A+',
            'VERY GOOD': 'A',
            'GOOD': 'B+',
            'AVERAGE': 'B',
            'BELOW AVERAGE': 'C',
            'PASS': 'D',
            'FAIL': 'F',
            'MALPRACTICE': 'MP',
            'ABSENT': 'ABSENT',
            'WITHDRAW': 'W',
            'INCOMPLETE': 'I',
            'WITHHELD': 'WH'
        }
        
        # Check if it's a word description
        if grade_str in grade_mappings:
            return grade_mappings[grade_str]
        
        # Handle numeric grades (convert to letter grades)
        if grade_str.replace('.', '').isdigit():
            numeric_grade = float(grade_str)
            if numeric_grade >= 9.5:
                return 'O'
            elif numeric_grade >= 8.5:
                return 'A+'
            elif numeric_grade >= 7.5:
                return 'A'
            elif numeric_grade >= 6.5:
                return 'B+'
            elif numeric_grade >= 5.5:
                return 'B'
            elif numeric_grade >= 4.5:
                return 'C'
            elif numeric_grade >= 3.5:
                return 'D'
            else:
                return 'F'
        
        # Return as-is if it's already a standard grade
        return grade_str
    
    def estimate_credits_intelligent(self, subject: Dict[str, Any], regulation: str = 'R20') -> float:
        """
        Intelligent credit estimation based on subject information
        """
        try:
            # First, check if credits are explicitly provided
            credits = subject.get('credits', 0) or subject.get('credit', 0)
            if credits and isinstance(credits, (int, float)) and credits > 0:
                return float(credits)
            
            # Get subject information
            subject_code = str(subject.get('subject', '') or subject.get('subjectCode', '')).upper()
            subject_name = str(subject.get('subjectName', '') or subject.get('name', '')).lower()
            
            # Check subject code patterns
            if self.subject_code_patterns['practical'].match(subject_code):
                return 1.0
            elif self.subject_code_patterns['project'].match(subject_code):
                return 6.0
            
            # Check subject name patterns
            for pattern_type, pattern_info in self.credit_patterns.items():
                for pattern in pattern_info['patterns']:
                    if pattern in subject_name:
                        return float(pattern_info['credits'])
            
            # Default based on regulation
            return float(self.default_credits.get(regulation, 3))
            
        except Exception as e:
            logger.warning(f"Error estimating credits for subject {subject}: {e}")
            return 3.0  # Safe default
    
    def validate_subject_data(self, subject: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Comprehensive validation of subject data
        """
        errors = []
        
        # Check required fields
        if not subject.get('grade') and not subject.get('marks'):
            errors.append("Missing grade information")
        
        # Validate grade
        grade = self.normalize_grade(subject.get('grade', ''))
        if not grade:
            errors.append("Invalid or empty grade")
        
        # Validate subject identifier
        if not (subject.get('subject') or subject.get('subjectCode') or subject.get('subjectName')):
            errors.append("Missing subject identifier")
        
        # Check for reasonable credit values
        credits = subject.get('credits', 0)
        if credits and (not isinstance(credits, (int, float)) or credits < 0 or credits > 20):
            errors.append(f"Invalid credits value: {credits}")
        
        return len(errors) == 0, errors
    
    def calculate_sgpa_enhanced(self, 
                               subjects: List[Dict[str, Any]], 
                               regulation: str = 'R20',
                               student_id: str = None) -> CGPAResult:
        """
        Enhanced SGPA calculation with comprehensive error handling and validation
        """
        try:
            # Auto-detect regulation if student_id provided
            if student_id:
                detected_regulation = self.detect_regulation_advanced(student_id, subjects)
                if detected_regulation != regulation:
                    logger.info(f"Regulation auto-corrected from {regulation} to {detected_regulation} for {student_id}")
                    regulation = detected_regulation
            
            # Get grade points mapping
            grade_points_map = self.get_grade_points_mapping(regulation)
            
            # Validation
            validation_errors = []
            if not subjects:
                return CGPAResult(0.0, 0.0, 0.0, 0.0, 0, regulation, 'failed', ['No subjects provided'])
            
            # Process subjects
            processed_subjects = []
            total_credits = 0.0
            total_grade_points = 0.0
            valid_subjects_count = 0
            
            for i, subject in enumerate(subjects):
                try:
                    # Validate subject
                    is_valid, subject_errors = self.validate_subject_data(subject)
                    if not is_valid:
                        validation_errors.extend([f"Subject {i+1}: {err}" for err in subject_errors])
                        continue
                    
                    # Get and normalize grade
                    raw_grade = subject.get('grade', '')
                    normalized_grade = self.normalize_grade(raw_grade)
                    
                    # Get grade points
                    if normalized_grade not in grade_points_map:
                        logger.warning(f"Unknown grade '{normalized_grade}' for subject {i+1}, treating as F")
                        normalized_grade = 'F'
                    
                    grade_points = grade_points_map[normalized_grade]
                    
                    # Get credits
                    credits = self.estimate_credits_intelligent(subject, regulation)
                    
                    # Create subject result
                    subject_result = SubjectResult(
                        subject_code=subject.get('subject', '') or subject.get('subjectCode', f'SUB{i+1}'),
                        subject_name=subject.get('subjectName', '') or subject.get('name', ''),
                        grade=normalized_grade,
                        credits=credits,
                        grade_points=grade_points
                    )
                    
                    processed_subjects.append(subject_result)
                    
                    # Accumulate totals
                    total_credits += credits
                    total_grade_points += (grade_points * credits)
                    valid_subjects_count += 1
                    
                except Exception as e:
                    validation_errors.append(f"Subject {i+1}: Error processing - {str(e)}")
                    continue
            
            # Calculate SGPA
            if total_credits > 0:
                sgpa = round(total_grade_points / total_credits, 2)
                cgpa = sgpa  # For single semester, CGPA equals SGPA
                calculation_status = 'success'
            else:
                sgpa = 0.0
                cgpa = 0.0
                calculation_status = 'failed'
                validation_errors.append("No valid subjects with credits found")
            
            # Additional validation
            if sgpa > 10.0:
                validation_errors.append(f"Calculated SGPA ({sgpa}) exceeds maximum (10.0)")
                sgpa = min(sgpa, 10.0)
                cgpa = sgpa
            
            return CGPAResult(
                sgpa=sgpa,
                cgpa=cgpa,
                total_credits=total_credits,
                total_grade_points=total_grade_points,
                subjects_count=valid_subjects_count,
                regulation=regulation,
                calculation_status=calculation_status,
                validation_errors=validation_errors
            )
            
        except Exception as e:
            logger.error(f"Error in SGPA calculation: {e}", exc_info=True)
            return CGPAResult(0.0, 0.0, 0.0, 0.0, 0, regulation, 'error', [str(e)])
    
    def calculate_cgpa_multi_semester(self, 
                                    semester_data: List[Dict[str, Any]], 
                                    regulation: str = 'R20',
                                    student_id: str = None) -> CGPAResult:
        """
        Calculate CGPA across multiple semesters with enhanced accuracy
        """
        try:
            if not semester_data:
                return CGPAResult(0.0, 0.0, 0.0, 0.0, 0, regulation, 'failed', ['No semester data provided'])
            
            # Auto-detect regulation
            if student_id:
                regulation = self.detect_regulation_advanced(student_id)
            
            total_credits_all = 0.0
            total_grade_points_all = 0.0
            total_subjects = 0
            all_validation_errors = []
            semester_results = []
            
            for sem_index, semester in enumerate(semester_data):
                try:
                    subjects = semester.get('subjects', [])
                    if not subjects:
                        continue
                    
                    # Calculate SGPA for this semester
                    semester_result = self.calculate_sgpa_enhanced(subjects, regulation, student_id)
                    semester_results.append(semester_result)
                    
                    # Accumulate totals
                    total_credits_all += semester_result.total_credits
                    total_grade_points_all += semester_result.total_grade_points
                    total_subjects += semester_result.subjects_count
                    
                    # Collect validation errors
                    if semester_result.validation_errors:
                        all_validation_errors.extend([
                            f"Semester {sem_index + 1}: {err}" 
                            for err in semester_result.validation_errors
                        ])
                
                except Exception as e:
                    error_msg = f"Semester {sem_index + 1}: Error processing - {str(e)}"
                    all_validation_errors.append(error_msg)
                    logger.error(error_msg)
                    continue
            
            # Calculate overall CGPA
            if total_credits_all > 0:
                cgpa = round(total_grade_points_all / total_credits_all, 2)
                sgpa = cgpa  # Average SGPA
                calculation_status = 'success'
            else:
                cgpa = 0.0
                sgpa = 0.0
                calculation_status = 'failed'
                all_validation_errors.append("No valid semester data found")
            
            return CGPAResult(
                sgpa=sgpa,
                cgpa=cgpa,
                total_credits=total_credits_all,
                total_grade_points=total_grade_points_all,
                subjects_count=total_subjects,
                regulation=regulation,
                calculation_status=calculation_status,
                validation_errors=all_validation_errors
            )
            
        except Exception as e:
            logger.error(f"Error in multi-semester CGPA calculation: {e}", exc_info=True)
            return CGPAResult(0.0, 0.0, 0.0, 0.0, 0, regulation, 'error', [str(e)])
    
    def update_student_with_enhanced_cgpa(self, student_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update student data with enhanced CGPA calculation and comprehensive validation
        """
        try:
            # Create a copy to avoid modifying original
            enhanced_student = student_data.copy()
            
            # Get student information
            student_id = enhanced_student.get('student_id') or enhanced_student.get('register_number', '')
            
            # Get subjects data
            subjects = (enhanced_student.get('subjects', []) or 
                       enhanced_student.get('subjectGrades', []) or 
                       enhanced_student.get('subject_grades', []) or [])
            
            if not subjects:
                # No subjects to process
                enhanced_student.update({
                    'sgpa': 0.0,
                    'cgpa': 0.0,
                    'calculation_status': 'no_subjects',
                    'validation_errors': ['No subject data available'],
                    'regulation': 'Unknown'
                })
                return enhanced_student
            
            # Calculate CGPA
            cgpa_result = self.calculate_sgpa_enhanced(subjects, student_id=student_id)
            
            # Update student data with results
            enhanced_student.update({
                'sgpa': cgpa_result.sgpa,
                'cgpa': cgpa_result.cgpa,
                'total_credits': cgpa_result.total_credits,
                'total_grade_points': cgpa_result.total_grade_points,
                'subjects_processed': cgpa_result.subjects_count,
                'regulation': cgpa_result.regulation,
                'calculation_status': cgpa_result.calculation_status,
                'validation_errors': cgpa_result.validation_errors
            })
            
            # Add grade classification
            cgpa = cgpa_result.cgpa
            if cgpa >= 9.0:
                grade_classification = 'Outstanding'
            elif cgpa >= 8.0:
                grade_classification = 'Excellent'
            elif cgpa >= 7.0:
                grade_classification = 'Very Good'
            elif cgpa >= 6.0:
                grade_classification = 'Good'
            elif cgpa >= 5.0:
                grade_classification = 'Average'
            elif cgpa > 0:
                grade_classification = 'Below Average'
            else:
                grade_classification = 'No Grade'
            
            enhanced_student['grade_classification'] = grade_classification
            
            # Add calculation metadata
            enhanced_student['cgpa_calculation_metadata'] = {
                'calculated_at': logger.name,
                'regulation_detected': cgpa_result.regulation,
                'has_validation_errors': len(cgpa_result.validation_errors) > 0,
                'calculation_method': 'enhanced_sgpa'
            }
            
            return enhanced_student
            
        except Exception as e:
            logger.error(f"Error updating student CGPA: {e}", exc_info=True)
            # Return original data with error information
            student_data_copy = student_data.copy()
            student_data_copy.update({
                'sgpa': 0.0,
                'cgpa': 0.0,
                'calculation_status': 'error',
                'validation_errors': [str(e)]
            })
            return student_data_copy

# -----------------------------------------------------------------------------
# Backward Compatibility Functions
# -----------------------------------------------------------------------------

# Create instance for backward compatibility
enhanced_calculator = EnhancedJNTUKCGPACalculator()

def JNTUKCGPACalculator():
    """Backward compatibility function"""
    return enhanced_calculator

def update_student_with_correct_cgpa(student_data: Dict[str, Any]) -> Dict[str, Any]:
    """Backward compatibility function for student CGPA update"""
    return enhanced_calculator.update_student_with_enhanced_cgpa(student_data)

def calculate_cgpa_for_multiple_semesters(semester_data: List[Dict[str, Any]], 
                                        regulation: str = 'R20',
                                        student_id: str = None) -> float:
    """Backward compatibility function for multi-semester CGPA"""
    result = enhanced_calculator.calculate_cgpa_multi_semester(semester_data, regulation, student_id)
    return result.cgpa

# -----------------------------------------------------------------------------
# Utility Functions
# -----------------------------------------------------------------------------

def validate_cgpa_calculation(student_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Utility function to validate CGPA calculation for a student
    """
    result = enhanced_calculator.update_student_with_enhanced_cgpa(student_data)
    
    return {
        'student_id': result.get('student_id', 'Unknown'),
        'sgpa': result.get('sgpa', 0.0),
        'cgpa': result.get('cgpa', 0.0),
        'regulation': result.get('regulation', 'Unknown'),
        'calculation_status': result.get('calculation_status', 'unknown'),
        'validation_errors': result.get('validation_errors', []),
        'grade_classification': result.get('grade_classification', 'No Grade'),
        'subjects_processed': result.get('subjects_processed', 0)
    }

def get_regulation_statistics(students: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Get statistics about regulation detection and CGPA calculations
    """
    regulation_counts = {}
    calculation_status_counts = {}
    grade_distribution = {}
    total_students = len(students)
    
    for student in students:
        # Regulation distribution
        regulation = student.get('regulation', 'Unknown')
        regulation_counts[regulation] = regulation_counts.get(regulation, 0) + 1
        
        # Calculation status
        status = student.get('calculation_status', 'unknown')
        calculation_status_counts[status] = calculation_status_counts.get(status, 0) + 1
        
        # Grade classification
        classification = student.get('grade_classification', 'No Grade')
        grade_distribution[classification] = grade_distribution.get(classification, 0) + 1
    
    return {
        'total_students': total_students,
        'regulation_distribution': regulation_counts,
        'calculation_status_distribution': calculation_status_counts,
        'grade_classification_distribution': grade_distribution,
        'success_rate': round((calculation_status_counts.get('success', 0) / total_students) * 100, 2) if total_students > 0 else 0
    }

if __name__ == "__main__":
    # Test the enhanced calculator
    test_subjects = [
        {'subject': 'CS101', 'subjectName': 'Programming', 'grade': 'A+', 'credits': 3},
        {'subject': 'CS102L', 'subjectName': 'Programming Lab', 'grade': 'S', 'credits': 1},
        {'subject': 'MA101', 'subjectName': 'Mathematics', 'grade': 'A', 'credits': 3},
        {'subject': 'PH101', 'subjectName': 'Physics', 'grade': 'B+', 'credits': 3},
        {'subject': 'ENG101', 'subjectName': 'English', 'grade': 'A', 'credits': 3}
    ]
    
    test_student = {
        'student_id': '23B81A0101',
        'subjects': test_subjects
    }
    
    # Test enhanced calculation
    calculator = EnhancedJNTUKCGPACalculator()
    result = calculator.update_student_with_enhanced_cgpa(test_student)
    
    print("Enhanced CGPA Calculator Test:")
    print(f"Student ID: {result['student_id']}")
    print(f"SGPA: {result['sgpa']}")
    print(f"CGPA: {result['cgpa']}")
    print(f"Regulation: {result['regulation']}")
    print(f"Grade Classification: {result['grade_classification']}")
    print(f"Calculation Status: {result['calculation_status']}")
    print(f"Validation Errors: {result['validation_errors']}")
