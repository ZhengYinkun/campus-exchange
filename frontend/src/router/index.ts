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
import HistoryView from '../views/HistoryView.vue'
import InboxView from '../views/InboxView.vue'
import AdminView from '../views/AdminView.vue'
import { useAuthStore } from '../store/auth'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/item/:id', name: 'detail', component: DetailView },
    { path: '/user/:owner', name: 'user', component: UserView },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/publish', name: 'publish', component: PublishView, meta: { requiresAuth: true } },
    { path: '/my', name: 'my', component: MyView, meta: { requiresAuth: true } },
    { path: '/favorites', name: 'favorites', component: FavoritesView, meta: { requiresAuth: true } },
    { path: '/drafts', name: 'drafts', component: DraftsView, meta: { requiresAuth: true } },
    { path: '/profile', name: 'profile', component: ProfileView, meta: { requiresAuth: true } },
    { path: '/history', name: 'history', component: HistoryView, meta: { requiresAuth: true } },
    { path: '/inbox', name: 'inbox', component: InboxView, meta: { requiresAuth: true } },
    { path: '/admin', name: 'admin', component: AdminView, meta: { requiresAuth: true, requiresAdmin: true } },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (!auth.initialized) {
    await auth.restore()
    auth.initialized = true
  }
  if (to.meta.requiresAdmin && !auth.isAdmin) return { path: '/' }
  if (to.meta.requiresAuth && !auth.isLogin) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }
  return true
})

export default router
