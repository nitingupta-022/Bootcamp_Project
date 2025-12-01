<template>
    <div class="container mt-4">
        <div class="card shadow-sm">
            <div class="card-header bg-primary text-white">
                <h3 class="mb-0">Book Appointment</h3>
            </div>
            <div class="card-body p-4">
                <form @submit.prevent="bookAppointment">
                    <!-- Department Selection -->
                    <div class="mb-3">
                        <label for="department" class="form-label">Select Department <span class="text-danger">*</span></label>
                        <select 
                            id="department" 
                            class="form-select" 
                            v-model="selectedDepartmentId"
                            @change="onDepartmentChange"
                            :disabled="isDepartmentFixed"
                            required>
                            <option value="">-- Select Department --</option>
                            <option v-for="dept in departments" :key="dept.id" :value="dept.id">
                                {{ dept.name }}
                            </option>
                        </select>
                        <div class="form-text text-muted" v-if="isDepartmentFixed">
                            <i class="bi bi-lock-fill"></i> Department is pre-selected and cannot be changed
                        </div>
                    </div>

                    <!-- Doctor Selection -->
                    <div class="mb-3">
                        <label for="doctor" class="form-label">Select Doctor <span class="text-danger">*</span></label>
                        <select 
                            id="doctor" 
                            class="form-select" 
                            v-model="selectedDoctorId"
                            :disabled="!selectedDepartmentId || isDoctorFixed"
                            required>
                            <option value="">-- Select Doctor --</option>
                            <option v-for="doctor in filteredDoctors" :key="doctor.id" :value="doctor.id">
                                Dr. {{ doctor.name }} 
                                <span v-if="doctor.experience">({{ doctor.experience }} years exp.)</span>
                                - {{ doctor.availability_status }}
                            </option>
                        </select>
                        <div class="form-text text-muted" v-if="isDoctorFixed">
                            <i class="bi bi-lock-fill"></i> Doctor is pre-selected and cannot be changed
                        </div>
                        <div class="form-text" v-if="!selectedDepartmentId && !isDoctorFixed">
                            Please select a department first
                        </div>
                    </div>

                    <!-- Date Selection -->
                    <div class="mb-3">
                        <label for="appointmentDate" class="form-label">Appointment Date <span class="text-danger">*</span></label>
                        <input 
                            type="date" 
                            id="appointmentDate" 
                            class="form-control" 
                            v-model="appointmentDate"
                            :min="minDate"
                            required>
                    </div>

                    <!-- Time Selection -->
                    <div class="mb-3">
                        <label for="appointmentTime" class="form-label">Appointment Time <span class="text-danger">*</span></label>
                        <select 
                            id="appointmentTime" 
                            class="form-select" 
                            v-model="appointmentTime"
                            required>
                            <option value="">-- Select Time --</option>
                            <option value="09:00">09:00 AM</option>
                            <option value="10:00">10:00 AM</option>
                            <option value="11:00">11:00 AM</option>
                            <option value="12:00">12:00 PM</option>
                            <option value="14:00">02:00 PM</option>
                            <option value="15:00">03:00 PM</option>
                            <option value="16:00">04:00 PM</option>
                            <option value="17:00">05:00 PM</option>
                        </select>
                    </div>

                    <!-- Notes (Optional) -->
                    <div class="mb-3">
                        <label for="notes" class="form-label">Additional Notes (Optional)</label>
                        <textarea 
                            id="notes" 
                            class="form-control" 
                            v-model="notes"
                            rows="3"
                            placeholder="Enter any additional information..."></textarea>
                    </div>

                    <!-- Error Message -->
                    <div v-if="errorMessage" class="alert alert-danger" role="alert">
                        {{ errorMessage }}
                    </div>

                    <!-- Success Message -->
                    <div v-if="successMessage" class="alert alert-success" role="alert">
                        {{ successMessage }}
                    </div>

                    <!-- Action Buttons -->
                    <div class="d-flex gap-2">
                        <button type="submit" class="btn btn-primary" :disabled="loading">
                            <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                            {{ loading ? 'Booking...' : 'Book Appointment' }}
                        </button>
                        <button type="button" class="btn btn-secondary" @click="goBack" :disabled="loading">
                            Cancel
                        </button>
                    </div>
                </form>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: 'PatientAppointment',
    data() {
        return {
            departments: [],
            doctors: [],
            selectedDepartmentId: '',
            selectedDoctorId: '',
            appointmentDate: '',
            appointmentTime: '',
            notes: '',
            patientId: null,
            userId: null,
            loading: false,
            errorMessage: null,
            successMessage: null,
            minDate: '',
            isDepartmentFixed: false,
            isDoctorFixed: false
        }
    },
    computed: {
        filteredDoctors() {
            if (!this.selectedDepartmentId) return [];
            return this.doctors.filter(doctor => 
                doctor.department_id === parseInt(this.selectedDepartmentId) &&
                doctor.availability_status === 'Available'
            );
        }
    },
    async mounted() {
        this.setMinDate();
        await this.fetchDepartments();
        await this.fetchDoctors();
        await this.fetchPatientProfile();
        
        // Pre-select department and doctor from query params
        const urlParams = new URLSearchParams(window.location.search);
        const doctorId = urlParams.get('doctorId');
        const departmentId = urlParams.get('departmentId');
        const date = urlParams.get('date');
        const time = urlParams.get('time');
        
        if (departmentId) {
            this.selectedDepartmentId = departmentId;
            this.isDepartmentFixed = true;
        }
        if (doctorId) {
            this.selectedDoctorId = doctorId;
            this.isDoctorFixed = true;
        }
        if (date) {
            this.appointmentDate = date;
        }
        if (time) {
            this.appointmentTime = time;
        }
    },
    methods: {
        setMinDate() {
            const today = new Date();
            this.minDate = today.toISOString().split('T')[0];
        },

        async fetchDepartments() {
            try {
                const token = localStorage.getItem('patientToken');
                const response = await fetch('http://127.0.0.1:5000/api/departments', {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });

                if (response.ok) {
                    const result = await response.json();
                    this.departments = result.departments || [];
                }
            } catch (error) {
                console.error('Error fetching departments:', error);
            }
        },

        async fetchDoctors() {
            try {
                const token = localStorage.getItem('patientToken');
                const response = await fetch('http://127.0.0.1:5000/api/doctors', {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });

                if (response.ok) {
                    const result = await response.json();
                    this.doctors = result.doctors || [];
                }
            } catch (error) {
                console.error('Error fetching doctors:', error);
            }
        },

        async fetchPatientProfile() {
            try {
                const token = localStorage.getItem('patientToken');
                
                if (!token) {
                    this.$router.push('/patient-login');
                    return;
                }

                // Try to get patient ID from appointments first
                const appointmentsResponse = await fetch('http://127.0.0.1:5000/api/appointment', {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });

                if (appointmentsResponse.ok) {
                    const result = await appointmentsResponse.json();
                    // Extract patient_id from first appointment
                    if (result.appointments && result.appointments.length > 0) {
                        this.patientId = result.appointments[0].patient_id;
                        return; // Found it, we're done
                    }
                }

                // If no appointments, decode JWT to get user info
                // JWT is in format: header.payload.signature
                const tokenParts = token.split('.');
                if (tokenParts.length === 3) {
                    try {
                        const payload = JSON.parse(atob(tokenParts[1]));
                        const userId = payload.user_id;
                        
                        // Now get patient record by user_id
                        // We need to query all patients and find the one matching our user_id
                        // Since we can't query all patients as non-admin, we'll use a different approach
                        // Let's try to create appointment and let backend handle patient lookup
                        console.log('User ID from token:', userId);
                        
                        // Store user_id to use in booking
                        this.userId = userId;
                        // We'll resolve patient_id in the backend during booking
                    } catch (e) {
                        console.error('Error parsing token:', e);
                    }
                }
            } catch (error) {
                console.error('Error fetching patient profile:', error);
            }
        },

        async fetchPatientIdFromUser() {
            // This is a fallback to get patient_id
            // You may need to implement a /api/patient/me endpoint or similar
            try {
                const token = localStorage.getItem('patientToken');
                const response = await fetch('http://127.0.0.1:5000/api/patient', {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });

                if (response.ok) {
                    const result = await response.json();
                    if (result.patients && result.patients.length > 0) {
                        this.patientId = result.patients[0].id;
                    }
                }
            } catch (error) {
                console.error('Error fetching patient ID:', error);
            }
        },

        onDepartmentChange() {
            // Reset doctor selection when department changes (only if doctor is not fixed)
            if (!this.isDoctorFixed) {
                this.selectedDoctorId = '';
            }
        },

        async bookAppointment() {
            this.errorMessage = null;
            this.successMessage = null;

            // Validate
            if (!this.selectedDoctorId || !this.appointmentDate || !this.appointmentTime) {
                this.errorMessage = 'Please fill in all required fields';
                return;
            }

            this.loading = true;

            try {
                const token = localStorage.getItem('patientToken');
                
                // Combine date and time
                const appointmentDatetime = `${this.appointmentDate}T${this.appointmentTime}:00`;

                const requestBody = {
                    doctor_id: parseInt(this.selectedDoctorId),
                    appointment_datetime: appointmentDatetime,
                    status: 'SCHEDULED'
                };

                // Include patient_id if we have it, otherwise backend will look it up
                if (this.patientId) {
                    requestBody.patient_id = this.patientId;
                }

                const response = await fetch('http://127.0.0.1:5000/api/appointment', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(requestBody)
                });

                const result = await response.json();

                if (response.ok) {
                    this.successMessage = 'Appointment booked successfully! Redirecting to dashboard...';
                    
                    // Redirect to dashboard after 1.5 seconds
                    setTimeout(() => {
                        // Force navigation and refresh
                        this.$router.push('/patient-dashboard').then(() => {
                            // Force a full page reload to ensure data is refreshed
                            window.location.reload();
                        });
                    }, 1500);
                } else {
                    this.errorMessage = result.message || 'Failed to book appointment';
                }
            } catch (error) {
                console.error('Error booking appointment:', error);
                this.errorMessage = 'Unable to connect to server. Please try again.';
            } finally {
                this.loading = false;
            }
        },

        goBack() {
            this.$router.back();
        }
    }
}
</script>

<style scoped>
.form-label {
    font-weight: 500;
}

.spinner-border-sm {
    width: 1rem;
    height: 1rem;
}
</style>
