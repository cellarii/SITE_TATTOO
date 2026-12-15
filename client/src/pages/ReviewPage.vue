<script setup>
import { computed, onBeforeMount, ref } from 'vue';
import axios from "axios";
import Cookies from 'js-cookie';

const appointments = ref([])
const reviewToAdd = ref({})
const reviewToEdit = ref({})
const reviews = ref([])
const statistics = ref({})

const ratingFilter = ref('all');
const yearFilter = ref('all');

const rating = [1, 2, 3, 4, 5]
const years = ref([])

async function fetchReviews() {
    const r = await axios.get('/api/reviews/', {
        params: {
            rating: ratingFilter.value,
            year: yearFilter.value
        }
    });
    reviews.value = r.data;
    fetchStatistics()
}

async function fetchAppointments() {
    const r = await axios.get('/api/appointments/')
    appointments.value = r.data

    const allYears = r.data.map(a => new Date(a.date).getFullYear())
    years.value = [...new Set(allYears)].sort((a, b) => b - a)
}

async function fetchStatistics() {
    const r = await axios.get('/api/reviews/stats',{
        params: {
            rating: ratingFilter.value,
            year: yearFilter.value
        }
    })
    statistics.value = r.data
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

async function dropFilters() {
    ratingFilter.value = 'all';
    yearFilter.value = 'all';
    fetchReviews();
}

async function onReviewAdd() {
    await axios.post('/api/reviews/', reviewToAdd.value);
    fetchReviews()
}

async function onReviewDelete(review) {
    await axios.delete(`/api/reviews/${review.id}/`);
    fetchReviews()
}

async function onReviewEdit(review) {
    reviewToEdit.value = { ...review };
}

// async function onReviewUpdate(params) {
//     const { appointment, ...review } = reviewToEdit.value;
//     await axios.put(`/api/reviews/${reviewToEdit.value.id}/`, {
//         ...review,
//         appointment: appointment.id
//     });
//     fetchReviews()
// }

async function onReviewUpdate() {
    await axios.put(`/api/reviews/${reviewToEdit.value.id}/`, {
        ...reviewToEdit.value
    });

    fetchReviews();
}

onBeforeMount(async () => {
    await fetchReviews();
    await fetchAppointments();
    await fetchStatistics()
})

// const reviewsFiltered = computed(() => {
//     return .value.slice(
//         page.value * pageItemsCount.value,
//         (page.value + 1) * pageItemsCount.value
//     );
// })

// const pagesCount = computed(() => {
//     return Math.trunc(appointments.value.length / pageItemsCount.value)
// })

</script>

<template>
    <div class="p-2">
        <form @submit.prevent.stop="onReviewAdd">
            <div class="row">
                <div class="col">
                    <div class="form-floating">
                        <input type="" class="form-control" v-model="reviewToAdd.comment" required>
                        <label for="floatingInput">Комментарий</label>
                    </div>
                </div>
                <div class="col">
                    <div class="form-floating">
                        <select class="form-select" v-model="reviewToAdd.rating" required>
                            <option :value="r" v-for="r in rating">{{ r }}</option>
                        </select>
                        <label for="floatingInput">Оценка</label>
                    </div>
                </div>
                <div class="col">
                    <div class="form-floating">
                        <select class="form-select" v-model="reviewToAdd.appointment" required>
                            <option :value="a.id" v-for="a in appointments">{{ a.date }} {{ a.time }} {{
                                a.service_instance.name
                            }}</option>
                        </select>
                        <label for="floatingInput">Запись</label>
                    </div>
                </div>
                <div class="col-auto">
                    <button class="btn btn-primary">Добавить</button>
                </div>
            </div>
        </form>

        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-top: 10px;">
            <select class="form-select" v-model="ratingFilter" @change="fetchReviews">
                <option value="all">Все оценки</option>
                <option value="good">Положительные</option>
                <option value="bad">Отрицательные</option>
            </select>

            <select class="form-select" v-model="yearFilter" @change="fetchReviews">
                <option value="all">Весь период</option>
                <option v-for="year in years" :value="String(year)">{{ year }}</option>
            </select>

            <button class="btn btn-dark w-100" @click="dropFilters">Сбросить фильтры</button>
        </div>

        <button class="btn btn-dark" @click="onInfoClick">{{ btnInfoText }}</button>
        <div style="text-align: center; padding-top: 10px; padding-bottom: 8px;" v-if="showStatistic">
            Отзывов: {{ statistics.count }}<br>
            <span v-if="statistics.count>1">
                Средняя оценка: {{ statistics.avg_rating?.toFixed(1) }}<br>
                Хороших (4-5): {{ statistics.good }}, плохих (1-3): {{ statistics.bad }}
            </span>
        </div>

        <div>
            <div v-for="item in reviews" class="item row align-items-center">
                <div class="col">
                    {{ item.appointment_instance.client_instance.username }}<br>
                    {{ item.appointment_instance.date }}, {{ item.appointment_instance.service.name }}<br>
                    Оценка: {{ item.rating }}<br>
                    {{ item.comment }}<br>
                </div>
                <div class="col-auto">
                    <button class="btn btn-success" data-bs-toggle="modal" data-bs-target="#editReview"
                        @click="onReviewEdit(item)">
                        <i class="bi bi-pen"></i>
                    </button>
                </div>
                <div class="col-auto">
                    <button class="btn btn-danger" @click="onReviewDelete(item)">
                        <i class="bi bi-trash2"></i>
                    </button>
                </div>
            </div>
        </div>
    </div>

    <div class="modal fade" id="editReview" tabindex="-1" aria-labelledby="exampleModalLabel" aria-hidden="true">
        <div class="modal-dialog modal-xl">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title" id="exampleModalLabel">Редактирование</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                </div>
                <div class="modal-body">
                    <div class="row">
                        <div class="col">
                            <div class="form-floating">
                                <input type="" class="form-control" v-model="reviewToEdit.comment">
                                <label for="floatingInput">Комментарий</label>
                            </div>
                        </div>
                        <div class="col">
                            <div class="form-floating">
                                <select class="form-select" v-model="reviewToEdit.rating">
                                    <option :value="r" v-for="r in rating">{{ r }}</option>
                                </select>
                                <label for="floatingInput">Оценка</label>
                            </div>
                        </div>
                        <div class="col">
                            <div class="form-floating">
                                <select class="form-select" v-model="reviewToEdit.appointment">
                                    <option :value="a.id" v-for="a in appointments">{{ a.date }} {{ a.time }} {{
                                        a.service_instance.name }}</option>
                                </select>
                                <label for="floatingInput">Запись</label>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                    <button type="button" class="btn btn-primary" data-bs-dismiss="modal"
                        @click="onReviewUpdate()">Сохранить</button>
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
