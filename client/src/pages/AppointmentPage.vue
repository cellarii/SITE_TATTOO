<script setup>
import { computed, onBeforeMount, ref } from 'vue';
import axios from "axios";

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

// const page = ref(1)
// const pageItemsCount = ref(5)

async function fetchAppointments() {
    const r = await axios.get('/api/appointments/', {
        params: {
            master: masterFilter.value,
            service: serviceFilter.value,
            year: yearFilter.value,
        }
    });
    appointments.value = r.data;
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
    masters.value = r.data.sort((a,b)=>a.username.localeCompare(b.username));
}

async function fetchClients() {
    const r = await axios.get('/api/profile/clients/')
    console.log(r.data)
    clients.value = r.data
}

async function fetchStatistics() {
    const r = await axios.get('/api/appointments/stats')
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
    masterFilter.value='all';
    fetchAppointments();
}

// const appointmentsFiltered = computed(() => {
//     return appointments.value.slice(
//         page.value * pageItemsCount.value,
//         (page.value + 1) * pageItemsCount.value
//     );
// })

// const pagesCount = computed(() => {
//     return Math.trunc(appointments.value.length / pageItemsCount.value)
// })

onBeforeMount(async () => {
    await fetchAppointments()
    await fetchServices()
    await fetchMasters()
    await fetchClients()
    await fetchStatistics()
    await fetchYears()
})

</script>
<template>
    <a href="/api/appointments/generate-word/">Скачать word</a>
    <!--<div class="container">
        <table class="table">
            <thead>
                <tr>
                    <th scope="col">#</th>
                    <th scope="col">Дата</th>
                    <th scope="col">Время</th>
                    <th scope="col">Услуга</th>
                    <th scope="col">Мастер</th>
                    <th scope="col">Клиент</th>
                    <th scope="col">Комментарий</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="a in appointmentsFiltered">
                    <th scope="row">{{ a.id }}</th>
                    <td>{{ a.date }}</td>
                    <td>{{ a.time }}</td>
                    <td>{{ a.service_instance.name }}</td>
                    <td>{{ a.master_instance.username }}</td>
                    <td>{{ a.client_instance.username }}</td>
                    <td>{{ a.comment }}</td>
                </tr>
            </tbody>
        </table>
        <nav aria-label="Page navigation example">
            <ul class="pagination justify-content-center">
                <li class="page-item" @click="page-=1">
                    <a class="page-link" href="#">Previous</a>
                </li>

                <li @click=" page = page - 1" class="page-item" v-if="page - 1 > 0"><a class="page-link">{{ page - 1 }}</a></li>
                <li class="page-item" v-if="page > 0"><span href="" class="page-link">{{ page }}</span></li>
                <li @click="page = page + 1" class="page-item" v-if="page + 1 < pagesCount"><a class="page-link">{{ page + 1 }}</a></li>
                <li @click="page = page + 2" class="page-item" v-if="page + 2 < pagesCount"><a class="page-link">{{ page + 2 }}</a></li>
                <li @click="page = page + 3" class="page-item" v-if="page + 3 < pagesCount"><a class="page-link">{{ page + 3 }}</a></li>

                <li v-for="i in pagesCount" class="page-item"><a class="page-link">{{ i }}</a></li>
                <li class="page-item" @click="page+=1">
                    <a class="page-link" href="#">Next</a>
                </li>
            </ul>
        </nav>
    </div>-->

    <div class="p-2">
        <form @submit.prevent.stop="onAppoinmentAdd">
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

        <div style="text-align: center; padding-top: 10px; padding-bottom: 8px;">
            Количество записей: {{ statistics.count }}, Среднее количество записей: {{ statistics.avg }}, Минимальный id
            в БД: {{ statistics.min }}, Максимальный id в БД: {{ statistics.max }}
        </div>

        <div>
            <div v-for="item in appointments" class="item row align-items-center">
                <div class="col">
                    Дата: {{ item.date }} {{ item.time }}<br>
                    Мастер: {{ item.master_instance.username }}<br>
                    Услуга: {{ item.service_instance.name }}<br>
                    Клиент: {{ item.client_instance.username }}<br>
                    <div v-if="item.comment">{{ item.comment }}</div>
                </div>
                <div class="col-auto">
                    <button class="btn btn-success" data-bs-toggle="modal" data-bs-target="#editAppointment"
                        @click="onAppointmentEdit(item)">
                        <i class="bi bi-pen"></i>
                    </button>
                </div>
                <div class="col-auto">
                    <button class="btn btn-danger" @click="onAppointmentDelete(item)">
                        <i class="bi bi-trash2"></i>
                    </button>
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
                    <div
                        style="display: grid">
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
</template>

<style lange="scsss" scoped>
.item {
    padding: 0.5rem;
    margin: 0.5rem 0;
    border: 1px solid silver;
    border-radius: 8px;
}
</style>
