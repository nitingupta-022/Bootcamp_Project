<template>
    <div class="container mt-4">
        <div class="border border-2 p-4">
            <header class="d-flex justify-content-between align-items-center mb-3 pb-2 border-bottom">
                <h1 class="h3 mb-0">Department of {{ department.name }}</h1>
                <div class="d-flex gap-2">
                    <button class="btn btn-outline-secondary me-2" @click="goBack">Back</button>
                    <button class="btn btn-outline-danger me-2" @click="logout">logout</button>
                </div>
            </header>

            <section class="mb-4">
                <h2 class="h5 mb-2">Overview</h2>
                <p class="text-muted lh-base">
                    {{ department.description || 'No description available.' }}
                </p>
                <p class="text-muted" v-if="department.doctor_count !== undefined">
                    <strong>Total Doctors:</strong> {{ department.doctor_count }}
                </p>
            </section>

            <section>
                <h2 class="h5 mb-3">Doctors' list</h2>
                <div v-if="doctors.length === 0" class="text-center text-muted py-3">
                    No doctors available in this department.
                </div>
                <div class="card mb-2" v-for="doctor in doctors" :key="doctor.id">
                    <div class="card-body d-flex justify-content-between align-items-center py-2">
                        <div>
                            <span class="fw-medium">Dr. {{ doctor.name }}</span>
                        </div>
                        <div class="d-flex gap-2">
                            <button class="btn btn-outline-info btn-sm" @click="checkAvailability(doctor.id)">
                                check availability
                            </button>
                            <button class="btn btn-primary btn-sm" @click="bookAppointment(doctor.id)">
                                book appointment
                            </button>
                            <button class="btn btn-outline-primary btn-sm" @click="viewDetails(doctor.id)">
                                view details
                            </button>
                        </div>
                    </div>
                </div>
            </section>
        </div>
    </div>
</template>

<script>
export default {
    name: 'ViewDetail',
    data() {
        return {
            department: {
                id: null,
                name: '',
                description: '',
                doctor_count: 0
            },
            doctors: [],
            loading: true,
            errorMessage: null
        }
    },
    async mounted() {
        const departmentId = this.$route.params.departmentId || this.$route.params.id;
        if (departmentId) {
            await this.fetchDepartmentDetails(departmentId);
            await this.fetchDepartmentDoctors(departmentId);
        } else {
            this.errorMessage = 'No department ID provided';
            this.loading = false;
        }
    },
    methods: {
        async fetchDepartmentDetails(departmentId) {
            try {
                const token = localStorage.getItem('patientToken');
                
                if (!token) {
                    this.$router.push('/patient-login');
                    return;
                }

                const response = await fetch(`http://127.0.0.1:5000/api/departments/${departmentId}`, {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });

                if (response.ok) {
                    const result = await response.json();
                    this.department = result;
                } else {
                    console.error('Error fetching department details:', response.status);
                    this.errorMessage = 'Unable to fetch department details';
                }
            } catch (error) {
                console.error('Error fetching department details:', error);
                this.errorMessage = 'Unable to connect to server';
            }
        },

        async fetchDepartmentDoctors(departmentId) {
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
                    // Filter doctors by department ID
                    this.doctors = (result.doctors || []).filter(
                        doctor => doctor.department_id === parseInt(departmentId)
                    );
                } else {
                    console.error('Error fetching doctors:', response.status);
                }
            } catch (error) {
                console.error('Error fetching doctors:', error);
            } finally {
                this.loading = false;
            }
        },

        bookAppointment(doctorId) {
            this.$router.push(`/book-appointment?doctorId=${doctorId}&departmentId=${this.department.id}`);
        },

        checkAvailability(doctorId) {
            // Navigate to check availability page or show modal
            this.$router.push(`/check-availability/${doctorId}`);
        },

        viewDetails(doctorId) {
            this.$router.push(`/view-doctor-profile/${doctorId}`);
        },

        goBack() {
            this.$router.back();
        },

        logout() {
            localStorage.removeItem('patientToken');
            this.$router.push('/');
        }
    }
}
</script>
