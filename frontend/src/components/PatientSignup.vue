<template>
    <div class="container mt-5">
        <div class="row justify-content-center">
            <div class="col-md-8">
                <div class="card">
                    <div class="card-header"><h5>Patient Signup</h5></div>
                    <div class="card-body">
                        <form @submit.prevent="patientsignup">
                            <div class="form-group">
                                <label for="name">Name</label>
                                <input type="text" class="form-control" id="name" v-model="name" required>
                            </div>
                            <div class="form-group">
                                <label for="email">Email</label>
                                <input type="email" class="form-control" id="email" v-model="email" required>
                            </div>
                            <div class="form-group">
                                <label for="password">Password</label>
                                <input type="password" class="form-control" id="password" v-model="password" required>
                            </div>
                            <div v-if="errorMessage" class="text-danger">{{ errorMessage }}</div>
                            <button type="submit" class="btn btn-success">Signup</button>
                            <router-link to="/patient-login" class="btn btn-primary ms-2">Already have an account? Login</router-link>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: "PatientSignup",
    data() {
        return {
            name: "",
            email: "",
            password: "",
            role: "Patient",
            errorMessage: null,
        };
    },
    methods: {
        async patientsignup() {
            this.errorMessage = null;
            const payload = {
                name: this.name,
                email: this.email,
                password: this.password,
                role: this.role
            };
            try {
                const response = await fetch("http://127.0.0.1:5000/api/signup", {
                    method: "POST",
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(payload)
                });

                const result = await response.json();
                if (!response.ok) {
                    this.errorMessage = result.message || "Something went wrong!";
                } else {
                    alert("Signup Successful! Please login.");
                    this.$router.push('/patient-login');
                }

            } catch (error) {
                this.errorMessage = "Unable to connect to the server."
            }
        }
    }
}
</script>
