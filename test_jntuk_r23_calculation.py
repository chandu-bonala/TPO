"""
Test cases for JNTUK R23 CGPA calculation
"""

from jntuk_r23_calculator import JNTUKR23Calculator

def test_r23_grade_points():
    """Test R23 grade point mapping from marks"""
    calc = JNTUKR23Calculator()
    
    # Test marks to grade points
    assert calc.get_grade_point(marks=95) == 10.0  # S grade
    assert calc.get_grade_point(marks=85) == 9.0   # A grade
    assert calc.get_grade_point(marks=75) == 8.0   # B grade
    assert calc.get_grade_point(marks=65) == 7.0   # C grade
    assert calc.get_grade_point(marks=55) == 6.0   # D grade
    assert calc.get_grade_point(marks=45) == 5.0   # E grade
    assert calc.get_grade_point(marks=35) == 0.0   # F grade
    
    # Test letter grades
    assert calc.get_grade_point(grade='S') == 10.0
    assert calc.get_grade_point(grade='A') == 9.0
    assert calc.get_grade_point(grade='F') == 0.0
    
    print("✓ R23 grade point mapping tests passed")

def test_r23_sgpa_calculation():
    """Test R23 SGPA calculation using the worked example"""
    calc = JNTUKR23Calculator()
    
    semester_subjects = [
        {'credits': 4, 'grade': 'A'},  # 4 × 9 = 36
        {'credits': 3, 'grade': 'B'},  # 3 × 8 = 24
        {'credits': 3, 'grade': 'C'},  # 3 × 7 = 21
        {'credits': 2, 'grade': 'S'},  # 2 × 10 = 20
        {'credits': 2, 'grade': 'F'}   # 2 × 0 = 0
    ]
    
    sgpa, total_credits = calc.calculate_sgpa(semester_subjects)
    assert total_credits == 14
    assert sgpa == 7.21  # (36 + 24 + 21 + 20) / 14 = 7.21
    
    print("✓ R23 SGPA calculation test passed")

def test_r23_cgpa_calculation():
    """Test R23 CGPA calculation using the worked example"""
    calc = JNTUKR23Calculator()
    
    semester_results = [
        {'sgpa': 7.21, 'credits': 20},
        {'sgpa': 7.50, 'credits': 22},
        {'sgpa': 8.10, 'credits': 22},
        {'sgpa': 7.80, 'credits': 20},
        {'sgpa': 8.00, 'credits': 20},
        {'sgpa': 8.20, 'credits': 20},
        {'sgpa': 7.90, 'credits': 20},
        {'sgpa': 8.10, 'credits': 18}
    ]
    
    cgpa = calc.calculate_cgpa(semester_results)
    print(f"Calculated CGPA: {cgpa}")
    
    # Calculate percentage
    percentage = calc.convert_cgpa_to_percentage(cgpa)
    print(f"Percentage: {percentage}%")
    
    # Test eligibility
    assert calc.is_eligible_for_placements(cgpa=7.5, backlogs=2) == True
    assert calc.is_eligible_for_placements(cgpa=5.9, backlogs=0) == False
    assert calc.is_eligible_for_placements(cgpa=8.0, backlogs=4) == False
    
    print("✓ R23 CGPA calculation and eligibility tests passed")

if __name__ == '__main__':
    print("Running JNTUK R23 calculation tests...")
    test_r23_grade_points()
    test_r23_sgpa_calculation()
    test_r23_cgpa_calculation()
    print("\nAll R23 tests passed successfully!")
