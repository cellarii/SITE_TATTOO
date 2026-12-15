<script setup>
import { onBeforeMount, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { storeToRefs } from 'pinia';
import axios from 'axios';
import useProfileStore from '@/stores/profileStore';

const route = useRoute();
const router = useRouter();

const serviceId = route.query.service;
const { isAuthenticated } = storeToRefs(useProfileStore());

const service = ref({})
const date = ref('')
const time = ref('')
const freeMasters = ref(null)
const master = ref(null)
const comment = ref('')
const error = ref('')
const today = new Date().toLocaleDateString('sv-SE')

function errorText(e, fallback) {
    const status = e.response?.status
    const data = e.response?.data

    if (data) {
        return Object.values(data).flat().join(' ')
    }

    return `${fallback} (${status})`
}

async function fetchService() {
    const r = await axios.get(`/api/services/${serviceId}/`)
    service.value = r.data
}

async function fetchMasters() {
    error.value = '';
    freeMasters.value = null
    master.value = null
    try {
        const r = await axios.get('/api/appointments/free-masters/', {
            params: {
                service: serviceId,
                date: date.value,
                time: time.value
            }
        })
        freeMasters.value = r.data
    } catch (e) {
        error.value = errorText(e, "Не удалось получить список мастеров")
    }
}

async function onAppointmentAdd() {
    error.value = ''
    try {
        await axios.post('/api/appointments/', {
            service: serviceId,
            date: date.value,
            time: time.value,
            master: master.value,
            comment: comment.value
        })
        router.push('/appointment')
    } catch (e) {
        error.value = errorText(e, "Не удалось сохранить запись")
    }
}

watch([date, time], () => {
    freeMasters.value = null
    master.value = null
    error.value = null
})

onBeforeMount(async () => {
    await fetchService()
})
</script>

<template>
    <div style="text-align: center;">Запись на {{ service.name }}</div>
    <div v-if="!isAuthenticated">
        <router-link to="/login">Авторизуйтесь</router-link>, чтобы записаться
    </div>

    <div v-else>
        <form class="row" @submit.prevent="fetchMasters">
            <div class="col-auto">
                <input type="date" class="form-control" v-model="date" :min="today" required>
            </div>
            <div class="col-auto">
                <input type="time" class="form-control" v-model="time" required>
            </div>
            <div class="col-auto">
                <button class="btn btn-primary">Выбрать мастера</button>
            </div>
        </form>

        <div v-if="error" class="alert alert-danger mt-2">{{ error }}</div>

        <div v-if="freeMasters" class="mt-2">
            <div v-if="freeMasters.length == 0">Свободных мастеров нет, выберите другое время</div>
            <form v-else @submit.prevent="onAppointmentAdd">
                <select class="form-select mb-2" v-model="master" required>
                    <option :value="null" disabled>Выберите мастера</option>
                    <option v-for="m in freeMasters" :value="m.id">{{ m.username }}</option>
                </select>
                <textarea class="form-control mb-2" v-model="comment" placeholder="Комментарий"></textarea>
                <button class="btn btn-success">Записаться</button>
            </form>
        </div>
    </div>
</template>

<style>
</style>