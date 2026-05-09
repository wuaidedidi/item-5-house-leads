<template>
  <div class="app-shell">
    <aside class="app-sidebar">
      <div style="display:flex;align-items:center;gap:12px;margin-bottom:18px;">
        <div style="width:42px;height:42px;border-radius:14px;background:linear-gradient(135deg,#0f766e,#2563eb);display:grid;place-items:center;font-weight:700;color:#fff;">H</div>
        <div>
          <div style="font-weight:700;font-size:16px;">家装客户线索系统</div>
          <div style="font-size:12px;color:#cbd5e1;margin-top:2px;">线索·量房·报价·签约·回访</div>
        </div>
      </div>
      <el-menu
        :default-active="$route.path"
        class="sidebar-menu"
        background-color="transparent"
        text-color="#dbeafe"
        active-text-color="#ffffff"
        router
      >
        <el-menu-item v-for="item in visibleMenus" :key="item.path" :index="item.path">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.title }}</span>
        </el-menu-item>
      </el-menu>
    </aside>
    <div class="app-main">
      <header class="app-header">
        <div style="display:flex;align-items:center;gap:10px;min-width:0;">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item>家装客户线索跟进与报价系统</el-breadcrumb-item>
            <el-breadcrumb-item>{{ pageTitle }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;justify-content:flex-end;">
          <el-tag type="success" effect="light">{{ auth.user?.roleLabel || roleLabel }}</el-tag>
          <el-dropdown @command="handleCommand">
            <span style="display:inline-flex;align-items:center;gap:8px;cursor:pointer;">
              <el-avatar :size="32" style="background:#0f766e;">{{ displayName.charAt(0) }}</el-avatar>
              <span style="font-weight:600;">{{ displayName }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>
      <main class="app-content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { ArrowDown, DataLine, House, User, Calendar, Memo, Setting } from '@element-plus/icons-vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const menus = [
  { path: '/dashboard', title: '销售看板', icon: DataLine, roles: ['admin', 'customer_consultant', 'designer', 'finance'] },
  { path: '/leads', title: '客户线索', icon: House, roles: ['admin', 'customer_consultant', 'designer', 'finance'] },
  { path: '/followups', title: '回访任务', icon: Calendar, roles: ['admin', 'customer_consultant', 'designer', 'finance'] },
  { path: '/segments', title: '客户分层', icon: Memo, roles: ['admin', 'customer_consultant', 'designer', 'finance'] },
  { path: '/users', title: '成员管理', icon: User, roles: ['admin'] },
  { path: '/profile', title: '个人中心', icon: Setting, roles: ['admin', 'customer_consultant', 'designer', 'finance'] },
]

const visibleMenus = computed(() => menus.filter((item) => auth.role === 'admin' || item.roles.includes(auth.role)))
const pageTitle = computed(() => route.meta.title || '工作台')
const displayName = computed(() => auth.user?.realName || auth.user?.real_name || '未登录')
const roleLabel = computed(() => {
  const map = {
    admin: '系统管理员',
    customer_consultant: '客户顾问',
    designer: '设计师',
    finance: '财务人员',
  }
  return map[auth.role] || '成员'
})

function handleCommand(command) {
  if (command === 'logout') {
    auth.clearAuth()
    router.push('/login')
    return
  }
  if (command === 'profile') {
    router.push('/profile')
  }
}
</script>
