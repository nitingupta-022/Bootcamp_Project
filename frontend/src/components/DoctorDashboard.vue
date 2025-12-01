<template>
    <nav class="navbar" style="background-color: #e3f2fd;" data-bs-theme="light">
        <div class="container-fluid">
            <a href="#" class="navbar-brand">Welcome Dr. {{ doctorName }}</a>
            <div class="d-flex">
                <button class="btn btn-outline-danger me-2" @click="logout">logout</button>
            </div>
        </div>
    </nav>

    <div class="container mt-4">
        <!-- Upcoming Appointments Section -->
        <div class="row mb-4">
            <div class="col-12">
                <h3>Upcoming Appointments</h3>
                <div class="table-responsive">
                    <table class="table table-bordered">
                        <thead>
                            <tr>
                                <th>Sr No.</th>
                                <th>Patient Name</th>
                                <th>Treatment Given</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="(appointment, index) in appointments" :key="appointment.id">
                                <td>{{ appointment.id || (1000 + index) }}</td>
                                <td>{{ appointment.patient_name }}</td>
                                <td>
                                    <button class="btn btn-sm btn-primary" 
                                        @click="updateAppointment(appointment.id)">update</button>
                                </td>
                                <td>
                                    <button class="btn btn-sm btn-success me-2" 
                                        @click="markAsComplete(appointment.id)">mark as complete</button>
                                    <button class="btn btn-sm btn-danger" 
                                        @click="cancelAppointment(appointment.id)">cancel</button>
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

        <!-- Assigned Patients Section -->
        <div class="row">
            <div class="col-12">
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h3>Assigned Patients</h3>
                    <button class="btn btn-success" @click="provideAvailability">Provide Availability</button>
                </div>
                <div class="border p-3">
                    <div v-for="patient in assignedPatients" :key="patient.id"
                        class="border-bottom p-2 d-flex justify-content-between align-items-center">
                        <span>{{ patient.name }}</span>
                        <div>
                            <button class="btn btn-sm btn-outline-primary" 
                                @click="viewPatientDetails(patient.id)">view</button>
                        </div>
                    </div>
                </div>
                <div v-if="assignedPatients.length === 0" class="text-center mt-3 p-3">
                    <p class="text-muted">No assigned patients found.</p>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: "DoctorDashboard",
    data() {
        return {
            doctorName: "",
            appointments: [],
            assignedPatients: [],
            errorMessage: null,
        };
    },
    async mounted() {
        await this.fetchDoctorData();
    },
    methods: {
        async fetchDoctorData() {
            try {
                const token = localStorage.getItem('doctorToken');

                if (!token) {
                    this.$router.push('/doctor-login');
                    return;
                }

                console.log('Fetching doctor data...');

                // Fetch doctor profile from backend
                const profileResponse = await fetch("http://127.0.0.1:5000/api/doctor/profile", {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });

                if (profileResponse.ok) {
                    const profileData = await profileResponse.json();
                    console.log('Doctor profile:', profileData);
                    this.doctorName = profileData.name || 'Doctor';
                } else {
                    console.error('Error fetching doctor profile:', await profileResponse.text());
                }

                // Fetch doctor's appointments using the appointment endpoint
                // Backend filters by doctor role automatically
                const appointmentsResponse = await fetch("http://127.0.0.1:5000/api/appointment", {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });
                
                console.log('Appointments response status:', appointmentsResponse.status);
                
                if (appointmentsResponse.ok) {
                    const result = await appointmentsResponse.json();
                    console.log('Appointments data:', result);
                    this.appointments = result.appointments || [];
                    
                    // Extract unique patients from appointments
                    const patientMap = new Map();
                    this.appointments.forEach(apt => {
                        if (!patientMap.has(apt.patient_id)) {
                            patientMap.set(apt.patient_id, {
                                id: apt.patient_id,
                                name: apt.patient_name,
                            });
                        }
                    });
                    this.assignedPatients = Array.from(patientMap.values());
                    console.log('Assigned patients:', this.assignedPatients);
                } else {
                    const error = await appointmentsResponse.json();
                    console.error('Error fetching appointments:', error);
                }

            } catch (error) {
                console.error("Error fetching doctor data:", error);
                this.errorMessage = "Unable to fetch dashboard data";
            }
        },

        logout() {
            localStorage.removeItem('doctorToken');
            this.$router.push('/');
        },

        updateAppointment(appointmentId) {
            this.$router.push(`/patient-treatment-update/${appointmentId}`);
        },

        async markAsComplete(appointmentId) {
            if (confirm('Mark this appointment as complete?')) {
                try {
                    const token = localStorage.getItem('doctorToken');
                    const response = await fetch(`http://127.0.0.1:5000/api/appointment/${appointmentId}`, {
                        method: 'PUT',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({ status: 'COMPLETED' })
                    });

                    if (response.ok) {
                        this.appointments = this.appointments.filter(a => a.id !== appointmentId);
                        alert('Appointment marked as complete');
                    } else {
                        const error = await response.json();
                        alert(error.message || 'Failed to update appointment');
                    }
                } catch (error) {
                    console.error("Error completing appointment:", error);
                    alert('Unable to connect to server');
                }
            }
        },

        async cancelAppointment(appointmentId) {
            if (confirm('Are you sure you want to cancel this appointment?')) {
                try {
                    const token = localStorage.getItem('doctorToken');
                    const response = await fetch(`http://127.0.0.1:5000/api/appointment/${appointmentId}`, {
                        method: 'PUT',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({ status: 'CANCELLED' })
                    });

                    if (response.ok) {
                        this.appointments = this.appointments.filter(a => a.id !== appointmentId);
                        alert('Appointment cancelled');
                    } else {
                        const error = await response.json();
                        alert(error.message || 'Failed to cancel appointment');
                    }
                } catch (error) {
                    console.error("Error cancelling appointment:", error);
                    alert('Unable to connect to server');
                }
            }
        },

        viewPatientHistory(patientId) {
            this.$router.push(`/patient-history/${patientId}`);
        },

        viewPatientDetails(patientId) {
            this.$router.push(`/patient-history/${patientId}`);
        },

        provideAvailability() {
            this.$router.push('/doctor-availability');
        }
    }
}
</script>
