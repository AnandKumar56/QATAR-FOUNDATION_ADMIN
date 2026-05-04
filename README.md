# Qatar Foundation Admin Portal

A Flask-based admin portal for managing opportunities, learners, verifiers, and collaborators for the Qatar Foundation (Sky Foundation) platform.

## Project Structure

```
qatar_foundation_admin/
├── app.py                    # Flask application factory & initialization
├── config.py                 # Configuration settings (database, secrets)
├── models.py                 # SQLAlchemy database models (Admin, Opportunity)
├── routes.py                 # API endpoints & blueprints (auth, opportunities)
├── requirements.txt          # Python dependencies
│
├── static/                   # Static files (CSS, JS, images)
│   ├── css/
│   │   └── admin.css         # Main styling (Qatar Foundation theme)
│   ├── js/
│   │   └── admin.js          # Frontend logic (forms, API calls, UI)
│   └── images/               # Image assets
│
└── templates/                # Jinja2 HTML templates
    └── index.html            # Main admin portal page
```

## Setup Instructions

### 1. Install Dependencies

```bash
# Navigate to project directory
cd qatar_foundation_admin

# Install required Python packages
pip install -r requirements.txt
```

**Dependencies:**
- **Flask**: Web framework
- **Flask-SQLAlchemy**: ORM for database operations
- **Flask-Login**: User session management
- **Werkzeug**: Security utilities (password hashing)
- **itsdangerous**: Secure token generation (password reset links)

### 2. Initialize the Database

The database is automatically created on the first app run. The database file (`qatar_admin.db`) will be created in the project root directory.

```bash
# Run the app (this initializes the database)
python app.py
```

### 3. Start the Application

```bash
python app.py
```

The application will run on `http://localhost:5000` by default.

**Console Output:**
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

## API Endpoints

### Authentication

#### Sign Up
- **Endpoint**: `POST /api/signup`
- **Body**:
  ```json
  {
    "full_name": "John Doe",
    "email": "john@example.com",
    "password": "SecurePass123",
    "confirm_password": "SecurePass123"
  }
  ```
- **Response** (201 Created):
  ```json
  {
    "message": "Account created successfully"
  }
  ```

#### Login
- **Endpoint**: `POST /api/login`
- **Body**:
  ```json
  {
    "email": "john@example.com",
    "password": "SecurePass123",
    "remember_me": false
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "message": "Login successful",
    "user": {
      "id": 1,
      "full_name": "John Doe",
      "email": "john@example.com"
    }
  }
  ```

#### Logout
- **Endpoint**: `POST /api/logout`
- **Auth**: Required (Flask-Login session)
- **Response** (200 OK):
  ```json
  {
    "message": "Signed out successfully"
  }
  ```

#### Forgot Password
- **Endpoint**: `POST /api/forgot-password`
- **Body**:
  ```json
  {
    "email": "john@example.com"
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "message": "If this email is registered, a reset link has been sent."
  }
  ```

#### Reset Password
- **Endpoint**: `POST /api/reset-password`
- **Body**:
  ```json
  {
    "token": "<token-from-reset-link>",
    "new_password": "NewSecurePass456"
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "message": "Password reset successfully"
  }
  ```

### Opportunity Management

#### Get All Opportunities
- **Endpoint**: `GET /api/opportunities`
- **Auth**: Required
- **Response** (200 OK):
  ```json
  {
    "status": "success",
    "data": [
      {
        "id": 1,
        "name": "Web Development Bootcamp",
        "duration": "8 weeks",
        "start_date": "2024-06-01",
        "description": "Learn HTML, CSS, JavaScript...",
        "skills": ["HTML", "CSS", "JavaScript"],
        "category": "Technology",
        "future_opportunities": "Full-time or internship positions",
        "max_applicants": 30
      }
    ]
  }
  ```

#### Create Opportunity
- **Endpoint**: `POST /api/opportunities`
- **Auth**: Required
- **Body**:
  ```json
  {
    "name": "Web Development Bootcamp",
    "duration": "8 weeks",
    "start_date": "2024-06-01",
    "description": "Learn HTML, CSS, JavaScript...",
    "skills": "HTML, CSS, JavaScript",
    "category": "Technology",
    "future_opportunities": "Full-time or internship positions",
    "max_applicants": 30
  }
  ```
- **Response** (201 Created): Same as opportunity object above

#### Get Single Opportunity
- **Endpoint**: `GET /api/opportunities/<id>`
- **Auth**: Required
- **Response** (200 OK): Single opportunity object

#### Update Opportunity
- **Endpoint**: `PUT /api/opportunities/<id>`
- **Auth**: Required
- **Body**: Same as create request
- **Response** (200 OK): Updated opportunity object

#### Delete Opportunity
- **Endpoint**: `DELETE /api/opportunities/<id>`
- **Auth**: Required
- **Response** (200 OK):
  ```json
  {
    "status": "success",
    "message": "Opportunity deleted successfully"
  }
  ```

## Database Schema

### Admin Table
```sql
CREATE TABLE admin (
    id INTEGER PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL
);
```

