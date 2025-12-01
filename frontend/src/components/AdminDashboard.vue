<template>
    <nav class="navbar" style="background-color: #e3f2fd;" data-bs-theme="light">
        <div class="container-fluid">
            <a href="#" class="navbar-brand">Welcome Admin</a>
            <div class="d-flex">
                <input type="text" class="form-control me-2" placeholder="doctor, patient, department.."
                    v-model="searchQuery" style="width: 300px;">
                <button class="btn btn-outline-primary me-2" @click="search">search</button>
                <button class="btn btn-outline-danger me-2" @click="logout">logout</button>
            </div>
        </div>
    </nav>

    <div class="container mt-4">
        <!-- Registered Doctors Section -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h3>Registered Doctors</h3>
                    <button class="btn btn-success" @click="createDoctor">create</button>
                </div>
                <div class="border p-3">
                    <div v-for="doctor in doctors" :key="doctor.id"
                        class="border-bottom p-2 d-flex justify-content-between align-items-center">
                        <span>Dr. {{ doctor.name }}</span>
                        <div>
                            <button class="btn btn-sm btn-warning me-2" @click="editDoctor(doctor.id)">edit</button>
                            <button class="btn btn-sm btn-danger" @click="deleteDoctor(doctor.id)">delete</button>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Registered Patients Section -->
        <div class="row mb-4">
            <div class="col-12">
                <h3>Registered Patients</h3>
                <div class="border p-3">
                    <div v-for="patient in patients" :key="patient.id"
                        class="border-bottom p-2 d-flex justify-content-between align-items-center">
                        <span>{{ patient.title }} {{ patient.name }}</span>
                        <div>
                            <button class="btn btn-sm btn-warning me-2" @click="editPatient(patient.id)">edit</button>
                            <button class="btn btn-sm btn-danger" @click="deletePatient(patient.id)">delete</button>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Upcoming Appointments Section -->
        <div class="row">
            <div class="col-12">
                <h3>Upcoming Appointments</h3>
                <div class="table-responsive">
                    <table class="table table-bordered">
                        <thead>
                            <tr>
                                <th>Sr No.</th>
                                <th>Patient Name</th>
                                <th>Doctor Name</th>
                                <th>Department</th>
                                <th>Patient History</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="(appointment, index) in appointments" :key="appointment.id">
                                <td>{{ appointment.id || (1000 + index) }}</td>
                                <td>{{ appointment.patient_name }}</td>
                                <td>Dr. {{ appointment.doctor_name }}</td>
                                <td>{{ appointment.department || 'Not Available' }}</td>
                                <td>
                                    <button class="btn btn-sm btn-outline-primary"
                                        @click="viewPatientHistory(appointment.patient_id)">view</button>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
                <div v-if="appointments.length === 0" class="text-center mt-3">
                    <p class="text-muted">No upcoming appointments found.</p>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: "AdminDashboard",
    data() {
        return {
            doctors: [],
            patients: [],
            appointments: [],
            searchQuery: "",
            errorMessage: null,
            allDoctors: [],
            allPatients: [],
        };
    },
    async mounted() {
        await this.fetchDashboardData();
        this.checkForUpdatedDoctor();
    },
    methods: {
        checkForUpdatedDoctor() {
            // Check if there's an updated doctor from the edit page
            const updatedDoctorData = sessionStorage.getItem('updatedDoctor');
            if (updatedDoctorData) {
                const doctor = JSON.parse(updatedDoctorData);
                sessionStorage.removeItem('updatedDoctor');
                
                // Update the doctor in the local list immediately
                const index = this.doctors.findIndex(d => d.id == doctor.id);
                if (index !== -1) {
                    this.doctors[index] = {
                        ...this.doctors[index],
                        name: doctor.name || this.doctors[index].name,
                        user_email: doctor.email || this.doctors[index].user_email,
                        department_id: doctor.department_id || this.doctors[index].department_id,
                        experience: doctor.experience || this.doctors[index].experience
                    };
                }
            }
            
            // Check if there's a newly created doctor from the create page
            const newDoctorData = sessionStorage.getItem('newDoctor');
            if (newDoctorData) {
                const doctor = JSON.parse(newDoctorData);
                sessionStorage.removeItem('newDoctor');
                
                // Add the new doctor to the list if not already present
                if (!this.doctors.find(d => d.id == doctor.id)) {
                    this.doctors.push(doctor);
                }
            }

            // Check if there's an updated patient from the edit page
            const updatedPatientData = sessionStorage.getItem('updatedPatient');
            if (updatedPatientData) {
                const patient = JSON.parse(updatedPatientData);
                sessionStorage.removeItem('updatedPatient');
                
                // Update the patient in the local list immediately
                const index = this.patients.findIndex(p => p.id == patient.id);
                if (index !== -1) {
                    this.patients[index] = {
                        ...this.patients[index],
                        name: patient.name || this.patients[index].name
                    };
                }
            }
        },
        async fetchDashboardData() {
            try {
                const token = localStorage.getItem('adminToken');
                
                if (!token) {
                    this.$router.push('/admin-login');
                    return;
                }
                
                // Fetch doctors
                const doctorsResponse = await fetch("http://127.0.0.1:5000/api/admin/doctor", {
                    method: 'GET',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });
                if (doctorsResponse.ok) {
                    const result = await doctorsResponse.json();
                    this.doctors = result.doctors || [];
                    this.allDoctors = [...this.doctors]; // Store original list
                }

                // Fetch patients
                const patientsResponse = await fetch("http://127.0.0.1:5000/api/patient", {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });
                if (patientsResponse.ok) {
                    const result = await patientsResponse.json();
                    this.patients = result.patients || [];
                    this.allPatients = [...this.patients]; // Store original list
                }

                // Fetch appointments
                const appointmentsResponse = await fetch("http://127.0.0.1:5000/api/appointment", {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });
                if (appointmentsResponse.ok) {
                    const result = await appointmentsResponse.json();
                    this.appointments = result.appointments || [];
                    console.log("Appointments data:", this.appointments); // Debug log
                }

            } catch (error) {
                console.error("Error fetching dashboard data:", error);
                this.errorMessage = "Unable to fetch dashboard data";
            }
        },

        search() {
            const query = this.searchQuery.toLowerCase().trim();
            
            if (!query) {
                // If search is empty, restore original lists
                this.doctors = [...this.allDoctors];
                this.patients = [...this.allPatients];
                return;
            }

            // Search doctors by name or department name
            this.doctors = this.allDoctors.filter(doctor => {
                const nameMatch = doctor.name && doctor.name.toLowerCase().includes(query);
                const departmentMatch = doctor.department_name && doctor.department_name.toLowerCase().includes(query);
                return nameMatch || departmentMatch;
            });

            // Search patients by name or ID
            this.patients = this.allPatients.filter(patient => {
                const nameMatch = patient.name && patient.name.toLowerCase().includes(query);
                const idMatch = patient.id && patient.id.toString().includes(query);
                const emailMatch = patient.email && patient.email.toLowerCase().includes(query);
                return nameMatch || idMatch || emailMatch;
            });

            // Show message if no results found
            if (this.doctors.length === 0 && this.patients.length === 0) {
                console.log("No results found for:", query);
            }
        },

        logout() {
            localStorage.removeItem('adminToken');
            this.$router.push('/');
        },

        createDoctor() {
            this.$router.push('/doctor-signup');
        },

        editDoctor(doctorId) {
            this.$router.push(`/doctor-update/${doctorId}`);
        },

        async deleteDoctor(doctorId) {
            if (confirm('Are you sure you want to delete this doctor?')) {
                try {
                    const token = localStorage.getItem('adminToken');
                    const response = await fetch(`http://127.0.0.1:5000/api/admin/doctor/${doctorId}`, {
                        method: 'DELETE',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });
                    
                    if (response.ok) {
                        // Remove the doctor from the local list immediately
                        this.doctors = this.doctors.filter(d => d.id !== doctorId);
                    } else {
                        const result = await response.json();
                        alert(result.message || 'Failed to delete doctor');
                    }
                } catch (error) {
                    console.error("Error deleting doctor:", error);
                    alert('Unable to connect to the server');
                }
            }
        },

        editPatient(patientId) {
            this.$router.push(`/patient-update/${patientId}`);
        },

        async deletePatient(patientId) {
            if (confirm('Are you sure you want to delete this patient?')) {
                try {
                    const token = localStorage.getItem('adminToken');
                    const response = await fetch(`http://127.0.0.1:5000/api/patient/${patientId}`, {
                        method: 'DELETE',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });
                    
                    if (response.ok) {
                        // Remove the patient from the local list immediately
                        this.patients = this.patients.filter(p => p.id !== patientId);
                    } else {
                        const result = await response.json();
                        alert(result.message || 'Failed to delete patient');
                    }
                } catch (error) {
                    console.error("Error deleting patient:", error);
                    alert('Unable to connect to the server');
                }
            }
        },

        viewPatientHistory(patientId) {
            this.$router.push(`/patient-history/${patientId}`);
        }
    }
}
</script>
