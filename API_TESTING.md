# Healthcare Management System API Testing Guide

## Base URL
```
http://localhost:5000
```

## Authentication
Most endpoints require JWT token authentication. Include the token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

---

## 1. Authentication Endpoints

### 1.1 User Registration
**POST** `/api/signup`

**Request Body:**
```json
{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "password123",
    "role": "Patient"
}
```

**Expected Response (201):**
```json
{
    "message": "User signup successfully."
}
```

**Validation Tests:**
- ❌ Missing fields: `{"message": "Bad Request! All the fields are required."}`
- ❌ Invalid name length: `{"message": "Length of Name should be in between 4-50 characters."}`
- ❌ Invalid email: `{"message": "Length of email should be in less than 121 char and should contain '@'."}`
- ❌ Invalid password: `{"message": "Length of Password should be in between 8-20 characters."}`
- ❌ Invalid role: `{"message": "Invalid role. Role must be either 'Doctor' or 'Patient'."}`
- ❌ Duplicate email: `{"message": "User already exists."}`

### 1.2 User Login
**POST** `/api/login`

**Request Body:**
```json
{
    "email": "john@example.com",
    "password": "password123"
}
```

**Expected Response (200):**
```json
{
    "message": "User logged in successfully.",
    "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user_name": "John Doe",
    "user_role": "Patient"
}
```

**Error Tests:**
- ❌ Missing fields: `{"message": "Both email & password fields are required."}`
- ❌ User not found: `{"message": "User not found."}`
- ❌ Wrong password: `{"message": "Incorrect Credentials"}`

### 1.3 Admin Login (Default)
**POST** `/api/login`

**Request Body:**
```json
{
    "email": "nitin@gmail.com",
    "password": "2025"
}
```

---

## 2. Welcome Endpoints

### 2.1 Protected Welcome
**GET** `/api/welcome`
- **Headers:** `Authorization: Bearer <token>`

**Expected Response (200):**
```json
{
    "message": "Hello, everyone!!"
}
```

### 2.2 Welcome with Name
**POST** `/api/welcome`

**Request Body:**
```json
{
    "name": "John"
}
```

**Expected Response (200):**
```json
{
    "message": "Hello, John"
}
```

---

## 3. Admin Dashboard

### 3.1 Get System Statistics
**GET** `/api/admin/dashboard`
- **Headers:** `Authorization: Bearer <admin_token>`

**Expected Response (200):**
```json
{
    "dashboard_data": {
        "total_users": 5,
        "total_departments": 5,
        "total_doctors": 3,
        "total_patients": 2,
        "total_appointments": 10,
        "total_treatments": 5
    }
}
```

**Error Tests:**
- ❌ Non-admin access: `{"message": "Access forbidden: Admins only."}`

---

## 4. Department Management (Admin Only)

### 4.1 List All Departments
**GET** `/api/admin/department`
- **Headers:** `Authorization: Bearer <admin_token>`

**Expected Response (200):**
```json
{
    "departments": [
        {
            "id": 1,
            "name": "Cardiology",
            "description": "Heart and cardiovascular system",
            "doctor_count": 2
        },
        {
            "id": 2,
            "name": "Neurology",
            "description": "Nervous system and brain",
            "doctor_count": 1
        }
    ]
}
```

### 4.2 Get Single Department
**GET** `/api/admin/department/1`
- **Headers:** `Authorization: Bearer <admin_token>`

**Expected Response (200):**
```json
{
    "id": 1,
    "name": "Cardiology",
    "description": "Heart and cardiovascular system",
    "doctor_count": 2
}
```

### 4.3 Create Department
**POST** `/api/admin/department`
- **Headers:** `Authorization: Bearer <admin_token>`

**Request Body:**
```json
{
    "name": "Emergency Medicine",
    "description": "Emergency and urgent care"
}
```

**Expected Response (201):**
```json
{
    "message": "Department created successfully.",
    "id": 6
}
```

