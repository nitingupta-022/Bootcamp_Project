# **Healthcare Management System**

## **Project Overview**
A comprehensive web-based Healthcare Management System built with Flask (Backend) and Vue.js (Frontend) that enables efficient management of doctors, patients, appointments, and medical treatments.

## **Features**

### **Admin Dashboard**
- Manage doctors and patients (Create, Read, Update, Delete)
- View all appointments across the system
- Search functionality for doctors (by name/specialization) and patients (by name/ID/contact)
- Access patient history and treatment records
- Department management

### **Doctor Dashboard**
- View upcoming appointments with patients
- Update patient treatments (diagnosis, prescription, notes)
- Mark appointments as complete or cancelled
- Manage availability schedule
- View assigned patients

### **Patient Dashboard**
- Browse departments and view available doctors
- Check doctor availability with calendar view
- Book appointments with doctors
- View and cancel upcoming appointments
- Access personal treatment history
- Update profile information
- Export treatment history (via email using Celery tasks)

## **Technology Stack**

### **Backend**
- **Flask** - Web framework
- **Flask-RESTful** - REST API development
- **Flask-JWT-Extended** - JWT authentication
- **Flask-SQLAlchemy** - ORM for database management
- **Flask-CORS** - Cross-origin resource sharing
- **Flask-Caching** - Redis-based caching
- **Celery** - Asynchronous task queue for email exports and scheduled tasks
- **Redis** - Message broker and cache backend
- **SQLite** - Database

### **Frontend**
- **Vue.js 3** - JavaScript framework
- **Vue Router** - Client-side routing
- **Bootstrap 5** - UI framework and styling
- **Vite** - Build tool and dev server

## **Key Functionalities**

### **Authentication & Authorization**
- Role-based access control (Admin, Doctor, Patient)
- JWT token-based authentication
- Secure password management
- Separate login portals for each role

### **Appointment Management**
- Real-time appointment booking
- Conflict detection (prevents double-booking)
- Appointment status tracking (Scheduled, Completed, Cancelled)
- Automatic patient profile creation during booking

### **Doctor Availability**
- Doctors can set their availability schedule
- Patients can check doctor availability before booking
- Calendar view for easy availability visualization

### **Treatment Management**
- Doctors can record diagnosis, prescriptions, and notes
- Treatment history linked to appointments
- Complete patient medical history tracking

### **Data Export**
- Asynchronous data export using Celery
- Email delivery of patient treatment history
- Supports PDF and CSV formats

### **Search & Filtering**
- Search doctors by name or specialization
- Search patients by name, ID, or contact information
- Filter appointments by status and date

### **Caching**
- Redis-based caching for improved performance
- Cache clearing on data updates
- Configurable cache timeout

## **Database Models**
- **User** - Authentication and role management
- **Doctor** - Doctor profiles with department association
- **Patient** - Patient profiles linked to users
- **Department** - Medical departments/specializations
- **Appointment** - Appointment scheduling and tracking
- **Treatment** - Medical treatment records

## **API Endpoints**

### **Authentication**
- `POST /api/login` - User login
- `POST /api/signup` - User registration

### **Admin**
- `GET /api/admin/dashboard` - Admin dashboard data
- `GET/POST/PUT/DELETE /api/admin/doctor` - Doctor management
- `GET/POST/PUT/DELETE /api/admin/department` - Department management

### **Doctor**
- `GET /api/doctor/profile` - Get doctor profile
- `GET/POST /api/doctor/availability` - Manage availability

### **Patient**
- `GET/PUT /api/patient/:id` - Patient profile management
- `GET /api/patient/:id/history` - Patient treatment history

### **Appointments**
- `GET/POST /api/appointment` - Appointment management
- `PUT /api/appointment/:id` - Update appointment status

### **Treatments**
- `GET/POST /api/treatment` - Treatment record management

### **Public**
- `GET /api/doctors` - Public doctor listing
- `GET /api/departments` - Public department listing

### **Data Export**
- `GET /api/patient/export` - Trigger async data export

## **Setup Instructions**

### **Prerequisites**
- Python 3.8+
- Node.js 16+
- Redis Server
- MailHog (for email testing)

### **Backend Setup**
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install flask flask-restful flask-jwt-extended flask-sqlalchemy flask-cors flask-caching celery redis

# Run the application
python main.py
```

### **Frontend Setup**
```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

### **Redis Server**
```bash
redis-server
```

### **Celery Worker**
```bash
cd backend
celery -A main.celery worker --loglevel=info
```

### **Celery Beat (Scheduled Tasks)**
```bash
cd backend
celery -A main.celery beat --loglevel=info
```

### **MailHog (Email Testing)**
```bash
mailhog
# Access web UI at http://localhost:8025
```

## **Running the Application**

1. Start Redis server
2. Start MailHog (for email testing)
3. Start Flask backend (port 5000)
4. Start Celery worker
5. Start Celery beat (for scheduled tasks)
6. Start Vue.js frontend (port 5173)

## **Default Credentials**

### **Admin**
- Email: `nitin@gmail.com`
- Password: `2025`

## **Project Structure**
```
BOOTCAMP_PROJECT/
├── backend/
│   ├── applications/
│   │   ├── api.py                    # Main API endpoints
│   │   ├── models.py                 # Database models
│   │   ├── worker.py                 # Celery configuration
│   │   ├── task.py                   # Celery tasks
│   │   ├── DoctorAvailabilityApi.py  # Doctor availability API
│   │   ├── PublicDoctorApi.py        # Public doctor endpoints
│   │   ├── PublicDepartmentApi.py    # Public department endpoints
│   │   └── ExportDataApi.py          # Data export API
│   ├── instance/
│   │   └── healthcare.db             # SQLite database
│   └── main.py                       # Flask application entry point
├── frontend/
│   ├── src/
│   │   ├── components/               # Vue components
│   │   │   ├── AdminDashboard.vue
│   │   │   ├── DoctorDashboard.vue
│   │   │   ├── PatientDashboard.vue
│   │   │   ├── PatientAppointment.vue
│   │   │   ├── CheckAvailability.vue
│   │   │   └── ... (other components)
│   │   ├── router/
│   │   │   └── index.js              # Vue Router configuration
│   │   ├── App.vue                   # Root component
│   │   └── main.js                   # Vue app entry point
│   ├── package.json
│   └── vite.config.js
├── API.md                            # API documentation
├── API_TESTING.md                    # API testing guide
└── README.md                         # This file
```

## **Key Design Decisions**

1. **JWT Authentication** - Secure, stateless authentication mechanism
2. **Role-Based Access Control** - Separate dashboards and permissions for each role
3. **Async Task Processing** - Celery for background tasks and scheduled jobs
4. **Caching Strategy** - Redis caching with automatic cache invalidation
5. **RESTful API Design** - Clean, consistent API endpoints
6. **Component-Based Frontend** - Reusable Vue components for maintainability

## **Future Enhancements**
- Real-time notifications using WebSockets
- Advanced analytics and reporting
- Multi-language support
- Mobile responsive design improvements
- Integration with payment gateways
- Prescription generation with QR codes
- Video consultation feature

## **Contributors**
- Nitin Gupta