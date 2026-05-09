<template>
  <div class="page-section">
    <div class="section-head">
      <div>
        <h2 class="section-title">个人中心</h2>
        <p class="section-subtitle">修改个人资料和登录密码，更新后右上角信息会同步刷新。</p>
      </div>
    </div>
    <div class="section-body">
      <div class="detail-grid">
        <div class="page-section">
          <div class="section-head"><div><h3 class="section-title">基础资料</h3><p class="section-subtitle">姓名、手机号和邮箱支持空值或有效格式提交。</p></div></div>
          <div class="section-body">
            <el-form ref="profileRef" :model="profileForm" :rules="profileRules" label-width="96px" class="form-medium" status-icon>
              <el-form-item label="账号">
                <el-input :model-value="auth.user?.username" disabled />
              </el-form-item>
              <el-form-item label="姓名" prop="realName" required>
                <el-input v-model="profileForm.realName" />
              </el-form-item>
              <el-form-item label="手机号" prop="phone">
                <el-input v-model="profileForm.phone" />
              </el-form-item>
              <el-form-item label="邮箱" prop="email">
                <el-input v-model="profileForm.email" />
              </el-form-item>
              <el-button type="primary" :loading="savingProfile" @click="saveProfile">保存资料</el-button>
            </el-form>
          </div>
        </div>
        <div class="page-section">
          <div class="section-head"><div><h3 class="section-title">修改密码</h3><p class="section-subtitle">修改后请重新登录。</p></div></div>
          <div class="section-body">
            <el-form ref="passwordRef" :model="passwordForm" :rules="passwordRules" label-width="96px" class="form-narrow" status-icon>
              <el-form-item label="原密码" prop="oldPassword" required>
                <el-input v-model="passwordForm.oldPassword" type="password" show-password />
              </el-form-item>
              <el-form-item label="新密码" prop="newPassword" required>
                <el-input v-model="passwordForm.newPassword" type="password" show-password />
              </el-form-item>
              <el-form-item label="确认密码" prop="confirmPassword" required>
                <el-input v-model="passwordForm.confirmPassword" type="password" show-password />
              </el-form-item>
              <el-button type="warning" :loading="savingPassword" @click="savePassword">修改密码</el-button>
            </el-form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const profileRef = ref()
const passwordRef = ref()
const savingProfile = ref(false)
const savingPassword = ref(false)

const profileForm = reactive({
  realName: auth.user?.realName || auth.user?.real_name || '',
  phone: auth.user?.phone || '',
  email: auth.user?.email || '',
})

const passwordForm = reactive({ oldPassword: '', newPassword: '', confirmPassword: '' })

const profileRules = {
  realName: [{ required: true, message: '请填写姓名', trigger: 'blur' }],
  phone: [{ validator: (_, value, callback) => (!value || /^[0-9+\-\s]{6,20}$/.test(value) ? callback() : callback(new Error('手机号格式不正确'))), trigger: 'blur' }],
  email: [{ validator: (_, value, callback) => (!value || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value) ? callback() : callback(new Error('邮箱格式不正确'))), trigger: 'blur' }],
}

const passwordRules = {
  oldPassword: [{ required: true, message: '请填写原密码', trigger: 'blur' }],
  newPassword: [{ required: true, message: '请填写新密码', trigger: 'blur' }],
  confirmPassword: [{ required: true, message: '请再次填写新密码', trigger: 'blur' }],
}

async function saveProfile() {
  await profileRef.value?.validate()
  savingProfile.value = true
  try {
    const user = await auth.updateMe({
      realName: profileForm.realName,
      phone: profileForm.phone || null,
      email: profileForm.email || null,
    })
    ElMessage.success('资料已更新')
    auth.setUser(user)
  } finally {
    savingProfile.value = false
  }
}

async function savePassword() {
  await passwordRef.value?.validate()
  if (passwordForm.newPassword !== passwordForm.confirmPassword) {
    ElMessage.error('两次输入的新密码不一致')
    return
  }
  savingPassword.value = true
  try {
    await auth.changePassword({ oldPassword: passwordForm.oldPassword, newPassword: passwordForm.newPassword })
    ElMessage.success('密码已修改，请重新登录')
    auth.clearAuth()
    router.push('/login')
  } finally {
    savingPassword.value = false
  }
}
</script>
