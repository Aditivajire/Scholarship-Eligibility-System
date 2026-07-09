-- ========================================
-- ALL TRIGGERS USED IN DBMS PROJECT
-- ========================================
-- This file contains all triggers that are actively used in the application
-- Total: 6 Triggers

USE mini_project_db;

-- First ensure ex_students table has required columns for deletion trigger
ALTER TABLE ex_students 
ADD COLUMN IF NOT EXISTS had_scholarship ENUM('Yes', 'No') DEFAULT 'No' AFTER reason_for_leaving;

ALTER TABLE ex_students 
ADD COLUMN IF NOT EXISTS scholarship_company VARCHAR(100) DEFAULT NULL AFTER had_scholarship;

ALTER TABLE ex_students 
ADD COLUMN IF NOT EXISTS scholarship_amount DECIMAL(10,2) DEFAULT 0.00 AFTER scholarship_company;

ALTER TABLE ex_students 
ADD COLUMN IF NOT EXISTS deletion_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP AFTER scholarship_amount;

-- Drop all triggers if they exist
DROP TRIGGER IF EXISTS after_application_change;
DROP TRIGGER IF EXISTS after_scholarship_application_update;
DROP TRIGGER IF EXISTS after_application_status_change;
DROP TRIGGER IF EXISTS before_scholarship_student_insert;
DROP TRIGGER IF EXISTS after_scholarship_student_insert;
DROP TRIGGER IF EXISTS student_deletion_trigger;

-- Remove duplicate triggers
DROP TRIGGER IF EXISTS after_application_approved;
DROP TRIGGER IF EXISTS before_scholarship_insert;
DROP TRIGGER IF EXISTS after_scholarship_awarded;

DELIMITER //

-- ========================================
-- TRIGGER 1: after_application_change
-- ========================================
-- Event: INSERT on scholarship_applications
-- Fired when: New scholarship application is submitted (app.py line 428)
-- Purpose: Update application statistics

CREATE TRIGGER after_application_change
    AFTER INSERT ON scholarship_applications
    FOR EACH ROW
BEGIN
    -- Update scholarship statistics if table exists
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema = 'mini_project_db' AND table_name = 'scholarship_statistics') THEN
        UPDATE scholarship_statistics SET
            total_applications = (SELECT COUNT(*) FROM scholarship_applications),
            pending_applications = (SELECT COUNT(*) FROM scholarship_applications WHERE status = 'pending'),
            last_updated = CURRENT_TIMESTAMP
        WHERE id = 1;
    END IF;
END //

-- ========================================
-- TRIGGER 2: after_scholarship_application_update
-- ========================================
-- Event: UPDATE on scholarship_applications
-- Fired when: Application status is changed to 'approved' (app.py line 514)
-- Purpose: Automatically add approved students to scholarship_students table

CREATE TRIGGER after_scholarship_application_update
    AFTER UPDATE ON scholarship_applications
    FOR EACH ROW
BEGIN
    -- When application is approved, add to scholarship_students
    IF OLD.status = 'pending' AND NEW.status = 'approved' THEN
        -- Check if student doesn't already have this scholarship
        IF NOT EXISTS (
            SELECT 1 FROM scholarship_students
            WHERE student_id = NEW.student_id
            AND company_name = NEW.company_name 
            AND year_awarded = NEW.year_awarded
        ) THEN
            INSERT INTO scholarship_students (
                student_id, name, roll_no, admission_id, batch, admission_year,
                company_name, scholarship_type, amount, year_awarded, year_valid_till, basis
            ) VALUES (
                NEW.student_id, NEW.name, NEW.roll_no, NEW.admission_id, NEW.batch, NEW.admission_year,
                NEW.company_name, NEW.scholarship_type, NEW.amount, NEW.year_awarded, NEW.year_valid_till, NEW.basis
            );
        END IF;
    END IF;
END //

-- ========================================
-- TRIGGER 3: after_application_status_change
-- ========================================
-- Event: UPDATE on scholarship_applications
-- Fired when: Any application status changes (app.py line 514)
-- Purpose: Log all status changes for audit trail

CREATE TRIGGER after_application_status_change
    AFTER UPDATE ON scholarship_applications
    FOR EACH ROW
BEGIN
    -- Log status changes if application_logs table exists
    IF OLD.status != NEW.status THEN
        IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema = 'mini_project_db' AND table_name = 'application_logs') THEN
            INSERT INTO application_logs (
                application_id, student_id, action, old_status, new_status, notes
            ) VALUES (
                NEW.id, NEW.student_id, 'STATUS_CHANGE', OLD.status, NEW.status,
                CONCAT('Status changed from ', OLD.status, ' to ', NEW.status)
            );
        END IF;
    END IF;
END //

-- ========================================
-- TRIGGER 4: before_scholarship_student_insert
-- ========================================
-- Event: INSERT on scholarship_students
-- Fired when: New scholarship is awarded (app.py line 539)
-- Purpose: Validate scholarship data before insertion

CREATE TRIGGER before_scholarship_student_insert
    BEFORE INSERT ON scholarship_students
    FOR EACH ROW
