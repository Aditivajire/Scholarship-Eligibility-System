-- ========================================
-- ALL VIEWS USED IN DBMS PROJECT
-- ========================================
-- This file contains all views that are actively used in the application
-- Total: 1 View

USE mini_project_db;

-- Drop all views if they exist
DROP VIEW IF EXISTS total_scholarship_impact;

-- ========================================
-- VIEW 1: total_scholarship_impact
-- ========================================
-- Used in: app.py line 1018
-- Endpoint: GET /database/scholarship-statistics
-- Purpose: Show comprehensive scholarship statistics including ex-students

CREATE VIEW total_scholarship_impact AS
SELECT 
    'Total College Impact' as category,
    
    -- Total students helped (current + ex-students)
    (
        SELECT COUNT(*) FROM scholarship_students
    ) + (
        SELECT COUNT(*) FROM ex_students WHERE had_scholarship = 'Yes'
    ) as total_students_helped,
    
    -- Total scholarship amount distributed (current + ex-students)
    (
        SELECT COALESCE(SUM(amount), 0) FROM scholarship_students
    ) + (
        SELECT COALESCE(SUM(scholarship_amount), 0) FROM ex_students WHERE had_scholarship = 'Yes'
    ) as total_scholarship_amount,
    
    -- Total companies involved (current + ex-students)
    (
        SELECT COUNT(DISTINCT company_name) FROM (
            SELECT company_name FROM scholarship_students
            UNION
            SELECT scholarship_company as company_name FROM ex_students 
            WHERE had_scholarship = 'Yes' AND scholarship_company IS NOT NULL
        ) as combined_companies
    ) as total_companies_involved,
    
    -- Current active scholarships
    (
        SELECT COUNT(*) FROM scholarship_students
    ) as current_scholarships,
    
    -- Current scholarship amount
    (
        SELECT COALESCE(SUM(amount), 0) FROM scholarship_students
    ) as current_scholarship_amount,
    
    -- Ex-students who had scholarships
    (
        SELECT COUNT(*) FROM ex_students WHERE had_scholarship = 'Yes'
    ) as ex_students_with_scholarships,
    
    -- Total amount given to ex-students
    (
        SELECT COALESCE(SUM(scholarship_amount), 0) FROM ex_students WHERE had_scholarship = 'Yes'
    ) as ex_students_scholarship_amount,
    
    -- Last updated timestamp
    CURRENT_TIMESTAMP as last_updated;

-- ========================================
-- ADDITIONAL HELPER VIEWS (Optional)
-- ========================================

-- Company-wise scholarship breakdown view
DROP VIEW IF EXISTS company_scholarship_breakdown;

CREATE VIEW company_scholarship_breakdown AS
SELECT 
    COALESCE(company_name, 'Unknown') as company,
    'Current Students' as student_type,
    COUNT(*) as total_students,
    SUM(amount) as total_amount,
    AVG(amount) as average_amount,
    MIN(amount) as min_amount,
    MAX(amount) as max_amount
FROM scholarship_students 
GROUP BY company_name

UNION ALL

SELECT 
    COALESCE(scholarship_company, 'Unknown') as company,
    'Ex-Students' as student_type,
    COUNT(*) as total_students,
    SUM(scholarship_amount) as total_amount,
    AVG(scholarship_amount) as average_amount,
    MIN(scholarship_amount) as min_amount,
    MAX(scholarship_amount) as max_amount
FROM ex_students 
WHERE had_scholarship = 'Yes'
GROUP BY scholarship_company

ORDER BY company, student_type;

-- Batch-wise scholarship statistics
DROP VIEW IF EXISTS batch_scholarship_stats;

CREATE VIEW batch_scholarship_stats AS
SELECT 
    batch,
    'Current Students' as student_type,
    COUNT(*) as students_with_scholarships,
    SUM(amount) as total_scholarship_amount,
    AVG(amount) as average_scholarship_amount
FROM scholarship_students
GROUP BY batch

UNION ALL

SELECT 
    batch,
    'Ex-Students' as student_type,
    COUNT(*) as students_with_scholarships,
    SUM(scholarship_amount) as total_scholarship_amount,
    AVG(scholarship_amount) as average_scholarship_amount
FROM ex_students
WHERE had_scholarship = 'Yes'
GROUP BY batch

ORDER BY batch, student_type;

-- ========================================
-- VERIFICATION
-- ========================================
SELECT 'All views created successfully!' as Status;

-- Show all views
SELECT 
    TABLE_NAME as 'View Name',
    TABLE_COMMENT as 'Description',
    TABLE_ROWS as 'Estimated Rows'
FROM information_schema.TABLES 
WHERE TABLE_SCHEMA = 'mini_project_db' 
AND TABLE_TYPE = 'VIEW'
ORDER BY TABLE_NAME;

-- Test the main view
SELECT '=== TESTING MAIN VIEW ===' as test;
SELECT * FROM total_scholarship_impact;

-- Show sample data from helper views
SELECT '=== COMPANY BREAKDOWN SAMPLE ===' as test;
SELECT * FROM company_scholarship_breakdown LIMIT 5;

SELECT '=== BATCH STATISTICS SAMPLE ===' as test;
SELECT * FROM batch_scholarship_stats LIMIT 5;