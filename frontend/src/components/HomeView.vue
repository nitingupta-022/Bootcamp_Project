<template>
  <div class="container d-flex justify-content-center align-items-center" style="min-height: 100vh;">
    <div class="card text-center" style="max-width: 600px; width: 100%;">
      <div class="card-header">
        Welcome to Hospital Management System
      </div>
      <div class="card-body d-flex justify-content-around">
        <h5 class="card-title">Choose your role:</h5>
          <router-link to="/admin-login" class="btn btn-primary mx-3">Admin</router-link>
          <router-link to="/patient-login" class="btn btn-secondary mx-3">Patient</router-link>
          <router-link to="/doctor-login" class="btn btn-danger mx-3">Doctor</router-link>
      </div>
    </div>
  </div>
</template>

<script>
export default {
    name: "HomeView",
};
</script>