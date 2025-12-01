<template>
    <div class="container mt-4">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h1>Patient History</h1>
            <div>
                <button @click="exportData" class="btn btn-outline-primary me-2">
                    <i class="fas fa-download"></i> Export Data
                </button>
                <button @click="goBack" class="btn btn-secondary">Back</button>
            </div>
        </div>

        <div class="card mb-4">
            <div class="card-body">
                <h5 class="card-title">Patient Information</h5>
                <div class="row">
                    <div class="col-md-4">
                        <p><strong>Patient Name:</strong> {{ patientData.name }}</p>
                    </div>
                    <div class="col-md-4">
                        <p><strong>Doctor's Name:</strong> {{ patientData.doctorName }}</p>
                    </div>
                    <div class="col-md-4">
                        <p><strong>Department:</strong> {{ patientData.department }}</p>
                    </div>
                </div>
            </div>
        </div>

        <div class="card">
            <div class="card-body">
                <h5 class="card-title">Visit History</h5>
                <div class="table-responsive">
                    <table class="table table-striped table-hover">
                        <thead class="table-dark">
                            <tr>
                                <th>Visit No.</th>
                                <th>Visit Type</th>
                                <th>Diagnosis</th>
                                <th>Prescription</th>
                                <th>Notes</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="visit in visits" :key="visit.visitNo">
                                <td>{{ visit.visitNo }}</td>
                                <td>{{ visit.visitType }}</td>
                                <td>{{ visit.diagnosis }}</td>
                                <td>{{ visit.prescription }}</td>
                                <td>{{ visit.notes }}</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: 'PatientHistory',
    data() {
        return {
            patientData: {
                name: '',
                doctorName: '',
                department: ''
            },
            visits: []
        }
    },
    async created() {
        await this.fetchPatientHistory()
    },
    methods: {
        async fetchPatientHistory() {
            try {
                const patientId = this.$route.params.id
                const token = localStorage.getItem('patientToken')

                console.log('Fetching history for patient ID:', patientId)

                const response = await fetch(`http://127.0.0.1:5000/api/patient/${patientId}/history`, {
                    method: 'GET',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    }
                })

                console.log('Response status:', response.status)

                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`)
                }

                const data = await response.json()
                console.log('Patient history data:', data)

                this.patientData = {
                    name: data.patientName,
                    doctorName: data.doctorName,
                    department: data.department
                }
                this.visits = data.visits || []
            } catch (error) {
                console.error('Error fetching patient history:', error)
                alert('Failed to fetch patient history: ' + error.message)
            }
        },
        async exportData() {
            try {
                const token = localStorage.getItem('patientToken')

                const response = await fetch('http://127.0.0.1:5000/api/patient/export', {
                    method: 'GET',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                })

                const result = await response.json()

                if (response.ok) {
                    alert(result.message || 'Export initiated! You will receive an email with your treatment history.')
                } else {
                    alert(result.message || 'Failed to initiate export')
                }
            } catch (error) {
                console.error('Error exporting data:', error)
                alert('Failed to export data: ' + error.message)
            }
        },
        goBack() {
            this.$router.go(-1)
        }
    }
}
</script>