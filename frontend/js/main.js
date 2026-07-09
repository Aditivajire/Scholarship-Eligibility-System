// Main JavaScript for Scholarship Management System

// Global variables
let currentUser = null;
let apiBaseUrl = 'http://localhost:5000/api';

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    console.log('Scholarship Management System initialized');
    
    // Check if user is logged in
    checkAuthStatus();
    
    // Initialize event listeners
    initializeEventListeners();
    
    // Load dashboard data
    loadDashboardData();
});

// Check authentication status
function checkAuthStatus() {
    const token = localStorage.getItem('authToken');
    if (!token) {
        // Redirect to login if no token
        window.location.href = 'login.html';
        return;
    }
    
    // Verify token with backend
    fetch(`${apiBaseUrl}/auth/verify`, {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        }
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Invalid token');
        }
        return response.json();
    })
    .then(data => {
        currentUser = data.user;
        updateUserInterface();
    })
    .catch(error => {
        console.error('Auth error:', error);
        localStorage.removeItem('authToken');
        window.location.href = 'login.html';
    });
}

// Initialize event listeners
function initializeEventListeners() {
    // Tab switching
    const tabButtons = document.querySelectorAll('[data-bs-toggle="tab"]');
    tabButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const targetTab = this.getAttribute('data-bs-target');
            handleTabSwitch(targetTab);
        });
    });
    
    // Form submissions
    document.getElementById('applicationForm')?.addEventListener('submit', handleApplicationSubmit);
    document.getElementById('companyDetailsForm')?.addEventListener('submit', handleCompanyDetailsSubmit);
    document.getElementById('emailForm')?.addEventListener('submit', handleEmailSubmit);
    document.getElementById('statusCheckForm')?.addEventListener('submit', handleStatusCheck);
    
    // Profile dropdown - Remove conflicting event listener
    // Bootstrap dropdown will handle this automatically
}

// Handle tab switching
function handleTabSwitch(targetTab) {
    console.log('Switching to tab:', targetTab);
    
    // Load specific data based on tab
    switch(targetTab) {
        case '#home':
            loadDashboardData();
            break;
        case '#application':
            // Application form is already loaded
            break;
        case '#review':
            loadApplications();
            break;
        case '#email':
            // Email form is already loaded
            break;
        case '#status':
            // Status check form is already loaded
            break;
    }
}

// Update user interface based on current user
function updateUserInterface() {
    if (currentUser) {
        const profileDropdown = document.getElementById('profileDropdown');
        if (profileDropdown) {
            profileDropdown.textContent = currentUser.name || 'Admin';
        }
    }
}

