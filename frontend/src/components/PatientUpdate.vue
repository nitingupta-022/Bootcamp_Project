<template>
    <div class="container mt-5">
        <div class="row justify-content-center">
            <div class="col-md-8">
                <div class="card">
                    <div class="card-header">
                        <h5>Update Patient Details</h5>
                    </div>
                    <div class="card-body">
                        <form @submit.prevent="updatePatient">
                            <div class="form-group">
                                <label for="fullname">Full Name</label>
                                <input type="text" class="form-control" id="fullname" v-model="fullname" required>
                            </div>
                            <div class="form-group">
                                <label for="email">Email</label>
                                <input type="email" class="form-control" id="email" v-model="email" readonly>
                            </div>
                            <div v-if="errorMessage" class="text-danger">{{ errorMessage }}</div>
                            <button type="submit" class="btn btn-primary">Update Patient</button>
                            <button type="button" class="btn btn-secondary ml-2"
                                @click="$router.push(isPatient ? '/patient-dashboard' : '/admin-dashboard')">Cancel</button>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: "PatientUpdate",
    data() {
        return {
            fullname: "",
            email: "",
            errorMessage: null,
            patientId: null,
            isPatient: false,
        };
    },
    methods: {
        async fetchPatientDetails() {
            try {
                const token = this.isPatient ? localStorage.getItem('patientToken') : localStorage.getItem('adminToken');
                console.log('Fetching patient with ID:', this.patientId);
                console.log('Token:', token);

                const response = await fetch(`http://127.0.0.1:5000/api/patient/${this.patientId}`, {
                    method: "GET",
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    }
                });

                console.log('Response status:', response.status);

                if (response.ok) {
                    const result = await response.json();
                    console.log('Patient data received:', result);

                    // Map the fields correctly from backend response
                    // Backend returns: id, name, user_id, email
                    this.fullname = result.name;
                    this.email = result.email;

                    console.log('Form populated:', {
                        fullname: this.fullname,
                        email: this.email
                    });
                } else {
                    const errorData = await response.json();
                    console.error('Error response:', errorData);
                    this.errorMessage = errorData.message || "Failed to fetch patient details";
                }
            } catch (error) {
                console.error('Fetch error:', error);
                this.errorMessage = "Unable to connect to the server.";
            }
        },
        async updatePatient() {
            this.errorMessage = null;
            const payload = {
                name: this.fullname
            };

            console.log('Update payload:', payload);

            try {
                const token = this.isPatient ? localStorage.getItem('patientToken') : localStorage.getItem('adminToken');
                const response = await fetch(`http://127.0.0.1:5000/api/patient/${this.patientId}`, {
                    method: "PUT",
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    },
                    body: JSON.stringify(payload)
                });

                const result = await response.json();
                console.log('Update response:', result);

                if (!response.ok) {
                    this.errorMessage = result.message || "Something went wrong!";
                } else {
                    // Store updated data for immediate dashboard update
                    sessionStorage.setItem('updatedPatient', JSON.stringify({
                        id: this.patientId,
                        name: this.fullname
                    }));

                    alert("Patient updated successfully!");
                    
                    // Redirect based on user role
                    if (this.isPatient) {
                        this.$router.push('/patient-dashboard');
                    } else {
                        this.$router.push('/admin-dashboard');
                    }
                }

            } catch (error) {
                console.error('Update error:', error);
                this.errorMessage = "Unable to connect to the server."
            }
        }
    },
    async created() {
        console.log('PatientUpdate component created');

        // Check if patient or admin token exists
        // Check admin first - admin has priority
        const patientToken = localStorage.getItem('patientToken');
        const adminToken = localStorage.getItem('adminToken');
        
        console.log('Patient token exists:', !!patientToken);
        console.log('Admin token exists:', !!adminToken);

        if (adminToken) {
            this.isPatient = false;
        } else if (patientToken) {
            this.isPatient = true;
        } else {
            console.log('No token found, redirecting to home');
            this.$router.push('/');
            return;
        }

        this.patientId = this.$route.params.id;
        console.log('Patient ID from route params:', this.patientId);

        if (!this.patientId) {
            console.log('No patient ID, redirecting to dashboard');
            this.$router.push(this.isPatient ? '/patient-dashboard' : '/admin-dashboard');
            return;
        }

        console.log('Fetching patient details...');
        await this.fetchPatientDetails();
    }
}
</script>