# Scholarship Management System

A comprehensive web-based scholarship management system for college authorities to manage scholarship distribution and student applications.

## Features

### 🏠 Dashboard
- Overview statistics (total students, scholarships awarded, companies, pending applications)
- College information display
- Recent scholarship awards

### 📝 Student Application Management
- Submit new scholarship applications
- Capture student details (name, roll no, admission ID, batch, CGPA, family income, etc.)
- Store applications with 'pending' status

### ✅ Application Review
- View all pending scholarship applications
- Approve/reject applications
- Move approved students to scholarship_students table
- Update scholarship details

### 📧 Email Management
- **Two-step email process:**
  1. **Company Details Form:** Enter company name and eligibility criteria
  2. **Email Composition:** Filter eligible students and send emails
- Filter students based on:
  - 10th marks (minimum)
  - 12th marks (minimum)
  - CGPA (minimum)
  - Family income (maximum)
- Automatic filtering of students who already have scholarships
- Send emails to all eligible students

### 🔍 Status Check
- Search for students by name, roll number, or batch
- Check if student has received scholarship
- Add students to scholarship list if not found

### 👤 User Management
- 3 distinct authority logins (no registration)
- Profile display with name, post, and college email
- Secure authentication with JWT tokens

## Technology Stack

### Frontend
- **HTML5** - Structure
- **CSS3** - Styling with Bootstrap 5
- **JavaScript** - Client-side functionality
- **Bootstrap 5** - Responsive UI framework
- **Font Awesome** - Icons

### Backend
- **Python 3.8+** - Server-side logic
- **Flask** - Web framework
- **Flask-JWT-Extended** - Authentication
- **Flask-CORS** - Cross-origin resource sharing
- **MySQL Connector** - Database connectivity

### Database
- **MySQL** - Data storage
- **Tables:**
  - `students` - Student records
  - `scholarship_students` - Awarded scholarships
  - `scholarship_applications` - Pending applications
  - `ex_students` - Former students
  - `scholarship_summary` - Company statistics

## Project Structure

```
dbms_miniProject/
├── frontend/
│   ├── index.html          # Main application page
│   ├── login.html          # Login page
│   ├── css/
│   │   └── style.css       # Custom styles
│   └── js/
│       ├── main.js         # Main functionality
│       ├── auth.js         # Authentication
│       ├── dashboard.js    # Dashboard logic
│       └── scholarship.js  # Scholarship management
├── backend/
│   ├── app.py              # Flask application
│   └── requirements.txt    # Python dependencies
├── src/
│   └── dbms_miniProject/
│       ├── Main.java       # Original Java logic
│       └── create_db_and_tables.sql  # Database schema
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- MySQL Server
- Web browser

### Database Setup

1. **Install MySQL** and create a database:
```sql
CREATE DATABASE mini_project_db;
USE mini_project_db;
```

2. **Run the database schema** (from `src/dbms_miniProject/create_db_and_tables.sql`):
```bash
mysql -u root -p mini_project_db < src/dbms_miniProject/create_db_and_tables.sql
```

3. **Populate with sample data**:
```bash
mysql -u root -p mini_project_db < src/dbms_miniProject/sample_students.sql
```

### Backend Setup

1. **Navigate to backend directory**:
```bash
cd backend
```

2. **Create virtual environment**:
```bash
python -m venv venv
```

3. **Activate virtual environment**:
```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

4. **Install dependencies**:
```bash
pip install -r requirements.txt
```

5. **Update database configuration** in `app.py`:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'your_username',
    'password': 'your_password',
    'database': 'mini_project_db'
}
```

6. **Run the Flask application**:
```bash
python app.py
```

The backend will be available at `http://localhost:5000`

### Frontend Setup

1. **Navigate to frontend directory**:
```bash
cd frontend
```

2. **Open index.html** in a web browser or serve using a local server:
```bash
# Using Python
python -m http.server 8000

# Using Node.js (if installed)
npx http-server
```

