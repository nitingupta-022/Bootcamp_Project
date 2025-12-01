<template>
    <nav class="navbar" style="background-color: #e3f2fd;" data-bs-theme="light">
        <div class="container-fluid">
            <a href="#" class="navbar-brand">Welcome {{ patientName }}</a>
            <div class="d-flex">
                <a href="#" class="btn btn-outline-primary me-2" @click="editProfile">edit profile</a>
                <a href="#" class="btn btn-outline-primary me-2" @click="viewHistory">History</a>
                <button class="btn btn-outline-danger" @click="logout">logout</button>
            </div>
        </div>
    </nav>

    <div class="container mt-4">
        <!-- Departments Section -->
        <div class="row mb-4">
            <div class="col-12">
                <h3>Departments</h3>
                <div class="table-responsive">
                    <table class="table table-striped table-hover">
                        <thead class="table-dark">
                            <tr>
                                <th>Department Name</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="department in departments" :key="department.id">
                                <td>{{ department.name }}</td>
                                <td>
                                    <button class="btn btn-sm btn-outline-primary"
                                        @click="viewDepartmentDetails(department.id)">
                                        view details
                                    </button>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
                <div v-if="departments.length === 0" class="text-center mt-3">
                    <p class="text-muted">No departments found.</p>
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
                                <th>Doctor Name</th>
                                <th>Deptt</th>
                                <th>Date</th>
                                <th>Time</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="(appointment, index) in upcomingAppointments" :key="appointment.id">
                                <td>{{ appointment.id }}</td>
                                <td>{{ appointment.doctor_name }}</td>
                                <td>{{ appointment.department }}</td>
                                <td>{{ formatDate(appointment.date) }}</td>
                                <td>{{ appointment.time || '08 am - 12 pm' }}</td>
                                <td>
                                    <button class="btn btn-sm btn-outline-danger"
                                        @click="cancelAppointment(appointment.id)">
                                        cancel
                                    </button>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
                <div v-if="upcomingAppointments.length === 0" class="text-center mt-3">
                    <p class="text-muted">No upcoming appointments found.</p>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: "PatientDashboard",
    data() {
        return {
            patientName: "Patient",
            patientId: null,
            appointments: [],
            departments: [],
            errorMessage: null,
        };
    },
    computed: {
        upcomingAppointments() {
            const today = new Date();
            return this.appointments.filter(appointment => {
                const appointmentDate = new Date(appointment.date);
                return appointmentDate >= today && 
                       appointment.status?.toUpperCase() !== 'CANCELLED' &&
                       appointment.status?.toUpperCase() !== 'COMPLETED';
            });
        }
    },
    async mounted() {
        await this.fetchPatientData();
        await this.fetchDepartments();
    },
    methods: {
        async fetchPatientData() {
            try {
                const token = localStorage.getItem('patientToken');

                if (!token) {
                    this.$router.push('/patient-login');
                    return;
                }

                const appointmentsResponse = await fetch("http://127.0.0.1:5000/api/appointment", {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });

                console.log('Appointments response status:', appointmentsResponse.status);

                if (appointmentsResponse.ok) {
                    const result = await appointmentsResponse.json();
                    console.log('Appointments result:', result);
                    
                    // Transform appointments to split datetime into date and time
                    this.appointments = (result.appointments || []).map(appointment => {
                        const datetime = new Date(appointment.datetime);
                        return {
                            ...appointment,
                            date: datetime.toISOString().split('T')[0],
                            time: datetime.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: true })
                        };
                    });

                    console.log('Transformed appointments:', this.appointments);

                    if (this.appointments.length > 0) {
                        this.patientName = this.appointments[0].patient_name || 'Patient';
                        this.patientId = this.appointments[0].patient_id;
                    }
                } else {
                    const errorText = await appointmentsResponse.text();
                    console.error('Failed to fetch appointments:', errorText);
                    this.errorMessage = "Failed to load appointments";
                }

            } catch (error) {
                console.error("Error fetching patient data:", error);
                this.errorMessage = "Unable to fetch patient data";
            }
        },

        async fetchDepartments() {
            try {
                const token = localStorage.getItem('patientToken');

                if (!token) {
                    console.error('No token found');
                    return;
                }

                const response = await fetch("http://127.0.0.1:5000/api/departments", {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });

                if (response.ok) {
                    const result = await response.json();
                    this.departments = result.departments || [];
                } else {
                    console.error('Error fetching departments:', response.status);
                }

            } catch (error) {
                console.error("Error fetching departments:", error);
                this.errorMessage = "Unable to fetch departments";
            }
        },

        async cancelAppointment(appointmentId) {
            if (!confirm('Are you sure you want to cancel this appointment?')) {
                return;
            }

            try {
                const token = localStorage.getItem('patientToken');
                const response = await fetch(`http://127.0.0.1:5000/api/appointment/${appointmentId}`, {
                    method: 'PUT',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        status: 'CANCELLED'
                    })
                });

                if (response.ok) {
                    await this.fetchPatientData(); // Refresh appointments
                    alert('Appointment cancelled successfully');
                } else {
                    const error = await response.json();
                    alert(error.message || 'Failed to cancel appointment');
                }
            } catch (error) {
                console.error('Error cancelling appointment:', error);
                alert('Error cancelling appointment');
            }
        },

        formatDate(dateString) {
            const date = new Date(dateString);
            return date.toLocaleDateString('en-GB');
        },

        viewDepartmentDetails(departmentId) {
            this.$router.push(`/view-department-details/${departmentId}`);
        },

        editProfile() {
            this.$router.push(`/patient-update/${this.patientId}`);
        },

        viewHistory() {
            this.$router.push(`/patient-history-data-export/${this.patientId}`);
        },

        logout() {
            localStorage.removeItem('patientToken');
            this.$router.push('/');
        }
    }
}
</script>
