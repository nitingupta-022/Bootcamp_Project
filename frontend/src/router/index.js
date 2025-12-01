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

import DoctorDashboard from '@/components/DoctorDashboard.vue'
import PatientTreatmentUpdate from '@/components/PatientTreatmentUpdate.vue'
import DoctorAvilability from '@/components/DoctorAvilability.vue'

import PatientDashboard from '@/components/PatientDashboard.vue'
import ViewDepartmentDeatils from '@/components/ViewDepartmentDeatils.vue'
import ViewDoctorProfile from '@/components/ViewDoctorProfile.vue'
import PatientAppointment from '@/components/PatientAppointment.vue'
import CheckAvailability from '@/components/CheckAvailability.vue'
import P_Patient_History_Data_Export from '@/components/P_Patient_History_Data_Export.vue'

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
    },
    {
      path: '/doctor-dashboard',
      name: 'doctor-dashboard',
      component: DoctorDashboard,
    },
    {
      path: '/patient-treatment-update/:id',
      name: 'patient-treatment-update',
      component: PatientTreatmentUpdate,
      props: true
    },
    {
      path: '/doctor-availability',
      name: 'doctor-availability',
      component: DoctorAvilability,
    },
    {
      path: '/patient-dashboard',
      name: 'patient-dashboard',
      component: PatientDashboard,
    },
    {
      path: '/view-department-details/:id',
      name: 'view-department-details',
      component: ViewDepartmentDeatils,
    },
    {
      path: '/view-doctor-profile/:doctorId',
      name: 'view-doctor-profile',
      component: ViewDoctorProfile,
      props: true
    },
    {
      path: '/book-appointment',
      name: 'book-appointment',
      component: PatientAppointment
    },
    {
      path: '/check-availability/:doctorId',
      name: 'check-availability',
      component: CheckAvailability,
      props: true
    },
    { 
      path: '/patient-history-data-export/:id',
      name: 'patient-history-data-export',
      component: P_Patient_History_Data_Export,
      props: true
    }
  ],
})

export default router
