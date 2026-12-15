<script setup>
import {ref} from 'vue';
import axios from 'axios';
import useProfileStore from '@/stores/profileStore';
import { storeToRefs } from 'pinia';
import { useRouter } from 'vue-router';

const username = ref('')
const password = ref('')

const profileStore = useProfileStore();
const router=useRouter()
const error=ref('')

async function onLoginClic() {
  error.value=''
  try{
    await profileStore.login(username.value, password.value);
    router.push('/service')
  } catch (e) {
    error.value="Неверный логин или пароль"
  }
}

</script>

<template>
  <div class="d-flex justify-content-center p-4">
    <form style="width: 350px" @submit.prevent.stop="onLoginClic">
      <div class="mb-3">
        <label class="form-label">Логин</label>
        <input v-model="username" required type="text" class="form-control" id="exampleInputEmail1" aria-describedby="emailHelp">
      </div>
      <div class="mb-3">
        <label class="form-label">Пароль</label>
        <input v-model="password" required type="password" class="form-control" id="exampleInputPassword1">
      </div>
      <div v-if="error" class="alert alert-danger">{{ error }}</div>
      <button class="btn btn-primary">Войти</button>
    </form>
  </div>
</template>

<style scoped>
</style>
