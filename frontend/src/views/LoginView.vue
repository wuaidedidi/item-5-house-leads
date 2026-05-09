<template>
  <div class="login-page">
    <div class="login-shell">
      <section class="login-brand">
        <div class="login-brand-inner">
          <div class="brand-kicker">
            <el-icon><House /></el-icon>
            家装客户全流程协同
          </div>
          <h1 class="brand-title">让线索、量房、报价和回访在同一个工作台里自然流转</h1>
          <p class="brand-copy">
            面向家装公司的业务中台，帮助客户顾问、设计师、财务和管理员围绕同一客户建立统一台账，减少信息断层，提升签约效率和回访质量。
          </p>
          <div class="brand-stats">
            <div class="brand-stat">
              <strong>4</strong>
              <span>角色协同</span>
            </div>
            <div class="brand-stat">
              <strong>7</strong>
              <span>业务模块</span>
            </div>
            <div class="brand-stat">
              <strong>1</strong>
              <span>统一数据底座</span>
            </div>
          </div>
          <div class="subtle-panel" style="margin-top:6px;">
            <div class="workflow-row"><span class="workflow-dot"></span><span>线索录入后可直接分配给顾问，并同步进入量房、报价和合同流程。</span></div>
            <div class="workflow-row"><span class="workflow-dot" style="background:#38bdf8;box-shadow:0 0 0 6px rgba(56,189,248,0.14)"></span><span>回访结果可反向更新客户分层，驱动复购与转介绍机会识别。</span></div>
            <div class="workflow-row"><span class="workflow-dot" style="background:#22c55e;box-shadow:0 0 0 6px rgba(34,197,94,0.14)"></span><span>看板实时展示新增线索、量房转化率、签约金额和逾期任务。</span></div>
          </div>
        </div>
      </section>
      <section class="login-form-panel">
        <div class="login-form-card">
          <h2 class="login-title">欢迎登录</h2>
          <p class="login-desc">请输入账号信息进入工作台，查看线索、跟进客户并推进签约。</p>
          <el-tabs v-model="activeTab" class="login-tabs">
            <el-tab-pane label="登录" name="login">
              <el-form ref="loginRef" :model="loginForm" :rules="loginRules" label-position="top" status-icon>
                <el-form-item label="账号" prop="username" required>
                  <el-input v-model="loginForm.username" placeholder="请输入账号" size="large" />
                </el-form-item>
                <el-form-item label="密码" prop="password" required>
                  <el-input v-model="loginForm.password" type="password" show-password placeholder="请输入密码" size="large" />
                </el-form-item>
                <el-button type="primary" size="large" :loading="loading" style="width:100%;margin-top:4px;" @click="handleLogin">进入工作台</el-button>
              </el-form>
            </el-tab-pane>
            <el-tab-pane label="注册" name="register">
              <el-form ref="registerRef" :model="registerForm" :rules="registerRules" label-position="top" status-icon>
                <el-form-item label="账号" prop="username" required>
                  <el-input v-model="registerForm.username" placeholder="请输入账号" size="large" />
                </el-form-item>
                <el-form-item label="姓名" prop="realName" required>
                  <el-input v-model="registerForm.realName" placeholder="请输入姓名" size="large" />
                </el-form-item>
                <el-form-item label="密码" prop="password" required>
                  <el-input v-model="registerForm.password" type="password" show-password placeholder="请输入密码" size="large" />
                </el-form-item>
                <div class="form-grid-2">
                  <el-form-item label="手机号" prop="phone">
                    <el-input v-model="registerForm.phone" placeholder="可选" size="large" />
                  </el-form-item>
                  <el-form-item label="邮箱" prop="email">
                    <el-input v-model="registerForm.email" placeholder="可选" size="large" />
                  </el-form-item>
                </div>
                <el-button type="primary" plain size="large" :loading="loading" style="width:100%;margin-top:4px;" @click="handleRegister">注册并登录</el-button>
              </el-form>
            </el-tab-pane>
          </el-tabs>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { House } from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const activeTab = ref('login')
const loading = ref(false)
const loginRef = ref()
const registerRef = ref()

const loginForm = reactive({ username: '', password: '' })
const registerForm = reactive({ username: '', realName: '', password: '', phone: '', email: '' })

const commonPhoneValidator = (_, value, callback) => {
  if (!value) return callback()
  if (!/^[0-9+\-\s]{6,20}$/.test(value)) return callback(new Error('手机号格式不正确'))
  callback()
}

const commonEmailValidator = (_, value, callback) => {
  if (!value) return callback()
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) return callback(new Error('邮箱格式不正确'))
  callback()
}

const loginRules = {
  username: [{ required: true, message: '请填写账号', trigger: 'blur' }],
  password: [{ required: true, message: '请填写密码', trigger: 'blur' }],
}

const registerRules = {
  username: [{ required: true, message: '请填写账号', trigger: 'blur' }],
  realName: [{ required: true, message: '请填写姓名', trigger: 'blur' }],
  password: [{ required: true, message: '请填写密码', trigger: 'blur' }],
  phone: [{ validator: commonPhoneValidator, trigger: 'blur' }],
  email: [{ validator: commonEmailValidator, trigger: 'blur' }],
}

async function handleLogin() {
  await loginRef.value?.validate()
  loading.value = true
  try {
    await auth.login({ ...loginForm })
    ElMessage.success('登录成功')
    router.push('/dashboard')
  } finally {
    loading.value = false
  }
}

async function handleRegister() {
  await registerRef.value?.validate()
  loading.value = true
  try {
    await auth.register({
      username: registerForm.username,
      realName: registerForm.realName,
      password: registerForm.password,
      phone: registerForm.phone || null,
      email: registerForm.email || null,
    })
    await auth.login({ username: registerForm.username, password: registerForm.password })
    ElMessage.success('注册成功')
    router.push('/dashboard')
  } finally {
    loading.value = false
  }
}
</script>