**Error Tests:**
- ❌ Missing name: `{"message": "Department name is required."}`
- ❌ Duplicate name: `{"message": "Department already exists."}`

### 4.4 Update Department
**PUT** `/api/admin/department/1`
- **Headers:** `Authorization: Bearer <admin_token>`

**Request Body:**
```json
{
    "name": "Advanced Cardiology",
    "description": "Advanced heart care and surgery"
}
```

**Expected Response (200):**
```json
{
    "message": "Department updated successfully."
}
```

### 4.5 Delete Department
**DELETE** `/api/admin/department/1`
- **Headers:** `Authorization: Bearer <admin_token>`

**Expected Response (200):**
```json
{
    "message": "Department deleted successfully."
}
```

**Error Tests:**
- ❌ Department with doctors: `{"message": "Cannot delete department with assigned doctors."}`

---

## 5. Doctor Management (Admin Only)

### 5.1 List All Doctors
**GET** `/api/admin/doctor`
- **Headers:** `Authorization: Bearer <admin_token>`

**Expected Response (200):**
```json
{
    "doctors": [
        {
            "id": 1,
            "user_id": 2,
            "user_email": "doctor1@example.com",
            "name": "Dr. Smith",
            "department_id": 1,
            "department_name": "Cardiology",
            "availability_status": "Available"
        }
    ]
}
```

### 5.2 Create Doctor
**POST** `/api/admin/doctor`
- **Headers:** `Authorization: Bearer <admin_token>`

**Request Body:**
```json
{
    "fullname": "Dr. Jane Smith",
    "email": "dr.john@hospital.com",
    "password": "doctorpass123",
    "department_id": 1,
    "experience": 10
}
```

**Expected Response (201):**
```json
{
    "message": "Doctor Created",
    "doctor_id": 2
}
```

**Error Tests:**
- ❌ Missing fields: `{"message": "Fields 'fullname', 'department_id', 'user_id', and 'experience' are required."}`
- ❌ Department not found: `{"message": "Department not found."}`
- ❌ User not found: `{"message": "User not found."}`
- ❌ User not doctor role: `{"message": "User must have 'Doctor' role."}`
- ❌ Doctor already exists: `{"message": "Doctor profile already exists for this user."}`

### 5.3 Update Doctor
**PUT** `/api/admin/doctor/1`
- **Headers:** `Authorization: Bearer <admin_token>`

**Request Body:**
```json
{
    "name": "Dr. John Smith Jr.",
    "experience": 12,
    "availability_status": "Busy"
}
```

**Expected Response (200):**
```json
{
    "message": "Doctor details Updated"
}
```

### 5.4 Delete Doctor
**DELETE** `/api/admin/doctor/1`
- **Headers:** `Authorization: Bearer <admin_token>`

**Expected Response (200):**
```json
{
    "message": "Doctor Deleted"
}
```

---

## 6. Patient Management

### 6.1 List All Patients (Admin Only)
**GET** `/api/patient`
- **Headers:** `Authorization: Bearer <admin_token>`

**Expected Response (200):**
```json
{
    "patients": [
        {
            "id": 1,
            "name": "John Doe",
            "user_id": 4,
            "email": "john@example.com"
        }
    ]
}
```

### 6.2 Get Single Patient
**GET** `/api/patient/1`
- **Headers:** `Authorization: Bearer <token>`

**Expected Response (200):**
```json
{
    "id": 1,
    "name": "John Doe",
    "user_id": 4,
    "email": "john@example.com"
}
```

### 6.3 Create Patient Profile
**POST** `/api/patient`
- **Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
    "name": "Jane Doe",
    "user_id": 5,
}
```

**Expected Response (201):**
```json
{
    "message": "Patient profile created successfully.",
    "id": 2
}
```

**Error Tests:**
- ❌ Missing fields: `{"message": "Name and user_id are required."}`
- ❌ Profile exists: `{"message": "Patient profile already exists for this user."}`

### 6.4 Update Patient
**PUT** `/api/patient/1`
- **Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
    "phone": "5555555555",
    "address": "789 Pine St"
}
```