// Load dashboard data
function loadDashboardData() {
    showLoading('#home');
    
    fetch(`${apiBaseUrl}/dashboard/stats`, {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${localStorage.getItem('authToken')}`,
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        updateDashboardStats(data);
        hideLoading('#home');
    })
    .catch(error => {
        console.error('Error loading dashboard:', error);
        hideLoading('#home');
        showError('Failed to load dashboard data');
    });
}

// Update dashboard statistics
function updateDashboardStats(data) {
    // Update statistics cards
    const stats = {
        totalStudents: data.totalStudents || 100,
        scholarshipsAwarded: data.scholarshipsAwarded || 10,
        companies: data.companies || 4,
        pendingApplications: data.pendingApplications || 5
    };
    
    // Update the display (you can add more specific selectors if needed)
    console.log('Dashboard stats updated:', stats);
}

// Handle application form submission
function handleApplicationSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const applicationData = {
        studentName: formData.get('studentName') || document.getElementById('studentName').value,
        rollNo: formData.get('rollNo') || document.getElementById('rollNo').value,
        admissionId: formData.get('admissionId') || document.getElementById('admissionId').value,
        batch: formData.get('batch') || document.getElementById('batch').value,
        cgpa: parseFloat(formData.get('cgpa') || document.getElementById('cgpa').value),
        familyIncome: parseFloat(formData.get('familyIncome') || document.getElementById('familyIncome').value),
        marks10th: parseFloat(formData.get('marks10th') || document.getElementById('marks10th').value) || null,
        marks12th: parseFloat(formData.get('marks12th') || document.getElementById('marks12th').value) || null,
        companyPreference: formData.get('companyPreference') || document.getElementById('companyPreference').value,
        reason: formData.get('reason') || document.getElementById('reason').value
    };
    
    // Validate required fields
    if (!applicationData.studentName || !applicationData.rollNo || !applicationData.admissionId || 
        !applicationData.batch || !applicationData.cgpa || !applicationData.familyIncome) {
        showError('Please fill in all required fields');
        return;
    }
    
    // Submit application
    submitApplication(applicationData);
}

// Submit application to backend
function submitApplication(data) {
    showLoading('#application');
    
    fetch(`${apiBaseUrl}/applications/submit`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${localStorage.getItem('authToken')}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(result => {
        hideLoading('#application');
        if (result.success) {
            showSuccess('Application submitted successfully!');
            document.getElementById('applicationForm').reset();
        } else {
            showError(result.message || 'Failed to submit application');
        }
    })
    .catch(error => {
        console.error('Error submitting application:', error);
        hideLoading('#application');
        showError('Failed to submit application');
    });
}

// Handle company details form submission
function handleCompanyDetailsSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const companyData = {
        companyName: formData.get('companyName') || document.getElementById('companyName').value,
        scholarshipType: formData.get('scholarshipType') || document.getElementById('scholarshipType').value,
        minMarks10th: parseFloat(formData.get('minMarks10th') || document.getElementById('minMarks10th').value) || null,
        minMarks12th: parseFloat(formData.get('minMarks12th') || document.getElementById('minMarks12th').value) || null,
        minCGPA: parseFloat(formData.get('minCGPA') || document.getElementById('minCGPA').value) || null,
        maxIncome: parseFloat(formData.get('maxIncome') || document.getElementById('maxIncome').value) || null
    };
    
    // Validate company name
    if (!companyData.companyName) {
        showError('Company name is required');
        return;
    }
    
    // Filter eligible students
    filterEligibleStudents(companyData);
}

// Filter eligible students based on company criteria
function filterEligibleStudents(companyData) {
    showLoading('#email');
    
    fetch(`${apiBaseUrl}/email/filter-students`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${localStorage.getItem('authToken')}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(companyData)
    })
    .then(response => response.json())
    .then(data => {
        hideLoading('#email');
        if (data.success) {
            displayEligibleStudents(data.students);
            showEmailComposition();
        } else {
            showError(data.message || 'Failed to filter students');
        }
    })
    .catch(error => {
        console.error('Error filtering students:', error);
        hideLoading('#email');
        showError('Failed to filter students');
    });
}

// Display eligible students in the list
function displayEligibleStudents(students) {
    const listContainer = document.getElementById('eligibleStudentsList');
    if (!listContainer) return;
    
    listContainer.innerHTML = '';
    
    if (students.length === 0) {
        listContainer.innerHTML = '<div class="list-group-item text-center text-muted">No eligible students found</div>';
        return;
    }
    
    students.forEach(student => {
        const item = document.createElement('div');
        item.className = 'list-group-item';
        item.innerHTML = `
            <div class="d-flex justify-content-between align-items-center">
                <div>
                    <strong>${student.name}</strong><br>
                    <small class="text-muted">${student.rollNo} | ${student.batch} | CGPA: ${student.current_cgpa}</small>
                </div>
                <span class="badge bg-primary">${student.personal_email}</span>
            </div>
        `;
        item.addEventListener('click', () => showStudentDetails(student));
        listContainer.appendChild(item);
    });
}

// Show email composition interface
function showEmailComposition() {
    document.getElementById('companyForm').style.display = 'none';
    document.getElementById('emailComposition').style.display = 'block';
}

// Handle email form submission
function handleEmailSubmit(e) {
    e.preventDefault();
    
    const emailData = {
        subject: document.getElementById('emailSubject').value,
        body: document.getElementById('emailBody').value
    };
    
    if (!emailData.subject || !emailData.body) {
        showError('Please fill in both subject and body');
        return;
    }
    
    // Send email to all eligible students
    sendEmailToStudents(emailData);
}

// Send email to students
function sendEmailToStudents(emailData) {
    showLoading('#email');
    
    fetch(`${apiBaseUrl}/email/send`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${localStorage.getItem('authToken')}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(emailData)
    })
    .then(response => response.json())
    .then(result => {
        hideLoading('#email');
        if (result.success) {
            showSuccess(`Email sent successfully to ${result.sentCount} students!`);
            // Reset email form
            document.getElementById('emailForm').reset();
            // Show company form again
            document.getElementById('companyForm').style.display = 'block';
            document.getElementById('emailComposition').style.display = 'none';
        } else {
            showError(result.message || 'Failed to send email');
        }
    })
    .catch(error => {
        console.error('Error sending email:', error);
        hideLoading('#email');
        showError('Failed to send email');
    });
}

// Handle status check form submission
function handleStatusCheck(e) {
    e.preventDefault();
    
    const searchData = {
        name: document.getElementById('checkName').value,
        roll_no: document.getElementById('checkRollNo').value,
        batch: document.getElementById('checkBatch').value
    };
    
    // At least one field should be filled
    if (!searchData.name && !searchData.rollNo && !searchData.batch) {
        showError('Please provide at least one search criteria');
        return;
    }
    
    checkScholarshipStatus(searchData);
}

// Check scholarship status
function checkScholarshipStatus(searchData) {
    showLoading('#status');
    
    fetch(`${apiBaseUrl}/status/check`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${localStorage.getItem('authToken')}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(searchData)
    })
    .then(response => response.json())
    .then(data => {
        hideLoading('#status');
        displayStatusResult(data);
    })
    .catch(error => {
        console.error('Error checking status:', error);
        hideLoading('#status');
        showError('Failed to check status');
    });
}

// Display status check result
function displayStatusResult(data) {
    const resultContainer = document.getElementById('statusResult');
    if (!resultContainer) return;
    
    resultContainer.style.display = 'block';
    
    if (data.found) {
        resultContainer.className = 'status-success';
        resultContainer.innerHTML = `
            <h6><i class="fas fa-check-circle me-2"></i>Scholarship Found</h6>
            <p><strong>Student:</strong> ${data.student.name}</p>
            <p><strong>Company:</strong> ${data.scholarship.company_name}</p>
            <p><strong>Amount:</strong> ₹${data.scholarship.amount}</p>
            <p><strong>Year Awarded:</strong> ${data.scholarship.year_awarded}</p>
            <p><strong>Valid Till:</strong> ${data.scholarship.year_valid_till}</p>
        `;
    } else {
        resultContainer.className = 'status-info';
        resultContainer.innerHTML = `
            <h6><i class="fas fa-info-circle me-2"></i>No Scholarship Found</h6>
            <p>This student has not received any scholarship yet.</p>
            <button class="btn btn-primary btn-sm" onclick="addStudentToScholarship()">
                <i class="fas fa-plus me-1"></i>Add to Scholarship
            </button>
        `;
    }
}

// Show profile modal
function showProfileModal() {
    // Close the dropdown first
    const dropdown = bootstrap.Dropdown.getInstance(document.getElementById('profileDropdown'));
    if (dropdown) {
        dropdown.hide();
    }
    
    // Show the modal
    const modal = new bootstrap.Modal(document.getElementById('profileModal'));
    modal.show();
}

function logout() {
    if (confirm('Are you sure you want to logout?')) {
        localStorage.removeItem('authToken');
        window.location.href = 'login.html';
    }
}

// Show student details (for email composition)
function showStudentDetails(student) {
    // You can implement a modal or tooltip to show student details
    console.log('Student details:', student);
}

// Add student to scholarship (for status check)
function addStudentToScholarship() {
    // Implementation for adding student to scholarship
    console.log('Adding student to scholarship...');
}

// Clean Database Functions
function showCleanDatabaseModal() {
    const modal = new bootstrap.Modal(document.getElementById('cleanDatabaseModal'));
    modal.show();
    
    // Reset form
    document.getElementById('cleanupPreview').innerHTML = '<p class="text-muted">Click "Preview Changes" to see what will be removed.</p>';
    document.getElementById('executeCleanupBtn').disabled = true;
    
    // Reset checkboxes and hide options
    document.getElementById('removePassedOut').checked = false;
    document.getElementById('removeSpecific').checked = false;
    document.getElementById('passOutOptions').style.display = 'none';
    document.getElementById('specificOptions').style.display = 'none';
}

function togglePassOutOptions() {
    const checkbox = document.getElementById('removePassedOut');
    const options = document.getElementById('passOutOptions');
    
    if (checkbox.checked) {
        options.style.display = 'block';
        // If specific is also checked, uncheck it
        if (document.getElementById('removeSpecific').checked) {
            document.getElementById('removeSpecific').checked = false;
            document.getElementById('specificOptions').style.display = 'none';
        }
    } else {
        options.style.display = 'none';
    }
}

function toggleSpecificOptions() {
    const checkbox = document.getElementById('removeSpecific');
    const options = document.getElementById('specificOptions');
    
    if (checkbox.checked) {
        options.style.display = 'block';
        // If passed out is also checked, uncheck it
        if (document.getElementById('removePassedOut').checked) {
            document.getElementById('removePassedOut').checked = false;
            document.getElementById('passOutOptions').style.display = 'none';
        }
    } else {
        options.style.display = 'none';
    }
}

function previewCleanup() {
    const cleanupOptions = {
        removePassedOut: document.getElementById('removePassedOut').checked,
        passOutDate: document.getElementById('passOutDate').value,
        removeSpecific: document.getElementById('removeSpecific').checked,
        specificBatch: document.getElementById('specificBatch').value,
        specificRollNo: document.getElementById('specificRollNo').value
    };
    
    // Validation
    if (!cleanupOptions.removePassedOut && !cleanupOptions.removeSpecific) {
        document.getElementById('cleanupPreview').innerHTML = '<div class="alert alert-warning">Please select at least one cleanup option.</div>';
        return;
    }
    
    if (cleanupOptions.removePassedOut && !cleanupOptions.passOutDate) {
        document.getElementById('cleanupPreview').innerHTML = '<div class="alert alert-warning">Please select a date for removing passed out students.</div>';
        return;
    }
    
    if (cleanupOptions.removeSpecific && (!cleanupOptions.specificBatch || !cleanupOptions.specificRollNo)) {
        document.getElementById('cleanupPreview').innerHTML = '<div class="alert alert-warning">Please provide both batch and roll number for specific student removal.</div>';
        return;
    }
    
    document.getElementById('cleanupPreview').innerHTML = '<div class="text-center"><div class="spinner-border" role="status"></div></div>';
    
    fetch(`${apiBaseUrl}/database/preview-cleanup`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${localStorage.getItem('authToken')}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(cleanupOptions)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            displayCleanupPreview(data);
            document.getElementById('executeCleanupBtn').disabled = false;
        } else {
            document.getElementById('cleanupPreview').innerHTML = `<div class="alert alert-danger">${data.message}</div>`;
        }
    })
    .catch(error => {
        console.error('Preview cleanup error:', error);
        document.getElementById('cleanupPreview').innerHTML = '<div class="alert alert-danger">Failed to preview cleanup</div>';
    });
}

function displayCleanupPreview(data) {
    const preview = document.getElementById('cleanupPreview');
    
    if (data.totalToRemove === 0) {
        preview.innerHTML = '<div class="alert alert-info">No records found matching the cleanup criteria.</div>';
        return;
    }
    
    let html = `
        <div class="alert alert-warning">
            <strong>⚠️ ${data.totalToRemove} records will be removed:</strong>
        </div>
        <div class="row">
    `;
    
    if (data.passedOutStudents > 0) {
        html += `<div class="col-md-6"><span class="badge bg-danger">${data.passedOutStudents}</span> Passed Out Students</div>`;
    }
    if (data.specificStudents > 0) {
        html += `<div class="col-md-6"><span class="badge bg-warning">${data.specificStudents}</span> Specific Students</div>`;
    }
    
    html += '</div>';
    
    if (data.sampleRecords && data.sampleRecords.length > 0) {
        html += '<h6 class="mt-3">Records to be Removed:</h6><ul class="list-group list-group-flush">';
        data.sampleRecords.forEach(record => {
            html += `<li class="list-group-item d-flex justify-content-between align-items-center">
                <span>${record.name} (${record.roll_no}) - ${record.batch}</span>
                <span class="badge bg-secondary">${record.admission_type || 'N/A'}</span>
            </li>`;
        });
        html += '</ul>';
    }
    
    preview.innerHTML = html;
}

function executeCleanup() {
    if (!confirm('Are you sure you want to permanently remove these records? This action cannot be undone!')) {
        return;
    }
    
    const cleanupOptions = {
        removePassedOut: document.getElementById('removePassedOut').checked,
        passOutDate: document.getElementById('passOutDate').value,
        removeSpecific: document.getElementById('removeSpecific').checked,
        specificBatch: document.getElementById('specificBatch').value,
        specificRollNo: document.getElementById('specificRollNo').value
    };
    
    document.getElementById('executeCleanupBtn').innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Cleaning...';
    document.getElementById('executeCleanupBtn').disabled = true;
    
    fetch(`${apiBaseUrl}/database/execute-cleanup`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${localStorage.getItem('authToken')}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(cleanupOptions)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showSuccess(`Database cleanup completed! Removed ${data.removedCount} records.`);
            bootstrap.Modal.getInstance(document.getElementById('cleanDatabaseModal')).hide();
            loadDashboardData(); // Refresh dashboard stats
        } else {
            showError(data.message || 'Cleanup failed');
        }
    })
    .catch(error => {
        console.error('Execute cleanup error:', error);
        showError('Failed to execute cleanup');
    })
    .finally(() => {
        document.getElementById('executeCleanupBtn').innerHTML = '<i class="fas fa-trash me-1"></i>Execute Cleanup';
        document.getElementById('executeCleanupBtn').disabled = false;
    });
}

// Utility functions
function showLoading(container) {
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'text-center p-4';
    loadingDiv.innerHTML = '<div class="spinner-border text-primary" role="status"><span class="visually-hidden">Loading...</span></div>';
    
    const containerElement = document.querySelector(container);
    if (containerElement) {
        containerElement.appendChild(loadingDiv);
    }
}

function hideLoading(container) {
    const containerElement = document.querySelector(container);
    if (containerElement) {
        const loadingDiv = containerElement.querySelector('.spinner-border');
        if (loadingDiv) {
            loadingDiv.parentElement.remove();
        }
    }
}

function showSuccess(message) {
    // You can implement a toast notification system
    alert('Success: ' + message);
}

function showError(message) {
    // You can implement a toast notification system
    alert('Error: ' + message);
}

// Export functions for use in other modules
window.scholarshipApp = {
    checkAuthStatus,
    loadDashboardData,
    submitApplication,
    filterEligibleStudents,
    sendEmailToStudents,
    checkScholarshipStatus
}; 