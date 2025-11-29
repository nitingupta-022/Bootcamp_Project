<template>
    <div class="container mt-5">
        <div class="row justify-content-center">
            <div class="col-md-8">
                <div class="card">
                    <div class="card-header">
                        <h5>Update Doctor Details</h5>
                    </div>
                    <div class="card-body">
                        <form @submit.prevent="updateDoctor">
                            <div class="form-group">
                                <label for="fullname">Full Name</label>
                                <input type="text" class="form-control" id="fullname" v-model="fullname" required>
                            </div>
                            <div class="form-group">
                                <label for="email">Email</label>
                                <input type="email" class="form-control" id="email" v-model="email" required>
                            </div>
                            <div class="form-group">
                                <label for="password">Password (leave blank to keep current)</label>
                                <input type="password" class="form-control" id="password" v-model="password">
                            </div>
                            <div class="form-group">
                                <label for="department_id">Department</label>
                                <select class="form-control" id="department_id" v-model="department_id" required>
                                    <option value="">Select Department</option>
                                    <option v-for="department in departments" :key="department.id"
                                        :value="department.id">
                                        {{ department.name }}
                                    </option>
                                </select>
                            </div>
                            <div class="form-group">
                                <label for="experience">Experience (years)</label>
                                <input type="number" class="form-control" id="experience" v-model="experience" required>
                            </div>
                            <div v-if="errorMessage" class="text-danger">{{ errorMessage }}</div>
                            <button type="submit" class="btn btn-primary">Update Doctor</button>
                            <button type="button" class="btn btn-secondary ml-2" @click="$router.push('/admin-dashboard')">Cancel</button>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: "DoctorUpdate",
    data() {
        return {
            fullname: "",
            email: "",
            password: "",
            department_id: "",
            experience: "",
            departments: [],
            errorMessage: null,
            doctorId: null,
        };
    },
    methods: {
        async fetchDepartments() {
            try {
                const token = localStorage.getItem('adminToken');
                const response = await fetch("http://127.0.0.1:5000/api/admin/department", {
                    method: "GET",
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    }
                });

                if (response.ok) {
                    const result = await response.json();
                    this.departments = result.departments || [];
                } else {
                    console.error("Failed to fetch departments");
                }
            } catch (error) {
                console.error("Failed to fetch departments:", error);
            }
        },
        async fetchDoctorDetails() {
            try {
                const token = localStorage.getItem('adminToken');
                console.log('Fetching doctor with ID:', this.doctorId);
                console.log('Token:', token);
                
                const response = await fetch(`http://127.0.0.1:5000/api/admin/doctor/${this.doctorId}`, {
                    method: "GET",
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    }
                });

                console.log('Response status:', response.status);
                
                if (response.ok) {
                    const result = await response.json();
                    console.log('Doctor data received:', result);
                    
                    // Map the fields correctly from backend response
                    this.fullname = result.doctor.fullname;
                    this.email = result.doctor.email;
                    this.department_id = result.doctor.department_id;
                    this.experience = result.doctor.experience;
                    
                    console.log('Form populated:', {
                        fullname: this.fullname,
                        email: this.email,
                        department_id: this.department_id,
                        experience: this.experience
                    });
                } else {
                    const errorData = await response.json();
                    console.error('Error response:', errorData);
                    this.errorMessage = errorData.message || "Failed to fetch doctor details";
                }
            } catch (error) {
                console.error('Fetch error:', error);
                this.errorMessage = "Unable to connect to the server.";
            }
        },
        async updateDoctor() {
            this.errorMessage = null;
            const payload = {
                name: this.fullname,  // Backend expects 'name', not 'fullname'
                email: this.email,
                department_id: parseInt(this.department_id),
                experience: parseInt(this.experience)
            };

            // Only include password if it's provided
            if (this.password && this.password.trim()) {
                payload.password = this.password;
            }

            console.log('Update payload:', payload);

            try {
                const token = localStorage.getItem('adminToken');
                const response = await fetch(`http://127.0.0.1:5000/api/admin/doctor/${this.doctorId}`, {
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
                    sessionStorage.setItem('updatedDoctor', JSON.stringify({
                        id: this.doctorId,
                        name: this.fullname,
                        email: this.email,
                        department_id: this.department_id,
                        experience: this.experience
                    }));
                    
                    alert("Doctor updated successfully!");
                    this.$router.push('/admin-dashboard');
                }

            } catch (error) {
                console.error('Update error:', error);
                this.errorMessage = "Unable to connect to the server."
            }
        }
    },
    async created() {
        console.log('DoctorUpdate component created');
        
        // Check if admin token exists
        const adminToken = localStorage.getItem('adminToken');
        console.log('Admin token exists:', !!adminToken);
        
        if (!adminToken) {
            console.log('No admin token, redirecting to home');
            this.$router.push('/');
        } else {
            this.doctorId = this.$route.params.id;
            console.log('Doctor ID from route params:', this.doctorId);
            
            if (!this.doctorId) {
                console.log('No doctor ID, redirecting to dashboard');
                this.$router.push('/admin-dashboard');
                return;
            }
            
            console.log('Fetching departments...');
            await this.fetchDepartments();
            
            console.log('Fetching doctor details...');
            await this.fetchDoctorDetails();
        }
    }
}
</script>