**Expected Response (200):**
```json
{
    "message": "Patient profile updated successfully."
}
```

### 6.5 Delete Patient (Admin Only)
**DELETE** `/api/patient/1`
- **Headers:** `Authorization: Bearer <admin_token>`

**Expected Response (200):**
```json
{
    "message": "Patient profile deleted successfully."
}
```

---

## 7. Appointment Management

### 7.1 List Appointments
**GET** `/api/appointment`
- **Headers:** `Authorization: Bearer <token>`

**Response varies by role:**
- **Admin**: All appointments
- **Doctor**: Doctor's appointments only
- **Patient**: Patient's appointments only

**Expected Response (200):**
```json
{
    "appointments": [
        {
            "id": 1,
            "doctor_id": 1,
            "doctor_name": "Dr. Smith",
            "patient_id": 1,
            "patient_name": "John Doe",
            "datetime": "2025-11-05T10:00:00",
            "status": "SCHEDULED"
        }
    ]
}
```

### 7.2 Get Single Appointment
**GET** `/api/appointment/1`
- **Headers:** `Authorization: Bearer <token>`

**Expected Response (200):**
```json
{
    "id": 1,
    "doctor_id": 1,
    "doctor_name": "Dr. Smith",
    "patient_id": 1,
    "patient_name": "John Doe",
    "datetime": "2025-11-05T10:00:00",
    "status": "SCHEDULED"
}
```

### 7.3 Schedule Appointment
**POST** `/api/appointment`
- **Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
    "doctor_id": 1,
    "patient_id": 1,
    "appointment_datetime": "2025-11-05T10:00:00",
    "status": "SCHEDULED"
}
```

**Expected Response (201):**
```json
{
    "message": "Appointment scheduled successfully.",
    "id": 1
}
```

**Error Tests:**
- ❌ Missing fields: `{"message": "Doctor ID, patient ID and appointment datetime are required."}`
- ❌ Invalid datetime: `{"message": "Invalid datetime format. Use ISO format (e.g., 2025-11-04T10:00:00)"}`
- ❌ Doctor unavailable: `{"message": "Doctor is not available for appointments"}`

### 7.4 Update Appointment
**PUT** `/api/appointment/1`
- **Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
    "appointment_datetime": "2025-11-05T14:00:00",
    "status": "COMPLETED"
}
```

**Expected Response (200):**
```json
{
    "message": "Appointment updated successfully."
}
```

**Valid Statuses:** SCHEDULED, COMPLETED, CANCELLED, NO_SHOW

### 7.5 Cancel Appointment
**DELETE** `/api/appointment/1`
- **Headers:** `Authorization: Bearer <token>` (Admin or Doctor)

**Expected Response (200):**
```json
{
    "message": "Appointment deleted successfully."
}
```

---

## 8. Treatment Management

### 8.1 List Treatments
**GET** `/api/treatment`
- **Headers:** `Authorization: Bearer <token>`

**Response varies by role:**
- **Admin**: All treatments
- **Doctor**: Doctor's treatments only
- **Patient**: Patient's treatments only

**Expected Response (200):**
```json
{
    "treatments": [
        {
            "id": 1,
            "appointment_id": 1,
            "diagnosis": "Hypertension",
            "prescription": "Lisinopril 10mg daily",
            "notes": "Patient should monitor blood pressure daily",
            "doctor_name": "Dr. Smith",
            "patient_name": "John Doe"
        }
    ]
}
```

### 8.2 Get Single Treatment
**GET** `/api/treatment/1`
- **Headers:** `Authorization: Bearer <token>`

**Expected Response (200):**
```json
{
    "id": 1,
    "appointment_id": 1,
    "diagnosis": "Hypertension",
    "prescription": "Lisinopril 10mg daily",
    "notes": "Patient should monitor blood pressure daily",
    "doctor_name": "Dr. Smith",
    "patient_name": "John Doe"
}
```

