from flask import Flask, request, jsonify, session
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
import mysql.connector
from mysql.connector import Error
import os
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import json
import base64
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = 'RatikaSterlingSchool'  # Change this in production
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
app.config['SECRET_KEY'] = 'RatikaSterlingSchoolSession'  # For session management
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
jwt = JWTManager(app)

# Enable CORS - temporarily open for testing
CORS(app, origins="*")

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Update with your MySQL password
    'database': 'mini_project_db'
}

# Global storage for filtered students (temporary solution)
filtered_students_cache = {}

# File upload configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'temp_attachments')
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx'}

# Create upload directory if it doesn't exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Email configuration (for sending emails)
EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'rakshita.ganjewar@cumminscollege.in',  # Update with your email
    'sender_password': 'nfmw kbru fhvp guqx'   # Update with your app password
}

# Sample users for authentication (in production, use database)
USERS = {
    'admin1': {
        'password': 'admin123',
        'name': 'Admin User 1',
        'role': 'College Authority',
        'email': 'admin1@college.edu'
    },
    'admin2': {
        'password': 'admin456',
        'name': 'Admin User 2',
        'role': 'Student Affairs',
        'email': 'admin2@college.edu'
    },
    'admin3': {
        'password': 'admin789',
        'name': 'Admin User 3',
        'role': 'Scholarship Coordinator',
        'email': 'admin3@college.edu'
    }
}

