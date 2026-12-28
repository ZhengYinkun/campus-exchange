import { createRouter, createWebHashHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import DetailView from '../views/DetailView.vue'
import PublishView from '../views/PublishView.vue'
import LoginView from '../views/LoginView.vue'
import MyView from '../views/MyView.vue'
import FavoritesView from '../views/FavoritesView.vue'
import DraftsView from '../views/DraftsView.vue'
import ProfileView from '../views/ProfileView.vue'
import UserView from '../views/UserView.vue'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/item/:id', name: 'detail', component: DetailView },
    { path: '/publish', name: 'publish', component: PublishView },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/my', name: 'my', component: MyView },
    { path: '/favorites', name: 'favorites', component: FavoritesView },
    { path: '/drafts', name: 'drafts', component: DraftsView },
    { path: '/profile', name: 'profile', component: ProfileView },
    { path: '/user/:owner', name: 'user', component: UserView },
  ],
})

export default router
