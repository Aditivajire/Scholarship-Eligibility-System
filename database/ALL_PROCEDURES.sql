-- ========================================
-- ALL PROCEDURES USED IN DBMS PROJECT
-- ========================================
-- This file contains all stored procedures that are actively used in the application
-- Total: 5 Procedures

USE mini_project_db;

-- Drop all procedures if they exist
DROP PROCEDURE IF EXISTS FilterEligibleStudents;
DROP PROCEDURE IF EXISTS PreviewPassedOutStudents;
DROP PROCEDURE IF EXISTS PreviewSpecificStudent;
DROP PROCEDURE IF EXISTS DeletePassedOutStudents;
DROP PROCEDURE IF EXISTS DeleteSpecificStudent;

DELIMITER //

-- ========================================
-- PROCEDURE 1: FilterEligibleStudents
-- ========================================
-- Used in: app.py line 572
-- Endpoint: POST /api/email/filter-students
-- Purpose: 3-level filtering for scholarship eligibility

CREATE PROCEDURE FilterEligibleStudents(
    IN p_company_name VARCHAR(100),
    IN p_min_marks_10th DECIMAL(5,2),
    IN p_min_marks_12th DECIMAL(5,2),
    IN p_min_cgpa DECIMAL(3,2),
    IN p_max_family_income DECIMAL(10,2)
)
BEGIN
    -- Create temporary table to store results
    DROP TEMPORARY TABLE IF EXISTS temp_eligible_students;
    
    CREATE TEMPORARY TABLE temp_eligible_students (
        id INT,
        name VARCHAR(100),
        roll_no VARCHAR(20),
        admission_id VARCHAR(20),
        batch VARCHAR(10),
        current_cgpa DECIMAL(3,2),
        family_income DECIMAL(10,2),
        personal_email VARCHAR(100),
        marks_10th DECIMAL(5,2),
        marks_12th DECIMAL(5,2),
        caste VARCHAR(20),
        admission_type VARCHAR(20)
    );
    
    -- Insert eligible students based on 3-level filtering
    INSERT INTO temp_eligible_students
    SELECT 
        s.id,
        s.name,
        s.roll_no,
        s.admission_id,
        s.batch,
        s.current_cgpa,
        s.family_income,
        s.personal_email,
        s.marks_10th,
        s.marks_12th,
        s.caste,
        s.admission_type
    FROM students s
    WHERE 
        -- Level 1: Student should not already have a scholarship
        s.id NOT IN (
            SELECT DISTINCT student_id 
            FROM scholarship_students 
            WHERE student_id IS NOT NULL
        )
        
        -- Level 2: Allow both CAP and Spot students
        AND (
            s.admission_type = 'CAP'
            OR 
            s.admission_type = 'Spot'
        )
        
        -- Level 3: Company criteria (all optional - if NULL, no filtering applied)
        AND (p_min_marks_10th IS NULL OR s.marks_10th >= p_min_marks_10th)
        AND (p_min_marks_12th IS NULL OR s.marks_12th >= p_min_marks_12th)
        AND (p_min_cgpa IS NULL OR s.current_cgpa >= p_min_cgpa)
        AND (p_max_family_income IS NULL OR s.family_income <= p_max_family_income)
        
        -- Additional filters
        AND s.personal_email IS NOT NULL
        AND s.personal_email != ''
    
    ORDER BY s.current_cgpa DESC, s.name ASC;
    
    -- Return the filtered results
    SELECT * FROM temp_eligible_students;
    
    -- Clean up
    DROP TEMPORARY TABLE temp_eligible_students;
    
END //

-- ========================================
-- PROCEDURE 2: PreviewPassedOutStudents
-- ========================================
-- Used in: app.py line 871
-- Endpoint: POST /database/preview-cleanup (type: 'passed_out')
-- Purpose: Preview students who will be deleted based on cutoff date