### 8.3 Create Treatment (Doctor Only)
**POST** `/api/treatment`
- **Headers:** `Authorization: Bearer <doctor_token>`

**Request Body:**
```json
{
    "appointment_id": 1,
    "diagnosis": "Hypertension",
    "prescription": "Lisinopril 10mg daily",
    "notes": "Patient should monitor blood pressure daily"
}
```

**Expected Response (201):**
```json
{
    "message": "Treatment record created successfully.",
    "id": 1
}
```

**Error Tests:**
- ❌ Non-doctor access: `{"message": "Access forbidden: Only doctors can create treatments"}`
- ❌ Missing fields: `{"message": "Appointment ID and diagnosis are required."}`
- ❌ Wrong doctor: `{"message": "Access forbidden: Appointment doesn't belong to you"}`
- ❌ Treatment exists: `{"message": "Treatment already exists for this appointment"}`

### 8.4 Update Treatment (Doctor Only)
**PUT** `/api/treatment/1`
- **Headers:** `Authorization: Bearer <doctor_token>`

**Request Body:**
```json
{
    "prescription": "Lisinopril 20mg daily",
    "notes": "Increased dosage due to poor control"
}
```

**Expected Response (200):**
```json
{
    "message": "Treatment record updated successfully."
}
```

### 8.5 Delete Treatment (Admin Only)
**DELETE** `/api/treatment/1`
- **Headers:** `Authorization: Bearer <admin_token>`

**Expected Response (200):**
```json
{
    "message": "Treatment record deleted successfully."
}
```

---

## 9. Data Export API (Patient Only)

### 9.1 Export Treatment History
**GET** `/api/patient/export`
- **Headers:** `Authorization: Bearer <patient_token>`

**Expected Response (202):**
```json
{
    "message": "Your treatment history export has been initiated. You will receive an email at patient@example.com once the export is complete.",
    "task_id": "abc123def456", 
    "status": "processing",
    "appointments_to_export": 3
}
```

**Error Tests:**
- ❌ Non-patient access: `{"message": "Access Denied. Only patients can export treatment history."}`
- ❌ No patient profile: `{"message": "Patient profile not found"}`
- ❌ No appointments: `{"message": "No treatment history found to export"}`

### 9.2 Prerequisites
```bash
# Required services
redis-server
celery -A main.celery worker --loglevel=info  
mailhog
python main.py
```

### 9.3 CSV Content
Exported file contains: Appointment ID, Doctor Name, Department, DateTime, Status, Diagnosis, Prescription, Notes

### 9.4 Email Verification
- Check MailHog: http://localhost:8025
- Email subject: "🏥 Your Treatment History Export is Ready"
- Contains CSV attachment with patient data

---

## Test Scenarios

### Complete User Journey Test

1. **Admin Setup:**
   - Login as admin (`nitin@gmail.com` / `2025`)
   - Create departments
   - View dashboard

2. **User Registration:**
   - Register doctor user
   - Register patient user

3. **Profile Creation:**
   - Admin creates doctor profile
   - Patient creates patient profile

4. **Appointment Flow:**
   - Patient schedules appointment
   - Doctor views appointments
   - Doctor creates treatment
   - Patient views treatment

### Error Handling Tests

- Test all endpoints without authentication
- Test role-based access restrictions
- Test invalid data validation
- Test non-existent resource access
- Test malformed JSON requests

### Database Dependencies

Before testing, ensure:
1. Database is created (`db.create_all()`)
2. Admin user exists
3. Default departments are created
4. At least one doctor and patient profile exist

---

## Notes

- All timestamps use ISO 8601 format
- JWT tokens expire after 12 hours
- Role validation is enforced on all protected endpoints
- Foreign key relationships are validated
- Proper HTTP status codes are returned for all scenarios