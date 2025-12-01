<template>
    <div class="container mt-4">
        <div class="card border-2 shadow-sm">
            <div class="card-body p-4">
                <h2 class="h4 mb-3">Dr. {{ doctor.name }}</h2>
                
                <div class="mb-3">
                    <p class="mb-1 text-muted">
                        <strong>Qualifications:</strong> MBBS, DM - {{ doctor.department_name }}
                    </p>
                    <p class="mb-1 text-muted">
                        <strong>Specialization:</strong> {{ doctor.department_name }}
                    </p>
                    <p class="mb-1 text-muted">
                        <strong>Experience:</strong> {{ doctor.experience }} Years Experience Overall
                    </p>
                    <p class="mb-1 text-muted">
                        ({{ doctor.experience }} years as specialist)
                    </p>
                </div>

                <div class="mb-4">
                    <p class="text-muted">
                        Dr. {{ doctor.name }} is a {{ doctor.department_name }} specialist in Indiar and has 
                        an experience of {{ doctor.experience }} years in this field.
                    </p>
                </div>

                <div class="d-flex gap-2">
                    <button class="btn btn-outline-secondary" @click="goBack">
                        Go Back
                    </button>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: 'ViewDoctorProfile',
    data() {
        return {
            doctor: {
                id: null,
                name: '',
                department_id: null,
                department_name: '',
                experience: 0,
                availability_status: ''
            },
            loading: true,
            errorMessage: null
        }
    },
    async mounted() {
        const doctorId = this.$route.params.doctorId || this.$route.params.id;
        if (doctorId) {
            await this.fetchDoctorProfile(doctorId);
        } else {
            this.errorMessage = 'No doctor ID provided';
            this.loading = false;
        }
    },
    methods: {
        async fetchDoctorProfile(doctorId) {
            try {
                const token = localStorage.getItem('patientToken');
                
                if (!token) {
                    this.$router.push('/patient-login');
                    return;
                }

                const response = await fetch(`http://127.0.0.1:5000/api/doctors/${doctorId}`, {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });

                if (response.ok) {
                    const result = await response.json();
                    this.doctor = result;
                } else {
                    console.error('Error fetching doctor profile:', response.status);
                    this.errorMessage = 'Unable to fetch doctor profile';
                }
            } catch (error) {
                console.error('Error fetching doctor profile:', error);
                this.errorMessage = 'Unable to connect to server';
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
