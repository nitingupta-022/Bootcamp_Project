<template>
    <div class="container mt-5">
        <div class="row justify-content-center">
            <div class="col-md-8">
                <div class="card">
                    <div class="card-header"><h5>Patient Login</h5></div>
                    <div class="card-body">
                        <form @submit.prevent="loginUser">
                            <div class="form-group">
                                <label for="email">Email</label>
                                <input type="email" class="form-control" id="email" v-model="email" required>
                            </div>
                            <div class="form-group">
                                <label for="password">Password</label>
                                <input type="password" class="form-control" id="password" v-model="password" required>
                            </div>
                            <div v-if="errorMessage" class="text-danger">{{ errorMessage }}</div>
                            <button type="submit" class="btn btn-primary">Login</button>
                            <router-link to="/patient-signup" class="btn btn-success ms-2">Sign up</router-link>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: "PatientLogin",
    data() {
        return {
            email: "",
            password: "",
            errorMessage: null,
        };
    },
    methods: {
        async loginUser() {
            this.errorMessage = null;
            const payload = {
                email: this.email,
                password: this.password
            };
            try {
                const response = await fetch("http://127.0.0.1:5000/api/login", {
                    method: "POST",
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(payload)
                });

                const result = await response.json();
                if (!response.ok) {
                    // handle error 
                    this.errorMessage = result.message || "Something went wrong!";
                } else {
                    // Validate user role
                    if (result.user_role !== 'Patient') {
                        this.errorMessage = "Access denied. This login is for patients only.";
                        return;
                    }
                    // handle success
                    alert("Login Successful");
                    localStorage.setItem('patientToken', result.token);
                    this.$router.push('/patient-dashboard');
                }

            } catch (error) {
                this.errorMessage = "Unable to connect to the server."
            }
        }
    }
}
</script>
