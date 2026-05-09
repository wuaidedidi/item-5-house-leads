import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import LoginView from '../views/LoginView.vue'
import AppLayout from '../layout/AppLayout.vue'
import DashboardView from '../views/DashboardView.vue'
import LeadsView from '../views/LeadsView.vue'
import FollowupsView from '../views/FollowupsView.vue'
import SegmentsView from '../views/SegmentsView.vue'
import UsersView from '../views/UsersView.vue'
import ProfileView from '../views/ProfileView.vue'

const routes = [
  { path: '/login', component: LoginView, meta: { public: true } },
  {
    path: '/',
    component: AppLayout,
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', component: DashboardView, meta: { title: '销售看板' } },
      { path: 'leads', component: LeadsView, meta: { title: '客户线索' } },
      { path: 'followups', component: FollowupsView, meta: { title: '回访任务' } },
      { path: 'segments', component: SegmentsView, meta: { title: '客户分层' } },
      { path: 'users', component: UsersView, meta: { title: '成员管理', roles: ['admin'] } },
      { path: 'profile', component: ProfileView, meta: { title: '个人中心' } },
    ],
  },
  { path: '/:pathMatch(.*)*', redirect: '/dashboard' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (to.path === '/login') {
    if (auth.isLoggedIn) return '/dashboard'
    return true
  }
  if (!auth.isLoggedIn) return '/login'
  if (!auth.ready) {
    try {
      await auth.fetchMe()
    } catch (error) {
      auth.clearAuth()
      return '/login'
    } finally {
      auth.ready = true
    }
  }
  const roles = to.meta.roles
  if (roles && roles.length && auth.role !== 'admin' && !roles.includes(auth.role)) {
    return '/dashboard'
  }
  return true
})

export default router
