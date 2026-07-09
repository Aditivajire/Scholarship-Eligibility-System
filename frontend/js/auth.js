// Authentication JavaScript for Scholarship Management System

// API base URL
const apiBaseUrl = 'http://localhost:5000/api';

// Initialize authentication
document.addEventListener('DOMContentLoaded', function() {
    console.log('Authentication module initialized');
    
    // Check if we're on the login page
    if (window.location.pathname.includes('login.html') || window.location.pathname.endsWith('/')) {
        initializeLoginPage();
    }
});

// Initialize login page
function initializeLoginPage() {
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }
    
    // Check if user is already logged in
    const token = localStorage.getItem('authToken');
    if (token) {
        // Verify token and redirect if valid
        verifyTokenAndRedirect(token);
    }
}

// Handle login form submission
function handleLogin(e) {
    e.preventDefault();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const rememberMe = document.getElementById('rememberMe').checked;
    
    // Validate inputs
    if (!username || !password) {
        showError('Please enter both username and password');
        return;
    }
    
    // Show loading state
    showLoginLoading();
    
    // Attempt login
    performLogin(username, password, rememberMe);
}

// Perform login request
function performLogin(username, password, rememberMe) {
    fetch(`${apiBaseUrl}/auth/login`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            username: username,
            password: password
        })
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Login failed');
        }
        return response.json();
    })
    .then(data => {
        hideLoginLoading();
        
        if (data.success) {
            // Store token
            localStorage.setItem('authToken', data.token);
            
            // Store user info if remember me is checked
            if (rememberMe) {
                localStorage.setItem('userInfo', JSON.stringify(data.user));
            }
            
            // Show success message
            showSuccess('Login successful! Redirecting...');
            
            // Redirect to main application
            setTimeout(() => {
                window.location.href = 'index.html';
            }, 1000);
        } else {
            showError(data.message || 'Login failed');
        }
    })
    .catch(error => {
        console.error('Login error:', error);
        hideLoginLoading();
        showError('Login failed. Please check your credentials.');
    });
}

// Verify token and redirect if valid
function verifyTokenAndRedirect(token) {
    fetch(`${apiBaseUrl}/auth/verify`, {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        }
    })
    .then(response => {
        if (response.ok) {
            // Token is valid, redirect to main app
            window.location.href = 'index.html';
        } else {
            // Token is invalid, remove it
            localStorage.removeItem('authToken');
            localStorage.removeItem('userInfo');
        }
    })
    .catch(error => {
        console.error('Token verification error:', error);
        localStorage.removeItem('authToken');
        localStorage.removeItem('userInfo');
    });
}

// Show login loading state
function showLoginLoading() {
    const loginButton = document.querySelector('.btn-login');
    if (loginButton) {
        loginButton.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Logging in...';
        loginButton.disabled = true;
    }
}

// Hide login loading state
function hideLoginLoading() {
    const loginButton = document.querySelector('.btn-login');
    if (loginButton) {
        loginButton.innerHTML = '<i class="fas fa-sign-in-alt me-2"></i>Login';
        loginButton.disabled = false;
    }
}

// Logout function
function logout() {
    // Clear stored data
    localStorage.removeItem('authToken');
    localStorage.removeItem('userInfo');
    
    // Redirect to login page
    window.location.href = 'login.html';
}

// Check if user is authenticated
function isAuthenticated() {
    const token = localStorage.getItem('authToken');
    return !!token;
}

// Get current user info
function getCurrentUser() {
    const userInfo = localStorage.getItem('userInfo');
    return userInfo ? JSON.parse(userInfo) : null;
}

// Get auth token
function getAuthToken() {
    return localStorage.getItem('authToken');
}

// Show success message
function showSuccess(message) {
    // Create toast notification
    const toast = document.createElement('div');
    toast.className = 'toast-notification success';
    toast.innerHTML = `
        <div class="toast-content">
            <i class="fas fa-check-circle me-2"></i>
            ${message}
        </div>
    `;
    
    // Add to page
    document.body.appendChild(toast);
    
    // Show toast
    setTimeout(() => {
        toast.classList.add('show');
    }, 100);
    
    // Remove after 3 seconds
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => {
            document.body.removeChild(toast);
        }, 300);
    }, 3000);
}

// Show error message
function showError(message) {
    // Create toast notification
    const toast = document.createElement('div');
    toast.className = 'toast-notification error';
    toast.innerHTML = `
        <div class="toast-content">
            <i class="fas fa-exclamation-circle me-2"></i>
            ${message}
        </div>
    `;
    
    // Add to page
    document.body.appendChild(toast);
    
    // Show toast
    setTimeout(() => {
        toast.classList.add('show');
    }, 100);
    
    // Remove after 5 seconds
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => {
            document.body.removeChild(toast);
        }, 300);
    }, 5000);
}

// Add toast notification styles
const toastStyles = `
    <style>
        .toast-notification {
            position: fixed;
            top: 20px;
            right: 20px;
            background: white;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            padding: 1rem;
            z-index: 9999;
            transform: translateX(100%);
            transition: transform 0.3s ease;
            max-width: 300px;
        }
        
        .toast-notification.show {
            transform: translateX(0);
        }
        
        .toast-notification.success {
            border-left: 4px solid #198754;
        }
        
        .toast-notification.error {
            border-left: 4px solid #dc3545;
        }
        
        .toast-content {
            display: flex;
            align-items: center;
            font-weight: 500;
        }
        
        .toast-notification.success .toast-content {
            color: #198754;
        }
        
        .toast-notification.error .toast-content {
            color: #dc3545;
        }
    </style>
`;

// Add styles to head if not already present
if (!document.querySelector('#toast-styles')) {
    const styleElement = document.createElement('div');
    styleElement.id = 'toast-styles';
    styleElement.innerHTML = toastStyles;
    document.head.appendChild(styleElement);
}

// Export functions for use in other modules
window.auth = {
    login: performLogin,
    logout: logout,
    isAuthenticated: isAuthenticated,
    getCurrentUser: getCurrentUser,
    getAuthToken: getAuthToken,
    showSuccess: showSuccess,
    showError: showError
}; 