BEGIN
    DECLARE v_student_exists INT DEFAULT 0;
    DECLARE v_duplicate_count INT DEFAULT 0;
    
    -- Check if student exists
    SELECT COUNT(*) INTO v_student_exists
    FROM students WHERE id = NEW.student_id;
    
    IF v_student_exists = 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Student does not exist';
    END IF;
    
    -- Check for duplicate scholarships
    SELECT COUNT(*) INTO v_duplicate_count
    FROM scholarship_students
    WHERE student_id = NEW.student_id
    AND company_name = NEW.company_name
    AND year_awarded = NEW.year_awarded;
    
    IF v_duplicate_count > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Duplicate scholarship for same company and year';
    END IF;
    
    -- Set default values if NULL
    IF NEW.year_awarded IS NULL THEN
        SET NEW.year_awarded = YEAR(CURDATE());
    END IF;
    
    IF NEW.year_valid_till IS NULL THEN
        SET NEW.year_valid_till = NEW.year_awarded + 1;
    END IF;
    
    -- Validate amount
    IF NEW.amount <= 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Scholarship amount must be positive';
    END IF;
END //

-- ========================================
-- TRIGGER 5: after_scholarship_student_insert
-- ========================================
-- Event: INSERT on scholarship_students
-- Fired when: New scholarship is awarded (app.py line 539)
-- Purpose: Update scholarship statistics and summaries

CREATE TRIGGER after_scholarship_student_insert
    AFTER INSERT ON scholarship_students
    FOR EACH ROW
BEGIN
    DECLARE v_total_students INT DEFAULT 0;
    DECLARE v_total_amount DECIMAL(15,2) DEFAULT 0;
    
    -- Calculate totals for this company
    SELECT COUNT(*), COALESCE(SUM(amount), 0)
    INTO v_total_students, v_total_amount
    FROM scholarship_students
    WHERE company_name = NEW.company_name;
    
    -- Update scholarship summary if table exists
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema = 'mini_project_db' AND table_name = 'scholarship_summary') THEN
        INSERT INTO scholarship_summary (company_name, total_students, total_amount)
        VALUES (NEW.company_name, v_total_students, v_total_amount)
        ON DUPLICATE KEY UPDATE
            total_students = v_total_students,
            total_amount = v_total_amount;
    END IF;
END //

-- ========================================
-- TRIGGER 6: student_deletion_trigger
-- ========================================
-- Event: DELETE on students
-- Fired when: Students are deleted via clean database procedures (app.py lines 942, 968)
-- Purpose: Automatically move deleted students to ex_students table with scholarship tracking

CREATE TRIGGER student_deletion_trigger
    BEFORE DELETE ON students
    FOR EACH ROW
BEGIN
    DECLARE scholarship_exists INT DEFAULT 0;
    DECLARE scholarship_comp VARCHAR(100) DEFAULT NULL;
    DECLARE scholarship_amt DECIMAL(10,2) DEFAULT 0.00;
    
    -- Check if the student has/had a scholarship
    SELECT COUNT(*), 
           COALESCE(MAX(company_name), NULL),
           COALESCE(MAX(amount), 0.00)
    INTO scholarship_exists, scholarship_comp, scholarship_amt
    FROM scholarship_students 
    WHERE student_id = OLD.id;
    
    -- Insert the deleted student into ex_students table
    INSERT INTO ex_students (
        name, admission_id, roll_no, father_name, mother_name, parents_phone,
        personal_email, caste, admission_type, fees_paid, marks_12th, marks_10th,
        birth_date, address_village, address_city, current_cgpa, family_income,
        batch, year_of_leaving, reason_for_leaving, had_scholarship,
        scholarship_company, scholarship_amount, deletion_date
    ) VALUES (
        OLD.name, OLD.admission_id, OLD.roll_no, OLD.father_name, OLD.mother_name, OLD.parents_phone,
        OLD.personal_email, OLD.caste, OLD.admission_type, OLD.fees_paid, OLD.marks_12th, OLD.marks_10th,
        OLD.birth_date, OLD.address_village, OLD.address_city, OLD.current_cgpa, OLD.family_income,
        OLD.batch, YEAR(CURDATE()), 'Database Cleanup',
        CASE WHEN scholarship_exists > 0 THEN 'Yes' ELSE 'No' END,
        scholarship_comp, scholarship_amt, NOW()
    );
END //

DELIMITER ;

-- ========================================
-- VERIFICATION
-- ========================================
SELECT 'All 6 triggers created successfully!' as Status;

-- Show all triggers
SELECT 
    TRIGGER_NAME as 'Trigger Name',
    EVENT_MANIPULATION as 'Event',
    EVENT_OBJECT_TABLE as 'Table',
    ACTION_TIMING as 'Timing'
FROM information_schema.TRIGGERS 
WHERE TRIGGER_SCHEMA = 'mini_project_db'
ORDER BY EVENT_OBJECT_TABLE, EVENT_MANIPULATION, ACTION_TIMING;