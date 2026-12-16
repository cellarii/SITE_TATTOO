<script setup>
import { computed, onBeforeMount, ref } from 'vue';
import axios from "axios";
import useProfileStore from '@/stores/profileStore';

const profileStore = useProfileStore();

const appointments = ref([])
const services = ref([])
const masters = ref([])
const clients = ref([])
const statistics = ref({})

const appointmentToAdd = ref({})
const appointmentToEdit = ref({})

const masterFilter = ref('all')
const serviceFilter = ref('all')
const yearFilter = ref('all')
const years = ref([])

async function fetchAppointments() {
    const r = await axios.get('/api/appointments/', {
        params: {
            master: masterFilter.value,
            service: serviceFilter.value,
            year: yearFilter.value,
        }
    });
    appointments.value = r.data;
    fetchStatistics()
}

async function fetchYears(params) {
    const allYears = appointments.value.map(a => new Date(a.date).getFullYear())
    years.value = [...new Set(allYears)].sort((a, b) => b - a)
}

async function fetchServices() {
    const r = await axios.get('/api/services/', {
        params: {
            type: 'all'
        }
    });
    services.value = r.data;
}

async function fetchMasters() {
    const r = await axios.get('/api/profile/masters/')
    masters.value = r.data.sort((a, b) => a.username.localeCompare(b.username));
}

async function fetchClients() {
    const r = await axios.get('/api/profile/clients/')
    console.log(r.data)
    clients.value = r.data
}

async function fetchStatistics() {
    const r = await axios.get('/api/appointments/stats/', {
        params: {
            master: masterFilter.value,
            service: serviceFilter.value,
            year: yearFilter.value,
        }
    })
    statistics.value = r.data
}

async function onAppoinmentAdd() {
    await axios.post('/api/appointments/', appointmentToAdd.value)
    fetchAppointments()
}

async function onAppointmentDelete(item) {
    await axios.delete(`/api/appointments/${item.id}/`)
    fetchAppointments()
}

async function onAppointmentEdit(appointment) {
    appointmentToEdit.value = {
        ...appointment,
        service: appointment.service,
        master: appointment.master,
        client: appointment.client,
    };
}

async function onAppointmentUpdate(params) {
    const { service, master, client, ...appointment } = appointmentToEdit.value;
    await axios.put(`/api/appointments/${appointmentToEdit.value.id}/`, {
        ...appointment,
        service: service,
        master: master,
        client: client
    });
    fetchAppointments()
}

async function dropFilters() {
    serviceFilter.value = 'all';
    yearFilter.value = 'all';
    masterFilter.value = 'all';
    fetchAppointments();
}

const showStatistic = ref(false)
const btnInfoText = ref('Показать статистику')

function onInfoClick() {
    showStatistic.value = !showStatistic.value;

    if (showStatistic.value) {
        btnInfoText.value = 'Скрыть статистику';
    } else {
        btnInfoText.value = 'Показать статистику';
    }
}

const user = ref({});

async function fetchUser() {
    const response = await axios.get('/api/profile/me/');
    user.value = response.data;
}

const reviewToAdd = ref({})
const reviewError = ref('')
const closeReviewRef = ref()

function isPast(item) {
    return new Date(`${item.date}T${item.time}`) < new Date()
}

function onReviewOpen(item) {
    reviewToAdd.value = { appointment: item.id, rating: null, comment: '' }
    reviewError.value = ''
}

async function onReviewAdd() {
    if (!reviewToAdd.value.rating) {
        reviewError.value = 'Выберите оценку'
        return
    }
    try {
        await axios.post('/api/reviews/', reviewToAdd.value)
        fetchUser()
        closeReviewRef.value.click()
    } catch (e) {
        const data = e.response?.data
        if (data) {
            reviewError.value = Object.values(data).flat().join(' ')
        } else {
            reviewError.value = 'Не удалось сохранить отзыв'
        }
    }
}

