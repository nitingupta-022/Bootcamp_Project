<template>
    <div class="container mt-4">
        <div class="card shadow-sm">
            <div class="card-header bg-white py-3">
                <h3 class="mb-0">Doctor's Availability</h3>
                <p class="text-muted mb-0" v-if="doctor.name">Dr. {{ doctor.name }} - {{ doctor.department_name }}</p>
            </div>
            <div class="card-body p-4">
                <!-- Availability Schedule -->
                <div class="table-responsive">
                    <table class="table table-bordered">
                        <thead>
                            <tr>
                                <th style="width: 200px;">Date</th>
                                <th>Morning Slot (08:00 - 12:00)</th>
                                <th>Evening Slot (04:00 - 09:00)</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="(slot, index) in availabilitySlots" :key="index">
                                <td>
                                    <div class="p-2 border text-center">
                                        {{ formatDate(slot.date) }}
                                    </div>
                                </td>
                                <td>
                                    <button 
                                        class="btn w-100 p-2"
                                        :class="getSlotClass('morning', slot)"
                                        :disabled="!slot.morningAvailable"
                                        @click="selectSlot(slot.date, 'morning')">
                                        08:00 - 12:00 am
                                    </button>
                                </td>
                                <td>
                                    <button 
                                        class="btn w-100 p-2"
                                        :class="getSlotClass('evening', slot)"
                                        :disabled="!slot.eveningAvailable"
                                        @click="selectSlot(slot.date, 'evening')">
                                        04:00 - 09:00 pm
                                    </button>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>

                <!-- Selected Slot Info -->
                <div v-if="selectedSlot" class="alert alert-info mt-3">
                    <strong>Selected:</strong> {{ formatDate(selectedSlot.date) }} - 
                    {{ selectedSlot.time === 'morning' ? '08:00 - 12:00 AM' : '04:00 - 09:00 PM' }}
                </div>

                <!-- Action Buttons -->
                <div class="d-flex gap-2 mt-3">
                    <button 
                        class="btn btn-success"
                        :disabled="!selectedSlot"
                        @click="bookAppointment">
                        Book Appointment
                    </button>
                    <button class="btn btn-secondary" @click="goBack">
                        Go Back
                    </button>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: 'CheckAvailability',
    data() {
        return {
            doctor: {
                id: null,
                name: '',
                department_name: '',
                department_id: null
            },
            availabilitySlots: [],
            selectedSlot: null,
            loading: true
        }
    },
    async mounted() {
        const doctorId = this.$route.params.doctorId || this.$route.params.id;
        if (doctorId) {
            await this.fetchDoctorInfo(doctorId);
            await this.fetchDoctorAvailability(doctorId);
        }
    },
    methods: {
        async fetchDoctorInfo(doctorId) {
            try {
                const token = localStorage.getItem('patientToken');
                const response = await fetch(`http://127.0.0.1:5000/api/doctors/${doctorId}`, {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });

                if (response.ok) {
                    const result = await response.json();
                    this.doctor = result;
                }
            } catch (error) {
                console.error('Error fetching doctor info:', error);
            }
        },

        async fetchDoctorAvailability(doctorId) {
            try {
                const token = localStorage.getItem('patientToken');
                const response = await fetch(`http://127.0.0.1:5000/api/doctors/${doctorId}`, {
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });

                if (response.ok) {
                    const result = await response.json();
                    // Parse availability_status if it contains JSON data
                    try {
                        if (result.availability_status && result.availability_status.startsWith('[')) {
                            const availabilityData = JSON.parse(result.availability_status);
                            this.parseAvailabilityData(availabilityData);
                        } else {
                            // If no availability data or old format, generate default slots
                            this.generateAvailabilitySlots();
                        }
                    } catch (e) {
                        // If parsing fails, generate default slots
                        this.generateAvailabilitySlots();
                    }
                } else {
                    this.generateAvailabilitySlots();
                }
            } catch (error) {
                console.error('Error fetching doctor availability:', error);
                this.generateAvailabilitySlots();
            }
        },

        parseAvailabilityData(availabilityData) {
            // Convert doctor's availability data to slot format
            const slots = [];
            
            availabilityData.forEach(schedule => {
                const date = new Date(schedule.date);
                slots.push({
                    date: date,
                    morningAvailable: !!schedule.morning,
                    eveningAvailable: !!schedule.evening,
                    morningSelected: false,
                    eveningSelected: false
                });
            });

            // Sort by date
            slots.sort((a, b) => a.date - b.date);
            
            this.availabilitySlots = slots.length > 0 ? slots : this.generateAvailabilitySlots();
        },

        generateAvailabilitySlots() {
            // Generate slots for the next 7 days
            const slots = [];
            const today = new Date();
            
            for (let i = 0; i < 7; i++) {
                const date = new Date(today);
                date.setDate(today.getDate() + i);
                
                // Random availability for demo (you can replace with actual API data)
                const morningAvailable = Math.random() > 0.3;
                const eveningAvailable = Math.random() > 0.3;
                
                slots.push({
                    date: date,
                    morningAvailable: morningAvailable,
                    eveningAvailable: eveningAvailable,
                    morningSelected: false,
                    eveningSelected: false
                });
            }
            
            this.availabilitySlots = slots;
        },

        getSlotClass(timeSlot, slot) {
            const isSelected = (timeSlot === 'morning' && slot.morningSelected) || 
                             (timeSlot === 'evening' && slot.eveningSelected);
            const isAvailable = timeSlot === 'morning' ? slot.morningAvailable : slot.eveningAvailable;
            
            if (isSelected) {
                return 'btn-primary';
            } else if (isAvailable) {
                return 'btn-outline-success';
            } else {
                return 'btn-outline-danger';
            }
        },

        selectSlot(date, timeSlot) {
            // Clear previous selections
            this.availabilitySlots.forEach(slot => {
                slot.morningSelected = false;
                slot.eveningSelected = false;
            });

            // Set new selection
            const selectedSlotData = this.availabilitySlots.find(slot => 
                slot.date.toDateString() === date.toDateString()
            );

            if (selectedSlotData) {
                if (timeSlot === 'morning') {
                    selectedSlotData.morningSelected = true;
                } else {
                    selectedSlotData.eveningSelected = true;
                }

                this.selectedSlot = {
                    date: date,
                    time: timeSlot
                };
            }
        },

        formatDate(date) {
            const day = String(date.getDate()).padStart(2, '0');
            const month = String(date.getMonth() + 1).padStart(2, '0');
            const year = date.getFullYear();
            return `${day}/${month}/${year}`;
        },

        bookAppointment() {
            if (!this.selectedSlot) return;

            // Determine the time based on the slot
            const time = this.selectedSlot.time === 'morning' ? '10:00' : '17:00';
            
            // Navigate to booking page with pre-filled data
            const date = this.selectedSlot.date.toISOString().split('T')[0];
            this.$router.push({
                path: '/book-appointment',
                query: {
                    doctorId: this.doctor.id,
                    departmentId: this.doctor.department_id,
                    date: date,
                    time: time
                }
            });
        },

        goBack() {
            this.$router.back();
        }
    }
}
</script>

<style scoped>
.table td {
    vertical-align: middle;
}

.btn-outline-success {
    border-width: 2px;
}

.btn-outline-danger {
    border-width: 2px;
}

.btn-primary {
    border-width: 2px;
}
</style>