def get_db_connection():
    """Create and return database connection"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

# Test endpoint
@app.route('/api/test', methods=['GET', 'POST'])
def test_endpoint():
    return jsonify({'success': True, 'message': 'Backend is working!', 'method': request.method})

# File upload endpoint
@app.route('/api/upload-attachment', methods=['POST'])
@jwt_required()
def upload_attachment():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'}), 400
        
        if file and allowed_file(file.filename):
            # Create unique filename
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_")
            unique_filename = timestamp + filename
            
            # Save file
            file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
            file.save(file_path)
            
            return jsonify({
                'success': True,
                'message': 'File uploaded successfully',
                'filename': unique_filename,
                'original_name': filename,
                'file_path': file_path
            })
        else:
            return jsonify({
                'success': False, 
                'message': f'File type not allowed. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
            
    except Exception as e:
        print(f"File upload error: {e}")
        return jsonify({'success': False, 'message': f'Upload failed: {str(e)}'}), 500

# List uploaded attachments endpoint
@app.route('/api/list-attachments', methods=['GET'])
@jwt_required()
def list_attachments():
    try:
        files = []
        if os.path.exists(UPLOAD_FOLDER):
            for filename in os.listdir(UPLOAD_FOLDER):
                if os.path.isfile(os.path.join(UPLOAD_FOLDER, filename)):
                    # Get original filename (remove timestamp prefix)
                    original_name = filename.split('_', 2)[-1] if '_' in filename else filename
                    file_path = os.path.join(UPLOAD_FOLDER, filename)
                    file_size = os.path.getsize(file_path)
                    
                    files.append({
                        'filename': filename,
                        'original_name': original_name,
                        'size': file_size,
                        'size_mb': round(file_size / (1024 * 1024), 2)
                    })
        
        return jsonify({
            'success': True,
            'files': files,
            'count': len(files)
        })
        
    except Exception as e:
        print(f"List attachments error: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

# Delete attachment endpoint
@app.route('/api/delete-attachment/<filename>', methods=['DELETE'])
@jwt_required()
def delete_attachment(filename):
    try:
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            return jsonify({
                'success': True,
                'message': f'File {filename} deleted successfully'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'File not found'
            }), 404
            
    except Exception as e:
        print(f"Delete attachment error: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

# Test email endpoint
@app.route('/api/test-email', methods=['POST'])
@jwt_required()
def test_email():
    try:
        data = request.get_json()
        test_email = data.get('email', EMAIL_CONFIG['sender_email'])
        
        # Setup SMTP server
        server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
        server.starttls()
        server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
        
        # Create test email
        msg = MIMEMultipart()
        msg['From'] = EMAIL_CONFIG['sender_email']
        msg['To'] = test_email
        msg['Subject'] = "Test Email - Scholarship System"
        
        body = "This is a test email from the Scholarship Management System. If you receive this, email configuration is working correctly!"
        msg.attach(MIMEText(body, 'plain'))
        
        # Send email
        text = msg.as_string()
        server.sendmail(EMAIL_CONFIG['sender_email'], test_email, text)
        server.quit()
        
        return jsonify({
            'success': True,
            'message': f'Test email sent successfully to {test_email}'
        })
        
    except Exception as e:
        print(f"Test email error: {e}")
        return jsonify({
            'success': False,
            'message': f'Failed to send test email: {str(e)}'
        }), 500

# Test email with attachments endpoint
@app.route('/api/test-email-with-attachments', methods=['POST'])
@jwt_required()
def test_email_with_attachments():
    try:
        data = request.get_json()
        test_email = data.get('email')
        subject = data.get('subject')
        body = data.get('body')
        attachments = data.get('attachments', [])
        
        if not test_email or not subject or not body:
            return jsonify({'success': False, 'message': 'Email, subject and body are required'}), 400
        
        # Setup SMTP server
        server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
        server.starttls()
        server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
        
        # Create test email
        msg = MIMEMultipart()
        msg['From'] = EMAIL_CONFIG['sender_email']
        msg['To'] = test_email
        msg['Subject'] = subject
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Add attachments
        attached_files = []
        for attachment_filename in attachments:
            try:
                attachment_path = os.path.join(UPLOAD_FOLDER, attachment_filename)
                if os.path.exists(attachment_path):
                    with open(attachment_path, "rb") as attachment:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(attachment.read())
                    
                    encoders.encode_base64(part)
                    
                    # Get original filename (remove timestamp prefix)
                    original_name = attachment_filename.split('_', 2)[-1] if '_' in attachment_filename else attachment_filename
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename= {original_name}'
                    )
                    
                    msg.attach(part)
                    attached_files.append(original_name)
                else:
                    print(f"Attachment not found: {attachment_path}")
            except Exception as attach_error:
                print(f"Error attaching file {attachment_filename}: {attach_error}")
        
        # Send email
        text = msg.as_string()
        server.sendmail(EMAIL_CONFIG['sender_email'], test_email, text)
        server.quit()
        
        return jsonify({
            'success': True,
            'message': f'Test email sent successfully to {test_email}',
            'attachments_sent': attached_files,
            'attachment_count': len(attached_files)
        })
        
    except Exception as e:
        print(f"Test email with attachments error: {e}")
        return jsonify({
            'success': False,
            'message': f'Failed to send test email: {str(e)}'
        }), 500

# Authentication endpoints
@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'success': False, 'message': 'Username and password are required'}), 400
        
        # Debug logging
        print(f"Login attempt - Username: {username}, Password: {password}")
        print(f"Available users: {list(USERS.keys())}")
        print(f"User exists: {username in USERS}")
        if username in USERS:
            print(f"Expected password: {USERS[username]['password']}")
        
        # Check if user exists and password is correct
        if username in USERS and USERS[username]['password'] == password:
            # Create access token
            access_token = create_access_token(identity=username)
            
            return jsonify({
                'success': True,
                'token': access_token,
                'user': {
                    'username': username,
                    'name': USERS[username]['name'],
                    'role': USERS[username]['role'],
                    'email': USERS[username]['email']
                }
            })
        else:
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
            
    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@app.route('/api/auth/verify', methods=['GET'])
@jwt_required()
def verify_token():
    try:
        current_user = get_jwt_identity()
        if current_user in USERS:
            return jsonify({
                'success': True,
                'user': {
                    'username': current_user,
                    'name': USERS[current_user]['name'],
                    'role': USERS[current_user]['role'],
                    'email': USERS[current_user]['email']
                }
            })
        else:
            return jsonify({'success': False, 'message': 'User not found'}), 404
            
    except Exception as e:
        print(f"Token verification error: {e}")
        return jsonify({'success': False, 'message': 'Invalid token'}), 401

# Dashboard endpoints
@app.route('/api/dashboard/stats', methods=['GET'])
@jwt_required()
def get_dashboard_stats():
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        # Get total students
        cursor.execute("SELECT COUNT(*) as count FROM students")
        total_students = cursor.fetchone()['count']
        
        # Get scholarships awarded
        cursor.execute("SELECT COUNT(*) as count FROM scholarship_students")
        scholarships_awarded = cursor.fetchone()['count']
        
        # Get unique companies
        cursor.execute("SELECT COUNT(DISTINCT company_name) as count FROM scholarship_students")
        companies = cursor.fetchone()['count']
        
        # Get pending applications
        cursor.execute("SELECT COUNT(*) as count FROM scholarship_applications WHERE status = 'pending'")
        pending_applications = cursor.fetchone()['count']
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True,
            'totalStudents': total_students,
            'scholarshipsAwarded': scholarships_awarded,
            'companies': companies,
            'pendingApplications': pending_applications
        })
        
    except Exception as e:
        print(f"Dashboard stats error: {e}")
        return jsonify({'success': False, 'message': 'Failed to load dashboard data'}), 500

# Application endpoints
@app.route('/api/applications/submit', methods=['POST'])
@jwt_required()
def submit_application():
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['studentName', 'rollNo', 'admissionId', 'batch', 'cgpa', 'familyIncome']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'message': f'{field} is required'}), 400
        
        connection = get_db_connection()
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor()
        
        # Check if student exists
        cursor.execute("SELECT id FROM students WHERE roll_no = %s", (data['rollNo'],))
        student = cursor.fetchone()
        
        if not student:
            return jsonify({'success': False, 'message': 'Student not found in database'}), 404
        
        # Insert application
        insert_query = """
        INSERT INTO scholarship_applications 
        (student_id, name, roll_no, admission_id, batch, admission_year, company_name, 
         scholarship_type, amount, year_awarded, year_valid_till, basis, status, applied_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        current_year = datetime.now().year
        values = (
            student[0],
            data['studentName'],
            data['rollNo'],
            data['admissionId'],
            data['batch'],
            current_year,
            data.get('companyPreference', ''),
            'Pending',
            0,
            current_year,
            current_year + 1,
            data.get('reason', ''),
            'pending',
            datetime.now().date()
        )
        
        cursor.execute(insert_query, values)
        connection.commit()
        
        cursor.close()
        connection.close()
        
        return jsonify({'success': True, 'message': 'Application submitted successfully'})
        
    except Exception as e:
        print(f"Application submission error: {e}")
        return jsonify({'success': False, 'message': 'Failed to submit application'}), 500

@app.route('/api/applications/list', methods=['GET'])
@jwt_required()
def get_applications():
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        # Get all applications with student details
        query = """
        SELECT sa.*, s.current_cgpa, s.family_income
        FROM scholarship_applications sa
        JOIN students s ON sa.student_id = s.id
        ORDER BY sa.applied_date DESC
        """
        
        cursor.execute(query)
        applications = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return jsonify({'success': True, 'applications': applications})
        
    except Exception as e:
        print(f"Get applications error: {e}")
        return jsonify({'success': False, 'message': 'Failed to load applications'}), 500

@app.route('/api/applications/approve/<int:application_id>', methods=['POST'])
@jwt_required()
def approve_application(application_id):
    try:
        data = request.get_json()
        
        connection = get_db_connection()
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor()
        
        # Get application details
        cursor.execute("SELECT * FROM scholarship_applications WHERE id = %s", (application_id,))
        application = cursor.fetchone()
        
        if not application:
            return jsonify({'success': False, 'message': 'Application not found'}), 404
        
        # Update application status
        cursor.execute("UPDATE scholarship_applications SET status = 'approved' WHERE id = %s", (application_id,))
        
        # Add to scholarship_students table
        insert_query = """
        INSERT INTO scholarship_students 
        (student_id, name, roll_no, admission_id, batch, admission_year, company_name, 
         scholarship_type, amount, year_awarded, year_valid_till, basis)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        values = (
            application[1],  # student_id
            application[2],  # name
            application[3],  # roll_no
            application[4],  # admission_id
            application[5],  # batch
            application[6],  # admission_year
            data.get('companyName', application[7]),
            data.get('scholarshipType', application[8]),
            data.get('amount', application[9]),
            data.get('yearAwarded', application[10]),
            data.get('yearValidTill', application[11]),
            data.get('basis', application[12])
        )
        
        cursor.execute(insert_query, values)
        connection.commit()
        
        cursor.close()
        connection.close()
        
        return jsonify({'success': True, 'message': 'Application approved and student added to scholarships'})
        
    except Exception as e:
        print(f"Application approval error: {e}")
        return jsonify({'success': False, 'message': 'Failed to approve application'}), 500

# Email endpoints
@app.route('/api/email/filter-students', methods=['POST'])
@jwt_required()
def filter_eligible_students():
    try:
        data = request.get_json()
        
        connection = get_db_connection()
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        # Extract company criteria (all optional)
        company_name = data.get('companyName', 'Unknown Company')
        min_marks_10th = data.get('minMarks10th') if data.get('minMarks10th') else None
        min_marks_12th = data.get('minMarks12th') if data.get('minMarks12th') else None
        min_cgpa = data.get('minCGPA') if data.get('minCGPA') else None
        max_income = data.get('maxIncome') if data.get('maxIncome') else None
        
        # Call the stored procedure for 3-level filtering
        cursor.callproc('FilterEligibleStudents', [
            company_name,
            min_marks_10th,
            min_marks_12th, 
            min_cgpa,
            max_income
        ])
        
        # Fetch results from the procedure
        students = []
        for result in cursor.stored_results():
            students = result.fetchall()
        
        # Store filtered students in cache for email sending
        user_id = get_jwt_identity()
        filtered_students_cache[user_id] = {
            'students': students,
            'company_name': company_name
        }
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True, 
            'students': students,
            'count': len(students),
            'message': f'Found {len(students)} eligible students for {company_name}'
        })
        
    except Exception as e:
        print(f"Filter students error: {e}")
        return jsonify({'success': False, 'message': f'Failed to filter students: {str(e)}'}), 500

@app.route('/api/email/send', methods=['POST'])
@jwt_required()
def send_email():
    try:
        data = request.get_json()
        subject = data.get('subject')
        body = data.get('body')
        attachments = data.get('attachments', [])  # List of attachment filenames
        
        if not subject or not body:
            return jsonify({'success': False, 'message': 'Subject and body are required'}), 400
        
        # Get filtered students from cache
        user_id = get_jwt_identity()
        user_cache = filtered_students_cache.get(user_id, {})
        filtered_students = user_cache.get('students', [])
        company_name = user_cache.get('company_name', 'Unknown Company')
        
        if not filtered_students:
            return jsonify({'success': False, 'message': 'No eligible students found. Please filter students first.'}), 400
        
        # Extract email list
        email_list = []
        student_names = []
        
        for student in filtered_students:
            if student.get('personal_email'):
                email_list.append(student['personal_email'])
                student_names.append(student['name'])
        
        if not email_list:
            return jsonify({'success': False, 'message': 'No valid email addresses found'}), 400
        
        # Log the email sending attempt
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor()
                
                # Log each email sent
                for student in filtered_students:
                    if student.get('personal_email'):
                        cursor.execute("""
                            INSERT INTO notifications (student_id, message, is_read, created_at)
                            VALUES (%s, %s, %s, NOW())
                        """, (
                            student['id'],
                            f"Email sent from {company_name}: {subject}",
                            False
                        ))
                
                connection.commit()
                cursor.close()
                connection.close()
                
            except Exception as log_error:
                print(f"Logging error: {log_error}")
        
        # Send actual emails
        successful_sends = 0
        failed_sends = 0
        
        try:
            # Setup SMTP server
            server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
            server.starttls()
            server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
            
            for i, email in enumerate(email_list):
                try:
                    # Create email message
                    msg = MIMEMultipart()
                    msg['From'] = EMAIL_CONFIG['sender_email']
                    msg['To'] = email
                    msg['Subject'] = subject
                    
                    # Personalize email body with student name
                    student_name = student_names[i] if i < len(student_names) else "Student"
                    personalized_body = f"Dear {student_name},\n\n{body}\n\nBest regards,\nScholarship Team"
                    
                    msg.attach(MIMEText(personalized_body, 'plain'))
                    
                    # Add attachments
                    for attachment_filename in attachments:
                        try:
                            attachment_path = os.path.join(UPLOAD_FOLDER, attachment_filename)
                            if os.path.exists(attachment_path):
                                with open(attachment_path, "rb") as attachment:
                                    part = MIMEBase('application', 'octet-stream')
                                    part.set_payload(attachment.read())
                                
                                encoders.encode_base64(part)
                                
                                # Get original filename (remove timestamp prefix)
                                original_name = attachment_filename.split('_', 2)[-1] if '_' in attachment_filename else attachment_filename
                                part.add_header(
                                    'Content-Disposition',
                                    f'attachment; filename= {original_name}'
                                )
                                
                                msg.attach(part)
                            else:
                                print(f"Attachment not found: {attachment_path}")
                        except Exception as attach_error:
                            print(f"Error attaching file {attachment_filename}: {attach_error}")
                    
                    # Send email
                    text = msg.as_string()
                    server.sendmail(EMAIL_CONFIG['sender_email'], email, text)
                    successful_sends += 1
                    print(f"Email sent successfully to {email} ({student_name})")
                    
                except Exception as email_error:
                    failed_sends += 1
                    print(f"Failed to send email to {email}: {email_error}")
            
            server.quit()
            print(f"Email sending completed: {successful_sends} successful, {failed_sends} failed")
            
        except Exception as smtp_error:
            print(f"SMTP connection error: {smtp_error}")
            return jsonify({
                'success': False, 
                'message': f'Failed to connect to email server: {str(smtp_error)}'
            }), 500
        
        # Clean up temporary attachment files
        for attachment_filename in attachments:
            try:
                attachment_path = os.path.join(UPLOAD_FOLDER, attachment_filename)
                if os.path.exists(attachment_path):
                    os.remove(attachment_path)
                    print(f"Cleaned up attachment: {attachment_filename}")
            except Exception as cleanup_error:
                print(f"Error cleaning up {attachment_filename}: {cleanup_error}")
        
        # Clear cache data after sending
        if user_id in filtered_students_cache:
            del filtered_students_cache[user_id]
        
        return jsonify({
            'success': True, 
            'message': f'Email sending completed: {successful_sends} successful, {failed_sends} failed',
            'sentCount': successful_sends,
            'failedCount': failed_sends,
            'recipients': student_names[:5],  # Show first 5 names
            'totalRecipients': len(email_list)
        })
        
    except Exception as e:
        print(f"Send email error: {e}")
        return jsonify({'success': False, 'message': f'Failed to send email: {str(e)}'}), 500

# Debug endpoint to check filtered students
@app.route('/api/debug/filtered-students', methods=['GET'])
@jwt_required()
def debug_filtered_students():
    try:
        user_id = get_jwt_identity()
        user_cache = filtered_students_cache.get(user_id, {})
        filtered_students = user_cache.get('students', [])
        company_name = user_cache.get('company_name', 'Unknown Company')
        
        return jsonify({
            'success': True,
            'user_id': user_id,
            'company_name': company_name,
            'students_count': len(filtered_students),
            'students': filtered_students[:3] if filtered_students else []  # Show first 3 for debug
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# Status check endpoints
@app.route('/api/status/check', methods=['POST'])
@jwt_required()
def check_scholarship_status():
    try:
        data = request.get_json()
        print(f"Status check data received: {data}")
        
        connection = get_db_connection()
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        # Build search query
        search_conditions = []
        params = []
        
        if data.get('name'):
            search_conditions.append("s.name LIKE %s")
            params.append(f"%{data['name']}%")
        
        if data.get('rollNo') or data.get('roll_no'):
            search_conditions.append("s.roll_no = %s")
            params.append(data.get('rollNo') or data.get('roll_no'))
        
        if data.get('batch'):
            search_conditions.append("s.batch = %s")
            params.append(data['batch'])
        
        if not search_conditions:
            return jsonify({'success': False, 'message': 'At least one search criteria is required'}), 400
        
        # Search in students table
        student_query = f"SELECT * FROM students s WHERE {' AND '.join(search_conditions)}"
        print(f"Student query: {student_query}")
        print(f"Student params: {params}")
        cursor.execute(student_query, params)
        student = cursor.fetchone()
        print(f"Student found: {student}")
        
        if not student:
            return jsonify({'success': False, 'message': 'Student not found'}), 404
        
        # Check if student has scholarship
        scholarship_query = "SELECT * FROM scholarship_students WHERE student_id = %s"
        print(f"Scholarship query: {scholarship_query}")
        print(f"Student ID: {student['id']}")
        cursor.execute(scholarship_query, (student['id'],))
        scholarship = cursor.fetchone()
        print(f"Scholarship found: {scholarship}")
        
        cursor.close()
        connection.close()
        
        if scholarship:
            return jsonify({
                'success': True,
                'found': True,
                'student': student,
                'scholarship': scholarship
            })
        else:
            return jsonify({
                'success': True,
                'found': False,
                'student': student
            })
        
    except Exception as e:
        print(f"Status check error: {e}")
        return jsonify({'success': False, 'message': 'Failed to check status'}), 500

# Clean Database endpoints
@app.route('/database/preview-cleanup', methods=['POST'])
@jwt_required()
def preview_cleanup():
    """Preview students who will be deleted from database"""
    try:
        data = request.get_json()
        cleanup_type = data.get('type')  # 'passed_out' or 'specific'
        
        connection = get_db_connection()
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        if cleanup_type == 'passed_out':
            cutoff_date = data.get('cutoff_date', '2023-01-01')
            
            # Call stored procedure to preview passed out students
            cursor.callproc('PreviewPassedOutStudents', [cutoff_date])
            
            # Fetch results from the procedure
            students = []
            for result in cursor.stored_results():
                students = result.fetchall()
            
            return jsonify({
                'success': True, 
                'students': students,
                'count': len(students),
                'type': 'passed_out',
                'cutoff_date': cutoff_date
            })
            
        elif cleanup_type == 'specific':
            batch = data.get('batch')
            roll_no = data.get('roll_no')
            
            if not batch or not roll_no:
                return jsonify({'success': False, 'message': 'Batch and Roll No are required'}), 400
            
            # Call stored procedure to preview specific student
            cursor.callproc('PreviewSpecificStudent', [batch, roll_no])
            
            # Fetch results from the procedure
            students = []
            for result in cursor.stored_results():
                students = result.fetchall()
            
            return jsonify({
                'success': True, 
                'students': students,
                'count': len(students),
                'type': 'specific',
                'batch': batch,
                'roll_no': roll_no
            })
        
        else:
            return jsonify({'success': False, 'message': 'Invalid cleanup type'}), 400
            
    except Error as e:
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals():
            connection.close()

@app.route('/database/execute-cleanup', methods=['POST'])
@jwt_required()
def execute_cleanup():
    """Execute database cleanup - delete students and move to ex_students"""
    try:
        data = request.get_json()
        cleanup_type = data.get('type')  # 'passed_out' or 'specific'
        
        connection = get_db_connection()
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor()
        
        if cleanup_type == 'passed_out':
            cutoff_date = data.get('cutoff_date', '2023-01-01')
            
            # Call stored procedure to delete passed out students
            # The trigger will automatically move them to ex_students
            cursor.callproc('DeletePassedOutStudents', [cutoff_date, 0])
            
            # Get the output parameter (deleted count)
            cursor.execute("SELECT @_DeletePassedOutStudents_1 as deleted_count")
            result = cursor.fetchone()
            deleted_count = result[0] if result else 0
            
            connection.commit()
            
            return jsonify({
                'success': True, 
                'message': f'Successfully cleaned {deleted_count} passed out students',
                'deleted_count': deleted_count,
                'type': 'passed_out',
                'cutoff_date': cutoff_date
            })
            
        elif cleanup_type == 'specific':
            batch = data.get('batch')
            roll_no = data.get('roll_no')
            
            if not batch or not roll_no:
                return jsonify({'success': False, 'message': 'Batch and Roll No are required'}), 400
            
            # Call stored procedure to delete specific student
            # The trigger will automatically move them to ex_students
            cursor.callproc('DeleteSpecificStudent', [batch, roll_no, 0])
            
            # Get the output parameter (deleted count)
            cursor.execute("SELECT @_DeleteSpecificStudent_2 as deleted_count")
            result = cursor.fetchone()
            deleted_count = result[0] if result else 0
            
            connection.commit()
            
            if deleted_count > 0:
                return jsonify({
                    'success': True, 
                    'message': f'Successfully deleted student {batch}-{roll_no}',
                    'deleted_count': deleted_count,
                    'type': 'specific',
                    'batch': batch,
                    'roll_no': roll_no
                })
            else:
                return jsonify({
                    'success': False, 
                    'message': f'Student {batch}-{roll_no} not found',
                    'deleted_count': 0
                })
        
        else:
            return jsonify({'success': False, 'message': 'Invalid cleanup type'}), 400
            
    except Error as e:
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals():
            connection.close()

@app.route('/database/scholarship-statistics', methods=['GET'])
@jwt_required()
def get_scholarship_statistics():
    """Get comprehensive scholarship statistics including ex-students"""
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        # Get total scholarship impact using our view
        cursor.execute("SELECT * FROM total_scholarship_impact")
        impact_stats = cursor.fetchone()
        
        # Get current students with scholarships
        cursor.execute("""
            SELECT COUNT(*) as current_students, 
                   COALESCE(SUM(amount), 0) as current_amount
            FROM scholarship_students
        """)
        current_stats = cursor.fetchone()
        
        # Get ex-students with scholarships
        cursor.execute("""
            SELECT COUNT(*) as ex_students, 
                   COALESCE(SUM(scholarship_amount), 0) as ex_amount
            FROM ex_students 
            WHERE had_scholarship = 'Yes'
        """)
        ex_stats = cursor.fetchone()
        
        # Get company-wise breakdown
        cursor.execute("""
            SELECT 
                COALESCE(company_name, 'Unknown') as company,
                'Current' as student_type,
                COUNT(*) as students,
                SUM(amount) as total_amount
            FROM scholarship_students 
            GROUP BY company_name
            
            UNION ALL
            
            SELECT 
                COALESCE(scholarship_company, 'Unknown') as company,
                'Ex-Student' as student_type,
                COUNT(*) as students,
                SUM(scholarship_amount) as total_amount
            FROM ex_students 
            WHERE had_scholarship = 'Yes'
            GROUP BY scholarship_company
            
            ORDER BY company, student_type
        """)
        company_breakdown = cursor.fetchall()
        
        return jsonify({
            'success': True,
            'total_impact': impact_stats,
            'current_students': current_stats,
            'ex_students': ex_stats,
            'company_breakdown': company_breakdown
        })
        
    except Error as e:
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals():
            connection.close()

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'message': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'message': 'Internal server error'}), 500

if __name__ == '__main__':
    # Create scholarship_applications table if it doesn't exist
    try:
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            
            create_applications_table = """
            CREATE TABLE IF NOT EXISTS scholarship_applications (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT,
                name VARCHAR(100),
                roll_no VARCHAR(20),
                admission_id VARCHAR(20),
                batch VARCHAR(10),
                admission_year INT,
                company_name VARCHAR(100),
                scholarship_type VARCHAR(50),
                amount DECIMAL(10,2),
                year_awarded INT,
                year_valid_till INT,
                basis VARCHAR(200),
                status ENUM('pending', 'approved', 'rejected') DEFAULT 'pending',
                applied_date DATE,
                FOREIGN KEY (student_id) REFERENCES students(id)
            )
            """
            
            cursor.execute(create_applications_table)
            connection.commit()
            cursor.close()
            connection.close()
            print("Database tables initialized successfully")
            
    except Exception as e:
        print(f"Database initialization error: {e}")
    
    app.run(debug=True, host='0.0.0.0', port=5000) 