CREATE PROCEDURE PreviewPassedOutStudents(
    IN cutoff_date DATE
)
BEGIN
    SELECT 
        id,
        name,
        roll_no,
        admission_id,
        batch,
        admission_type,
        current_cgpa,
        family_income,
        personal_email,
        -- Check if student has scholarship
        CASE 
            WHEN EXISTS (SELECT 1 FROM scholarship_students WHERE student_id = students.id) 
            THEN 'Yes' 
            ELSE 'No' 
        END as has_scholarship,
        -- Get scholarship company if exists
        (SELECT company_name FROM scholarship_students WHERE student_id = students.id LIMIT 1) as scholarship_company
    FROM students 
    WHERE DATE(created_at) < cutoff_date 
       OR (batch IN ('2020', '2021', '2022') AND cutoff_date >= '2024-01-01')
    ORDER BY batch ASC, name ASC;
END //

-- ========================================
-- PROCEDURE 3: PreviewSpecificStudent
-- ========================================
-- Used in: app.py line 894
-- Endpoint: POST /database/preview-cleanup (type: 'specific')
-- Purpose: Preview specific student by batch and roll number before deletion

CREATE PROCEDURE PreviewSpecificStudent(
    IN student_batch VARCHAR(10),
    IN student_roll_no VARCHAR(20)
)
BEGIN
    SELECT 
        id,
        name,
        roll_no,
        admission_id,
        batch,
        admission_type,
        current_cgpa,
        family_income,
        personal_email,
        -- Check if student has scholarship
        CASE 
            WHEN EXISTS (SELECT 1 FROM scholarship_students WHERE student_id = students.id) 
            THEN 'Yes' 
            ELSE 'No' 
        END as has_scholarship,
        -- Get scholarship company if exists
        (SELECT company_name FROM scholarship_students WHERE student_id = students.id LIMIT 1) as scholarship_company
    FROM students 
    WHERE batch = student_batch AND roll_no = student_roll_no;
END //

-- ========================================
-- PROCEDURE 4: DeletePassedOutStudents
-- ========================================
-- Used in: app.py line 942
-- Endpoint: POST /database/execute-cleanup (type: 'passed_out')
-- Purpose: Delete passed out students (trigger automatically moves to ex_students)

CREATE PROCEDURE DeletePassedOutStudents(
    IN cutoff_date DATE,
    OUT deleted_count INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET deleted_count = -1;
    END;
    
    START TRANSACTION;
    
    -- Count students to be deleted
    SELECT COUNT(*) INTO deleted_count
    FROM students 
    WHERE DATE(created_at) < cutoff_date 
       OR (batch IN ('2020', '2021', '2022') AND cutoff_date >= '2024-01-01');
    
    -- Delete students (trigger will automatically move them to ex_students)
    DELETE FROM students 
    WHERE DATE(created_at) < cutoff_date 
       OR (batch IN ('2020', '2021', '2022') AND cutoff_date >= '2024-01-01');
    
    COMMIT;
END //

-- ========================================
-- PROCEDURE 5: DeleteSpecificStudent
-- ========================================
-- Used in: app.py line 968
-- Endpoint: POST /database/execute-cleanup (type: 'specific')
-- Purpose: Delete specific student (trigger automatically moves to ex_students)

CREATE PROCEDURE DeleteSpecificStudent(
    IN student_batch VARCHAR(10),
    IN student_roll_no VARCHAR(20),
    OUT deleted_count INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET deleted_count = -1;
    END;
    
    START TRANSACTION;
    
    -- Count students to be deleted (should be 0 or 1)
    SELECT COUNT(*) INTO deleted_count
    FROM students 
    WHERE batch = student_batch AND roll_no = student_roll_no;
    
    -- Delete the specific student (trigger will automatically move to ex_students)
    DELETE FROM students 
    WHERE batch = student_batch AND roll_no = student_roll_no;
    
    COMMIT;
END //

DELIMITER ;

-- ========================================
-- VERIFICATION
-- ========================================
SELECT 'All 5 procedures created successfully!' as Status;

-- Show all procedures
SELECT 
    ROUTINE_NAME as 'Procedure Name',
    ROUTINE_TYPE as 'Type',
    CREATED as 'Created Date'
FROM information_schema.ROUTINES 
WHERE ROUTINE_SCHEMA = 'mini_project_db' 
AND ROUTINE_TYPE = 'PROCEDURE'
ORDER BY ROUTINE_NAME;