onBeforeMount(async () => {
    await fetchAppointments()
    await fetchServices()
    await fetchMasters()
    await fetchClients()
    await fetchStatistics()
    await fetchYears()
    await fetchUser()
})

</script>
<template>
    <a href="/api/appointments/generate-word/">Скачать word</a>
    <div class="p-2">
        <form @submit.prevent.stop="onAppoinmentAdd" v-if="user.is_superuser">
            <div class="row">
                <div class="col">
                    <div class="form-floating">
                        <input type="date" step="1" class="form-control" v-model="appointmentToAdd.date">
                        <label for="floatingInput">Дата</label>
                    </div>
                </div>
                <div class="col">
                    <div class="form-floating">
                        <input type="time" class="form-control" v-model="appointmentToAdd.time">
                        <label for="floatingInput">Время</label>
                    </div>
                </div>
                <div class="col">
                    <div class="form-floating">
                        <select class="form-select" v-model="appointmentToAdd.service">
                            <option :value="s.id" v-for="s in services">{{ s.name }}</option>
                        </select>
                        <label for="floatingInput">Услуга</label>
                    </div>
                </div>
                <div class="col">
                    <div class="form-floating">
                        <select class="form-select" v-model="appointmentToAdd.master">
                            <option :value="m.id" v-for="m in masters">{{ m.username }}</option>
                        </select>
                        <label for="floatingInput">Мастер</label>
                    </div>
                </div>
                <div class="col">
                    <div class="form-floating">
                        <select class="form-select" v-model="appointmentToAdd.client">
                            <option :value="c.id" v-for="c in clients">{{ c.username }}</option>
                        </select>
                        <label for="floatingInput">Клиент</label>
                    </div>
                </div>
                <div class="col">
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="appointmentToAdd.comment">
                        <label for="floatingInput">Комментарий</label>
                    </div>
                </div>
                <div class="col-auto">
                    <button class="btn btn-primary">Добавить</button>
                </div>
            </div>
        </form>

        <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; margin-top: 10px;">
            <select class="form-select" v-model="yearFilter" @change="fetchAppointments">
                <option value="all">Весь период</option>
                <option v-for="year in years" :value="String(year)">{{ year }}</option>
            </select>

            <select class="form-select" v-model="serviceFilter" @change="fetchAppointments">
                <option value="all">Все услуги</option>
                <option v-for="service in services" :value="service.id">{{ service.name }}</option>
            </select>

            <select class="form-select" v-model="masterFilter" @change="fetchAppointments">
                <option value="all">Все мастера</option>
                <option v-for="master in masters" :value="master.id">{{ master.username }}</option>
            </select>

            <button class="btn btn-dark w-100" @click="dropFilters">Сбросить фильтры</button>
        </div>

        <button class="btn btn-warning" style="margin: 2px;"><a href="/api/appointments/generate-word/" style="text-decoration: none; color: inherit;">Скачать данные в word</a></button>

        <button class="btn btn-dark" @click="onInfoClick">{{ btnInfoText }}</button>
        <div style="text-align: center; padding-top: 10px; padding-bottom: 8px;" v-if="showStatistic">
            Записей: {{ statistics.count }}<br>
            <span v-if="statistics.count > 1">
                Предстоящих: {{ statistics.soon }}<br>
                Общая стоимость: {{ statistics.total_price }}<br>
                Средняя стоимость: {{ Math.round(statistics.avg_price) }}
            </span>
        </div>

        <div>
            <div v-for="item in appointments" class="item d-flex align-items-center gap-2">
                <div class="flex-grow-1">
                    Дата: {{ item.date }} {{ item.time }}<br>
                    Мастер: {{ item.master_instance.username }}<br>
                    Услуга: {{ item.service_instance.name }}<br>
                    Клиент: {{ item.client_instance.username }}<br>
                    <div v-if="item.comment">{{ item.comment }}</div>
                </div>
                <div v-if="(user.is_superuser || profileStore.role == 'client') && !isPast(item)">
                    <div class="">
                        <button class="btn btn-success" data-bs-toggle="modal" data-bs-target="#editAppointment"
                            @click="onAppointmentEdit(item)">
                            <i class="bi bi-pen"></i>
                        </button>
                    </div>
                </div>

                <div class="" v-if="user.role == 'client' && isPast(item)">
                    <button v-if="user.totp_activated" class="btn btn-warning" data-bs-toggle="modal"
                        data-bs-target="#addReview" @click="onReviewOpen(item)">Оставить отзыв</button>
                    <router-link v-else to="/totp">Чтобы оставить отзыв, пройдите 2FA</router-link>
                </div>

                <div v-if="user.is_superuser">
                    <div class="">
                        <button class="btn btn-danger" @click="onAppointmentDelete(item)">
                            <i class="bi bi-trash2"></i>
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <div class="modal fade" id="editAppointment" tabindex="-1" aria-labelledby="exampleModalLabel" aria-hidden="true">
        <div class="modal-dialog modal-xl">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title" id="exampleModalLabel">Редактирование</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                </div>
                <div class="modal-body">
                    <div style="display: grid">
                        <div class="row">
                            <div class="col">
                                <div class="form-floating">
                                    <input type="date" step="1" class="form-control" v-model="appointmentToEdit.date">
                                    <label for="floatingInput">Дата</label>
                                </div>
                            </div>
                            <div class="col">
                                <div class="form-floating">
                                    <input type="time" class="form-control" v-model="appointmentToEdit.time">
                                    <label for="floatingInput">Время</label>
                                </div>
                            </div>
                            <div class="col">
                                <div class="form-floating">
                                    <select class="form-select" v-model="appointmentToEdit.service">
                                        <option :value="s.id" v-for="s in services">{{ s.name }}</option>
                                    </select>
                                    <label for="floatingInput">Услуга</label>
                                </div>
                            </div>
                            <div class="col">
                                <div class="form-floating">
                                    <select class="form-select" v-model="appointmentToEdit.master">
                                        <option :value="m.id" v-for="m in masters">{{ m.username }}</option>
                                    </select>
                                    <label for="floatingInput">Мастер</label>
                                </div>
                            </div>
                            <div class="col">
                                <div class="form-floating">
                                    <select class="form-select" v-model="appointmentToEdit.client">
                                        <option :value="c.id" v-for="c in clients">{{ c.username }}</option>
                                    </select>
                                    <label for="floatingInput">Клиент</label>
                                </div>
                            </div>
                            <div class="col">
                                <div class="form-floating">
                                    <input type="text" class="form-control" v-model="appointmentToEdit.comment">
                                    <label for="floatingInput">Комментарий</label>
                                </div>
                            </div>
                        </div>
                    </div>

                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                    <button type="button" class="btn btn-primary" data-bs-dismiss="modal"
                        @click="onAppointmentUpdate()">Сохранить</button>
                </div>
            </div>
        </div>
    </div>

    <div class="modal fade" id="addReview" tabindex="-1" aria-hidden="true">
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">Расскажите о ввших впечатлениях</h5>
                    <button ref="closeReviewRef" type="button" class="btn-close" data-bs-dismiss="modal"
                        aria-label="Close"></button>
                </div>
                <div class="modal-body">
                    <select class="form-select mb-2" v-model="reviewToAdd.rating">
                        <option :value="null" disabled>Оценка</option>
                        <option v-for="n in 5" :value="n">{{ n }}</option>
                    </select>
                    <textarea class="form-control" v-model="reviewToAdd.comment" placeholder="Комментарий"></textarea>
                    <div v-if="reviewError" class="alert alert-danger mt-2">{{ reviewError }}</div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                    <button type="button" class="btn btn-primary" @click="onReviewAdd">Сохранить</button>
                </div>
            </div>
        </div>
    </div>
</template>

<style lange="scsss" scoped>
.item {
    padding: 0.5rem;
    margin: 0.5rem 0;
    border: 1px solid silver;
    border-radius: 8px;
}
</style>
