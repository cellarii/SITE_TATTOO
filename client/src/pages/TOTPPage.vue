<script setup>
import axios from 'axios';
import { ref } from 'vue';
import QrcodeVue from 'qrcode.vue'

const totp_url = ref("")
const key = ref("")
const status = ref("")

async function OnGenerateClick() {
    let r = await axios.post('/api/profile/refresh-totp/');
    totp_url.value = r.data.url;
}

async function checkKey() {
    let r = await axios.post('/api/profile/validate-totp/',{
        key: key.value
    });
    status.value = r.data.status;
}
</script>

<template>
    <div style="display: grid; gap: 8px;">
        <button type="button" class="btn btn-dark" @click="OnGenerateClick">Сгенерировать qr</button>

        <div class="row" style="gap: 4px;">
            <input type="text" class="form-control col" v-model="key">
            <button @click="checkKey" class="btn btn-dark col-auto">Проверить</button>
        </div>
        {{ status }}
        <QrcodeVue v-if="totp_url" size="250" :value="totp_url" />
    </div>
</template>

<style>

</style>