<template>
    <div class="container mt-4">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h1>Patient Treatment</h1>
        </div>

        <div class="card mb-4">
            <div class="card-body">
                <h5 class="card-title">Patient Information</h5>
                <p><strong>Patient Name:</strong> {{ patientData.name }}</p>
            </div>
        </div>

        <div class="card">
            <div class="card-body">
                <h5 class="card-title">Add Treatment Record</h5>
                <form @submit.prevent="saveTreatment">
                    <div class="mb-3">
                        <label class="form-label">Diagnosis</label>
                        <textarea class="form-control" v-model="treatment.diagnosis" rows="3" required></textarea>
                    </div>

                    <div class="mb-3">
                        <label class="form-label">Prescription</label>
                        <textarea class="form-control" v-model="treatment.prescription" rows="4" required></textarea>
                    </div>

                    <div class="mb-3">
                        <label class="form-label">Notes</label>
                        <textarea class="form-control" v-model="treatment.notes" rows="3"
                            placeholder="Additional notes or observations"></textarea>
                    </div>

                    <div class="d-flex justify-content-end">
                        <button type="submit" class="btn btn-success">Save Treatment</button>
                    </div>
                    <button @click="goBack" class="btn btn-secondary">Back</button>
                </form>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: 'PatientTreatmentUpdate',
    data() {
        return {
            appointmentId: null,
            patientData: {
                name: ''
            },
            treatment: {
                diagnosis: '',
                prescription: '',
                notes: ''
            }
        }
    },
    async created() {
        this.appointmentId = this.$route.params.id
        await this.fetchPatientData()
    },
    methods: {
        async fetchPatientData() {
            try {
                const appointmentId = this.appointmentId
                const token = localStorage.getItem('doctorToken')

                // Fetch appointment details to get patient info
                const response = await fetch(`http://127.0.0.1:5000/api/appointment/${appointmentId}`, {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                })

                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`)
                }

                const data = await response.json()
                this.patientData = { name: data.patient_name }
            } catch (error) {
                console.error('Error fetching patient data:', error)
                alert('Failed to fetch patient data')
            }
        },
        async saveTreatment() {
            try {
                const appointmentId = this.appointmentId
                const token = localStorage.getItem('doctorToken')

                const treatmentData = {
                    appointment_id: appointmentId,
                    diagnosis: this.treatment.diagnosis,
                    prescription: this.treatment.prescription,
                    notes: this.treatment.notes
                }

                const response = await fetch('http://127.0.0.1:5000/api/treatment', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    },
                    body: JSON.stringify(treatmentData)
                })

                if (!response.ok) {
                    const error = await response.json()
                    throw new Error(error.message || `HTTP error! status: ${response.status}`)
                }

                alert('Treatment saved successfully!')
                this.$router.push('/doctor-dashboard')
            } catch (error) {
                console.error('Error saving treatment:', error)
                alert(`Failed to save treatment: ${error.message}`)
            }
        },
        goBack() {
            this.$router.go(-1)
        }
    }
}
</script>
