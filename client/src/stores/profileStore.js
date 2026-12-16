import { defineStore } from "pinia";
import { ref, onBeforeMount } from "vue";
import axios from 'axios';
import Cookies from "js-cookie";
axios.defaults.xsrfCookieName = 'csrftoken';
axios.defaults.xsrfHeaderName = 'X-CSRFToken';

const useProfileStore = defineStore('profileStore', () => {
    const isAuthenticated = ref(false);
    const userName = ref(null);
    const role = ref(null);
    const totpActivated = ref(false);

    async function fetchMe(){
        const r = await axios.get('/api/profile/me');
        axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
        console.log(r.data);
        isAuthenticated.value = r.data.is_authenticated;
        userName.value = r.data.is_authenticated ? r.data.username : null;
        role.value = r.data.is_authenticated ? r.data.role : null;
        totpActivated.value = r.data.totp_activated;
    }

    async function login(username, password){
        const r = await axios.post('/api/profile/login/', {
            username: username,
            password: password,
        })
        await fetchMe();
    }

    async function logout() {
        await axios.post('/api/profile/logout/')
        fetchMe();
    }

    onBeforeMount(() => {
        fetchMe();
    })

    return {
        isAuthenticated,
        userName,
        fetchMe,
        login,
        logout,
        role,
        totpActivated
    }
})

export default useProfileStore