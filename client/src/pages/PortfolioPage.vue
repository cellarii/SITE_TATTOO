<script setup>
import { computed, onBeforeMount, ref } from 'vue';
import axios from "axios";
import Cookies from 'js-cookie';
import { filter } from 'lodash';

const portfolios = ref([])
const services = ref({})
const masters = ref({})
const portfolioToAdd = ref({})
const portfolioToEdit = ref({})
const album = ref([])

const albumAddPictureRef = ref()
const albumAddImageUrl = ref()

const portfolioForAlbumAdd = ref(null)

const statistics = ref({})

const serviceFilter = ref('all')
const masterFilter = ref('all')

const selectedPortfolio = ref(null)

async function dropFilters(prams) {
    serviceFilter.value = 'all';
    masterFilter.value = 'all';
    fetchPortfolios();
}

async function onAlbumModelOpen(portfolio) {
    portfolioForAlbumAdd.value = portfolio
    if (albumAddImageUrl.value) URL.revokeObjectURL(albumAddImageUrl.value)
    albumAddImageUrl.value = null
    if (albumAddPictureRef.value) albumAddPictureRef.value.value = ''
}

async function onAlbumAdd() {
    if (!albumAddPictureRef.value.files[0] || !portfolioForAlbumAdd.value) return

    const formData = new FormData()
    formData.append('image', albumAddPictureRef.value.files[0])
    formData.append('portfolio', portfolioForAlbumAdd.value.id)

    await axios.post('/api/album/', formData)
    fetchStatistics()
}

async function fetchPortfolios() {
    const r = await axios.get('/api/portfolios/', {
        params: {
            master: masterFilter.value,
            service: serviceFilter.value,
        }
    });
    portfolios.value = r.data;
    fetchStatistics()
}

async function fetchServices() {
    const r = await axios.get('/api/services/')
    services.value = r.data
}

async function fetchMasters() {
    const r = await axios.get('/api/profile/masters/')
    masters.value = r.data.sort((a, b) => a.username.localeCompare(b.username));
}

async function onPortfolioAdd() {
    await axios.post('/api/portfolios/', portfolioToAdd.value);
    fetchPortfolios()
}

async function onPortfolioDelete(portfolio) {
    await axios.delete(`/api/portfolios/${portfolio.id}/`);
    fetchPortfolios()
}

async function onPortfolioEdit(portfolio) {
    portfolioToEdit.value = {
        ...portfolio
    }
}

async function onPortfolioUpdate(params) {
    const { service, master } = portfolioToEdit.value;
    await axios.put(`/api/portfolios/${portfolioToEdit.value.id}/`, {
        service: service,
        master: master
    })
    fetchPortfolios()
}

async function albumAddPictureChange(params) {
    if (albumAddImageUrl.value) URL.revokeObjectURL(albumAddImageUrl.value);
    albumAddImageUrl.value = URL.createObjectURL(albumAddPictureRef.value.files[0]);
}

