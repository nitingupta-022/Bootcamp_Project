import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/components/HomeView.vue'
import AdminLogin from '@/components/AdminLogin.vue'
import PatientLogin from '@/components/PatientLogin.vue'
import DoctorLogin from '@/components/DoctorLogin.vue'

import PatientSignup from '@/components/PatientSignup.vue'
import AdminDashboard from '@/components/AdminDashboard.vue'
import DoctorSignup from '@/components/DoctorSignup.vue'
import DoctorUpdate from '@/components/DoctorUpdate.vue'
import PatientUpdate from '@/components/PatientUpdate.vue'
import PatientHistory from '@/components/PatientHistory.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/admin-login',
      name: 'admin-login',
      component: AdminLogin,
    },
    {
      path: '/patient-login',
      name: 'patient-login',
      component: PatientLogin,
    },
    {
      path: '/doctor-login',
      name: 'doctor-login',
      component: DoctorLogin,
    },
    {
      path: '/patient-signup',
      name: 'patient-signup',
      component: PatientSignup,
    },
    {
      path: '/admin-dashboard',
      name: 'admin-dashboard',
      component: AdminDashboard,
    },
    {
      path: '/doctor-signup',
      name: 'doctor-signup',
      component: DoctorSignup,
    },
    {
      path: '/doctor-update/:id',
      name: 'doctor-update',
      component: DoctorUpdate,
      props: true
    },
    {
      path: '/patient-update/:id',
      name: 'patient-update',
      component: PatientUpdate,
      props: true
    },
    {
      path: '/patient-history/:id',
      name: 'patient-history',
      component: PatientHistory,
      props: true
    }
  ],
})

export default router
