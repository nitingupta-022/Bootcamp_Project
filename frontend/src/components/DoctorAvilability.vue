<template>
    <div class="container mt-4">
        <div class="card" style="max-width: 600px; margin: 0 auto;">
            <div class="card-body">
                <h2 class="card-title h5 mb-3">Doctor's Availability</h2>
                
                <div v-if="loading" class="text-center py-4">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                </div>
                
                <div v-else class="table-responsive">
                    <table class="table table-bordered">
                        <thead>
                            <tr>
                                <th scope="col" class="text-center">Date</th>
                                <th scope="col" class="text-center">Morning</th>
                                <th scope="col" class="text-center">Evening</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="(day, index) in availability" :key="index">
                                <td class="text-center bg-light">
                                    <input type="date" class="form-control form-control-sm" v-model="day.date" />
                                </td>
                                <td class="text-center border-success bg-success bg-opacity-10">
                                    <select class="form-select form-select-sm" v-model="day.morning">
                                        <option value="">Not Available</option>
                                        <option value="08:00 - 12:00 am">08:00 - 12:00 am</option>
                                        <option value="09:00 - 01:00 pm">09:00 - 01:00 pm</option>
                                        <option value="10:00 - 02:00 pm">10:00 - 02:00 pm</option>
                                    </select>
                                </td>
                                <td class="text-center border-danger bg-danger bg-opacity-10">
                                    <select class="form-select form-select-sm" v-model="day.evening">
                                        <option value="">Not Available</option>
                                        <option value="04:00 - 08:00 pm">04:00 - 08:00 pm</option>
                                        <option value="05:00 - 09:00 pm">05:00 - 09:00 pm</option>
                                        <option value="06:00 - 10:00 pm">06:00 - 10:00 pm</option>
                                    </select>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
                
                <div class="d-flex justify-content-between mt-3">
                    <button class="btn btn-secondary" @click="$router.push('/doctor-dashboard')">Back</button>
                    <div>
                        <button class="btn btn-primary me-2" @click="addDay">Add Day</button>
                        <button class="btn btn-success" @click="saveAvailability">Save</button>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: 'DoctorAvailability',
    data() {
        return {
            availability: [
                { date: '', morning: '', evening: '' }
            ],
            loading: true
        }
    },
    async mounted() {
        await this.fetchAvailability();
    },
    methods: {
        async fetchAvailability() {
            try {
                const token = localStorage.getItem('doctorToken');
                
                if (!token) {
                    console.error('No doctor token found');
                    this.loading = false;
                    return;
                }
                
                const response = await fetch('http://127.0.0.1:5000/api/doctor/availability', {
                    method: 'GET',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });
                
                if (response.ok) {
                    const result = await response.json();
                    if (result.availability && result.availability.length > 0) {
                        this.availability = result.availability;
                    }
                } else {
                    console.error('Failed to fetch availability');
                }
            } catch (error) {
                console.error('Error fetching availability:', error);
            } finally {
                this.loading = false;
            }
        },

        addDay() {
            this.availability.push({ date: '', morning: '', evening: '' });
        },

        async saveAvailability() {
            try {
                const token = localStorage.getItem('doctorToken');
                
                if (!token) {
                    alert('You must be logged in as a doctor');
                    return;
                }
                
                // Filter out empty entries
                const validAvailability = this.availability.filter(day => day.date && (day.morning || day.evening));
                
                if (validAvailability.length === 0) {
                    alert('Please select at least one date and time slot');
                    return;
                }
                
                // Save availability by updating doctor's availability_status
                const response = await fetch('http://127.0.0.1:5000/api/doctor/availability', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        availability: validAvailability
                    })
                });
                
                if (!response.ok) {
                    const error = await response.json();
                    throw new Error(error.message || 'Failed to save availability');
                }
                
                alert('Availability saved successfully!');
                this.$router.push('/doctor-dashboard');
                
            } catch (error) {
                console.error('Error saving availability:', error);
                alert('Failed to save availability: ' + error.message);
            }
        }
    }
}
</script>