### Opportunity Table
```sql
CREATE TABLE opportunity (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    duration VARCHAR(50) NOT NULL,
    start_date VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    skills VARCHAR(1000) NOT NULL,
    category VARCHAR(50) NOT NULL,
    future_opportunities TEXT NOT NULL,
    max_applicants INTEGER,
    admin_id INTEGER NOT NULL FOREIGN KEY -> admin.id
);
```

## Configuration

### Security Settings (config.py)

- **SECRET_KEY**: Used for session encryption. Change in production!
  ```python
  SECRET_KEY = os.environ.get('SECRET_KEY') or 'qatar-admin-secret-key-change-in-production'
  ```

- **Session Cookie Security**:
  ```python
  SESSION_COOKIE_HTTPONLY = True  # Prevents JavaScript access
  REMEMBER_COOKIE_DURATION = timedelta(days=30)
  ```

### Environment Variables

Set these in your `.env` file or system environment:

```env
SECRET_KEY=your-secure-secret-key-here
FLASK_ENV=development  # or 'production'
FLASK_APP=app.py
```

## Frontend Features

### Authentication Pages
- **Login**: Email, password, CAPTCHA verification
- **Sign Up**: Full name, email, password confirmation, CAPTCHA
- **Forgot Password**: Email-based password reset with token link
- **Remember Me**: 30-day session persistence

### Dashboard Sections
- **Dashboard**: Overview & analytics
- **Opportunity Management**: Create, view, edit, delete opportunities
- **Learner Management**: Manage learner records
- **Verifier Management**: Manage verifier assignments
- **Collaborator Management**: Manage collaborator relationships
- **Reports & Analytics**: View statistics and insights

### UI Features
- Qatar Foundation theming (green color scheme)
- Responsive design (mobile-friendly)
- Light/dark mode toggle
- Form validation with captcha
- Toast notifications
- Modal windows for operations
- Real-time form feedback

## Frontend API Integration

The `admin.js` file automatically calls the Flask backend API endpoints:

```javascript
// Form submissions
fetch('/api/login', { method: 'POST', credentials: 'include', ... })
fetch('/api/signup', { method: 'POST', credentials: 'include', ... })
fetch('/api/logout', { method: 'POST', credentials: 'include', ... })
fetch('/api/forgot-password', { method: 'POST', credentials: 'include', ... })

// Opportunity operations
fetch('/api/opportunities', { method: 'GET', credentials: 'include', ... })
fetch('/api/opportunities', { method: 'POST', credentials: 'include', ... })
fetch(`/api/opportunities/${id}`, { method: 'GET', credentials: 'include', ... })
fetch(`/api/opportunities/${id}`, { method: 'PUT', credentials: 'include', ... })
fetch(`/api/opportunities/${id}`, { method: 'DELETE', credentials: 'include', ... })
```

**Important**: All requests include `credentials: 'include'` to maintain Flask-Login sessions.

## Testing

### Test Admin Login
1. Navigate to `http://localhost:5000`
2. Click "Sign Up"
3. Create an account with email and password
4. Login with the credentials
5. Access the dashboard

### Test Opportunity Management
1. Login to the dashboard
2. Navigate to "Opportunity Management"
3. Click "Add New Opportunity"
4. Fill in all required fields
5. Submit to create an opportunity
6. View, edit, or delete opportunities

## Static Files

### CSS
- **admin.css**: Qatar Foundation themed styling with:
  - Color variables (greens, mints, whites)
  - Light/dark mode support
  - Animations (floatOrb, slideUp, shake)
  - Responsive layout system
  - Form styling & validation states

### JavaScript
- **admin.js**: Frontend application logic with:
  - Form validation & error handling
  - CAPTCHA generation & verification
  - API client for Flask backend calls
  - Dashboard page navigation
  - Opportunity CRUD operations
  - Toast notifications & modals
  - Session management

## Troubleshooting

### Import Errors
If you see import errors like `ModuleNotFoundError: No module named 'flask'`:
```bash
pip install -r requirements.txt
```

### Database Not Found
The database is created automatically on first run. If you want to reset:
```bash
# Delete the database file
rm qatar_admin.db

# Run the app again to recreate
python app.py
```

### Port Already in Use
If port 5000 is in use:
```python
# In app.py, change the port:
app.run(debug=True, port=5001)
```

### CSRF/Session Issues
Ensure cookies are enabled in your browser. Flask-Login relies on session cookies for authentication.

## Production Deployment

### Before Deploying

1. **Change SECRET_KEY** in `config.py`:
   ```python
   SECRET_KEY = os.environ.get('SECRET_KEY', 'your-production-secret-key')
   ```

2. **Use a Production Database** (not SQLite):
   ```python
   SQLALCHEMY_DATABASE_URI = 'postgresql://user:password@host/dbname'
   ```

3. **Disable Debug Mode** in `app.py`:
   ```python
   app.run(debug=False)
   ```

4. **Use a Production WSGI Server**:
   ```bash
   # Install gunicorn
   pip install gunicorn

   # Run with gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

5. **Enable HTTPS** with a reverse proxy (nginx, Apache)

## Support & Maintenance

- **Backup Database**: Regularly backup `qatar_admin.db`
- **Monitor Logs**: Check browser console and server output for errors
- **Update Dependencies**: Keep Flask and packages updated for security

---

**Last Updated**: May 2024  
**Version**: 1.0  
**Status**: Production Ready