The frontend will be available at `http://localhost:8000`

## Usage

### Login Credentials
The system comes with 3 pre-configured admin accounts:

1. **Username:** `admin1` | **Password:** `admin123`
2. **Username:** `admin2` | **Password:** `admin456`
3. **Username:** `admin3` | **Password:** `admin789`

### Workflow

1. **Login** with any admin credentials
2. **Dashboard** shows overview statistics
3. **Student Application** - Submit new applications
4. **Review Applications** - Approve/reject pending applications
5. **Send Email** - Filter and email eligible students
6. **Check Status** - Search for student scholarship status

### Email Process

1. Click **"Send Email"** tab
2. Fill **Company Details Form**:
   - Company name (required)
   - Eligibility criteria (all optional)
3. Click **"Filter Eligible Students"**
4. Review filtered students in left panel
5. Compose email in right panel
6. Click **"Send Email"** to send to all eligible students

## API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `GET /api/auth/verify` - Verify JWT token

### Dashboard
- `GET /api/dashboard/stats` - Get dashboard statistics

### Applications
- `POST /api/applications/submit` - Submit new application
- `GET /api/applications/list` - Get all applications
- `POST /api/applications/approve/<id>` - Approve application

### Email
- `POST /api/email/filter-students` - Filter eligible students
- `POST /api/email/send` - Send email to students

### Status
- `POST /api/status/check` - Check scholarship status

## Database Schema

### Students Table
```sql
CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    admission_id VARCHAR(20) UNIQUE,
    roll_no VARCHAR(20) UNIQUE,
    father_name VARCHAR(100),
    mother_name VARCHAR(100),
    parents_phone VARCHAR(15),
    personal_email VARCHAR(100),
    caste VARCHAR(20),
    admission_type VARCHAR(20),
    fees_paid DECIMAL(10,2),
    marks_12th DECIMAL(5,2),
    marks_10th DECIMAL(5,2),
    birth_date DATE,
    address_village VARCHAR(100),
    address_city VARCHAR(100),
    current_cgpa DECIMAL(3,2),
    family_income DECIMAL(10,2),
    batch VARCHAR(10)
);
```

### Scholarship Students Table
```sql
CREATE TABLE scholarship_students (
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
    FOREIGN KEY (student_id) REFERENCES students(id)
);
```

### Scholarship Applications Table
```sql
CREATE TABLE scholarship_applications (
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
);
```

## Security Features

- **JWT Authentication** - Secure token-based authentication
- **CORS Protection** - Cross-origin request handling
- **Input Validation** - Server-side validation for all inputs
- **SQL Injection Prevention** - Parameterized queries
- **Password Protection** - Secure password handling

## Customization

### Adding New Users
Edit the `USERS` dictionary in `backend/app.py`:
```python
USERS = {
    'newuser': {
        'password': 'newpassword',
        'name': 'New User Name',
        'role': 'User Role',
        'email': 'user@college.edu'
    }
}
```

### Email Configuration
Update `EMAIL_CONFIG` in `backend/app.py` for actual email sending:
```python
EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'your-email@gmail.com',
    'sender_password': 'your-app-password'
}
```

### Database Configuration
Update `DB_CONFIG` in `backend/app.py` with your MySQL credentials.

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Verify MySQL is running
   - Check database credentials in `app.py`
   - Ensure database exists

2. **CORS Errors**
   - Verify backend is running on correct port
   - Check CORS configuration in `app.py`

3. **Authentication Errors**
   - Clear browser localStorage
   - Check JWT secret key configuration
   - Verify user credentials

4. **Frontend Not Loading**
   - Check if backend is running
   - Verify API base URL in JavaScript files
   - Check browser console for errors

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is for educational purposes. Feel free to modify and use as needed.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the code comments
3. Check browser console and server logs
4. Create an issue in the repository

---

**Note:** This is a development version. For production use, ensure proper security measures, environment variables, and error handling are implemented. 