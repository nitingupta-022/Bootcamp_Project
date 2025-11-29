<template>
    <div class="container mt-5">
        <div class="row justify-content-center">
            <div class="col-md-8">
                <div class="card">
                    <div class="card-header">
                        <h5>Create Doctor</h5>
                    </div>
                    <div class="card-body">
                        <form @submit.prevent="doctorsignup">
                            <div class="form-group">
                                <label for="fullname">Full Name</label>
                                <input type="text" class="form-control" id="fullname" v-model="fullname" required>
                            </div>
                            <div class="form-group">
                                <label for="email">Email</label>
                                <input type="email" class="form-control" id="email" v-model="email" required>
                            </div>
                            <div class="form-group">
                                <label for="password">Password</label>
                                <input type="password" class="form-control" id="password" v-model="password" required>
                            </div>
                            <div class="form-group">
                                <label for="department_id">Department</label>
                                <select class="form-control" id="department_id" v-model="department_id" required>
                                    <option value="">Select Department</option>
                                    <option v-for="department in departments" :key="department.id" :value="department.id">
                                        {{ department.name }}
                                    </option>
                                </select>
                            </div>
                            <div class="form-group">
                                <label for="experience">Experience (years)</label>
                                <input type="number" class="form-control" id="experience" v-model="experience" required>
                            </div>
                            <div v-if="errorMessage" class="text-danger">{{ errorMessage }}</div>
                            <button type="submit" class="btn btn-success">Create Doctor</button>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script> 
export default {
    name: "DoctorSignup",
    data() {
        return {
            fullname: "",
            email: "",
            password: "",
            department_id: "",
            experience: "",
            departments: [],
            errorMessage: null,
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
        async doctorsignup() {
            this.errorMessage = null;
            const payload = {
                fullname: this.fullname,
                email: this.email,
                password: this.password,
                department_id: parseInt(this.department_id),
                experience: parseInt(this.experience)
            };
            try {
                const token = localStorage.getItem('adminToken');
                const response = await fetch("http://127.0.0.1:5000/api/admin/doctor", {
                    method: "POST",
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    },
                    body: JSON.stringify(payload)
                });

                const result = await response.json();
                console.log('Create doctor response:', result);
                
                if (!response.ok) {
                    this.errorMessage = result.message || "Something went wrong!";
                } else {
                    // Store the new doctor data for immediate dashboard update
                    const departmentName = this.departments.find(d => d.id === parseInt(this.department_id))?.name || '';
                    sessionStorage.setItem('newDoctor', JSON.stringify({
                        id: result.doctor_id,
                        user_id: result.user_id,
                        name: this.fullname,
                        user_email: this.email,
                        department_id: parseInt(this.department_id),
                        department_name: departmentName,
                        experience: parseInt(this.experience),
                        availability_status: 'Available'
                    }));
                    
                    alert("Doctor created successfully!");
                    this.$router.push('/admin-dashboard');
                }

            } catch (error) {
                console.error('Create doctor error:', error);
                this.errorMessage = "Unable to connect to the server."
            }
        }
    },
    async created() {
        // Check if admin token exists
        const adminToken = localStorage.getItem('adminToken');
        if (!adminToken) {
            this.$router.push('/');
        } else {
            await this.fetchDepartments();
        }
    }
}
</script>