async function fetchStatistics() {
    const r = await axios.get('/api/portfolios/stats/', {
        params: {
            master: masterFilter.value,
            service: serviceFilter.value,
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

async function OnPortfolioImagesClick(portfolio) {
    selectedPortfolio.value = portfolio.id;
    album.value = null
    const r = await axios.get('/api/album/');
    album.value = r.data.filter(item => item.portfolio == portfolio.id);
}

const user = ref({});

async function fetchUser() {
    const response = await axios.get('/api/profile/me/');
    user.value = response.data;
}

onBeforeMount(async () => {
    await fetchPortfolios();
    await fetchServices();
    await fetchMasters();
    await fetchStatistics();
    await fetchUser()
})

</script>

<template>
    <div class="p-2">
        <form @submit.prevent.stop="onPortfolioAdd" v-if="user.is_superuser">
            <div class="row">
                <div class="col">
                    <div class="form-floating">
                        <select class="form-select" v-model="portfolioToAdd.service" required>
                            <option :value="s.id" v-for="s in services">{{ s.name }}</option>
                        </select>
                        <label for="floatingInput">Услуга</label>
                    </div>
                </div>
                <div class="col">
                    <div class="form-floating">
                        <select class="form-select" v-model="portfolioToAdd.master" required>
                            <option :value="m.id" v-for="m in masters">{{ m.username }}</option>
                        </select>
                        <label for="floatingInput">Мастер</label>
                    </div>
                </div>
                <div class="col-auto">
                    <button class="btn btn-primary">Добавить</button>
                </div>
            </div>
        </form>

        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-top: 10px;">
            <select class="form-select" v-model="serviceFilter" @change="fetchPortfolios">
                <option value="all">Все услуги</option>
                <option v-for="service in services" :value="service.id">{{ service.name }}</option>
            </select>

            <select class="form-select" v-model="masterFilter" @change="fetchPortfolios">
                <option value="all">Все мастера</option>
                <option v-for="master in masters" :value="master.id">{{ master.username }}</option>
            </select>

            <button class="btn btn-dark w-100" @click="dropFilters">Сбросить фильтры</button>
        </div>

        <button class="btn btn-dark" @click="onInfoClick">{{ btnInfoText }}</button>
        <div style="text-align: center; padding-top: 10px; padding-bottom: 8px;" v-if="showStatistic">
            Портфолио: {{ statistics.count }}<br>
            Фотографий в работах: {{ statistics.images }}<br>
            <span v-if="statistics.count > 1">
                Мастеров: {{ statistics.masters }}, услуг: {{ statistics.services }}<br>
            </span>
        </div>

        <div>
            <div v-for="item in portfolios" class="item row align-items-center">
                <div class="col">
                    Услуга: {{ item.service_instance.name }}<br>
                    Мастер: {{ item.master_instance.username }}<br>
                </div>
                <div class="col-auto">
                    <button class="btn btn-info" data-bs-toggle="modal" data-bs-target="#portfolioImages"
                        @click="OnPortfolioImagesClick(item)">
                        <i class="bi bi-images"></i>
                    </button>
                </div>
                <div v-if="user.is_superuser">
                    <div class="col-auto">
                        <button class="btn btn-warning" data-bs-toggle="modal" data-bs-target="#addAlbum"
                            @click="onAlbumModelOpen(item)">
                            <i class="bi bi-plus-circle"></i>
                        </button>
                    </div>
                    <div class="col-auto">
                        <button class="btn btn-success" data-bs-toggle="modal" data-bs-target="#editPortfolio"
                            @click="onPortfolioEdit(item)">
                            <i class="bi bi-pen"></i>
                        </button>
                    </div>
                    <div class="col-auto">
                        <button class="btn btn-danger" @click="onPortfolioDelete(item)">
                            <i class="bi bi-trash2"></i>
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <div class="modal fade" id="editPortfolio" tabindex="-1" aria-labelledby="exampleModalLabel" aria-hidden="true">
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
                                <select class="form-select" v-model="portfolioToEdit.service" required>
                                    <option :value="s.id" v-for="s in services">{{ s.name }}</option>
                                </select>
                                <label for="floatingInput">Услуга</label>
                            </div>
                        </div>
                        <div class="col">
                            <div class="form-floating">
                                <select class="form-select" v-model="portfolioToEdit.master" required>
                                    <option :value="m.id" v-for="m in masters">{{ m.username }}</option>
                                </select>
                                <label for="floatingInput">Мастер</label>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                    <button type="button" class="btn btn-primary" data-bs-dismiss="modal"
                        @click="onPortfolioUpdate()">Сохранить</button>
                </div>
            </div>
        </div>
    </div>

    <!--МОДАЛКА ДЛЯ ДОБАВЛЕНИЯ КАРТИНКИ В АЛЬБОМ-->
    <div class="modal fade" id="addAlbum" aria-hidden="true">
        <div class="modal-dialog modal-xl modal-dialog-centered" style="max-width: fit-content; width: auto;">
            <div class="modal-content" style="width: auto;">
                <div class="modal-body">
                    <div class="col-auto">
                        <input type="file" class="form-control" ref="albumAddPictureRef"
                            @change="albumAddPictureChange">
                    </div>
                    <div class="col-auto">
                        <img :src="albumAddImageUrl" style="max-height: 60px;" alt="">
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                        <button type="button" class="btn btn-primary" data-bs-dismiss="modal" @click="onAlbumAdd">
                            Сохранить
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!--МОДАЛКА С КАРУСЕЛЬЮ-->
    <div class="modal fade" id="portfolioImages" tabindex="-1" aria-hidden="true">
        <div class="modal-dialog modal-lg modal-dialog-centered">
            <div class="modal-content">

                <div class="modal-header">
                    <h5 class="modal-title">Работы портфолио</h5>

                    <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Закрыть"></button>
                </div>

                <div class="modal-body">
                    <div id="carouselExampleControls" class="carousel carousel-dark slide" data-bs-ride="carousel">
                        <div class="carousel-inner">
                            <div class="carousel-item" :class="{ active: index == 0 }" v-for="(image, index) in album">
                                <img :src=image.image class="carousel-image">
                            </div>
                        </div>
                        <button class="carousel-control-prev" type="button" data-bs-target="#carouselExampleControls"
                            data-bs-slide="prev">
                            <span class="carousel-control-prev-icon" aria-hidden="true"></span>
                            <span class="visually-hidden">Предыдущий</span>
                        </button>
                        <button class="carousel-control-next" type="button" data-bs-target="#carouselExampleControls"
                            data-bs-slide="next">
                            <span class="carousel-control-next-icon" aria-hidden="true"></span>
                            <span class="visually-hidden">Следующий</span>
                        </button>
                    </div>
                </div>

                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                        Закрыть
                    </button>
                </div>
            </div>
        </div>
    </div>
</template>

<style lange="scss" scoped>
.item {
    padding: 0.5rem;
    margin: 0.5rem 0;
    border: 1px solid silver;
    border-radius: 8px;
}

.carousel-image {
    width: 100%;
    height: 450px;
    object-fit: contain;
    object-position: center;
    margin: 0 auto;
}
</style>