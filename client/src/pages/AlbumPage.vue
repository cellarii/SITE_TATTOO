<script setup>
import { computed, onBeforeMount, ref } from 'vue';
import axios from "axios";

const album = ref([])

async function fetchAlbum() {
    const r = await axios.get('/api/album/')
    album.value = r.data
    console.log(r.data)
}

onBeforeMount(async () => {
    await fetchAlbum()
})

const pictureToView = ref({})

async function onPictureClick(picture) {
    pictureToView.value = picture
}

async function onAlbumDelete(album) {
    await axios.delete(`/api/album/${album.id}/`);
    fetchAlbum()
}
</script>

<template>
    альбомчик
    <div class="gallery">
        <div v-for="item in album" :key="item.id" class="image-box">
            <img :src="item.image" alt="Работа мастера" data-bs-target="#clickPicture" data-bs-toggle="modal"
                @click="onPictureClick(item)">

            <button class="overlay-btn" type="button" @click.stop="onAlbumDelete(item)">
                <i class="bi bi-x"></i>
            </button>
        </div>
    </div>

    <!-- МОДАЛКА ДЛЯ ПРОСМОТРА КАРТИНКИ-->
    <div class="modal fade" id="clickPicture" aria-hidden="true">
        <div class="modal-dialog modal-dialog-centered" style="max-width: fit-content; width: auto;">
            <div class="modal-content" style="width: auto;">
                <div class="modal-body">
                    <img :src="pictureToView.image" alt="" style="display: block; max-width: 500px; max-height: 500px;">
                </div>
            </div>
        </div>
    </div>

</template>

<style scoped>
/* .image-box {
    position: relative;
    display: inline-block;
}

.image-box img {
    display: block;
    max-width: 100%;
    height: auto;
}

.overlay-btn {
    position: absolute;
    bottom: 5px;
    right: 5px;
    padding: 5px 5px;
    background-color: rgba(245, 40, 145, 0.55);
    color: #fff;
    border: none;
    border-radius: 6px;
    cursor: pointer;
}

.overlay-btn:hover {
    background-color: rgba(245, 40, 145, 0.65);
} */


.gallery {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 15px;
    padding: 15px;
}

.image-box {
    position: relative;
    overflow: hidden;
    border-radius: 10px;
    aspect-ratio: 1 / 1;
}

.image-box img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    cursor: pointer;
    transition: transform 0.3s ease;
}

.image-box img:hover {
    transform: scale(1.05);
}

.overlay-btn {
    position: absolute;
    bottom: 10px;
    right: 10px;
    padding: 5px 10px;
    background-color: rgba(245, 40, 145, 0.65);
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
}

.overlay-btn:hover {
    background-color: rgba(245, 40, 145, 0.9);
}

</style>