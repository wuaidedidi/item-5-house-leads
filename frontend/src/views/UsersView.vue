<template>
  <div class="page-section">
    <div class="section-head">
      <div>
        <h2 class="section-title">成员管理</h2>
        <p class="section-subtitle">仅管理员可查看和调整成员角色、状态和基础资料。</p>
      </div>
      <el-button :icon="RefreshRight" @click="loadData">刷新</el-button>
    </div>
    <div class="section-body">
      <div class="table-wrap">
        <el-table :data="rows" border style="width:100%;" row-key="id">
          <el-table-column prop="username" label="账号" min-width="160" />
          <el-table-column prop="realName" label="姓名" min-width="140" />
          <el-table-column prop="role" label="角色" min-width="160" />
          <el-table-column prop="status" label="状态" min-width="120" />
          <el-table-column prop="phone" label="手机号" min-width="160" />
          <el-table-column prop="email" label="邮箱" min-width="220" />
          <el-table-column label="操作" width="240" fixed="right">
            <template #default="{ row }">
              <el-button type="primary" link @click="openEdit(row)">编辑</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <el-dialog v-model="editVisible" title="编辑成员" width="760px" class="dialog-card">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="96px" status-icon>
        <div class="form-grid-2">
          <el-form-item label="账号">
            <el-input :model-value="form.username" disabled />
          </el-form-item>
          <el-form-item label="姓名" prop="realName" required>
            <el-input v-model="form.realName" />
          </el-form-item>
          <el-form-item label="角色" prop="role" required>
            <el-select v-model="form.role" class="select-tighter w-full" :disabled="isSelf">
              <el-option label="系统管理员" value="admin" />
              <el-option label="客户顾问" value="customer_consultant" />
              <el-option label="设计师" value="designer" />
              <el-option label="财务人员" value="finance" />
            </el-select>
          </el-form-item>
          <el-form-item label="状态" prop="status" required>
            <el-select v-model="form.status" class="select-tighter w-full" :disabled="isSelf">
              <el-option label="启用" value="enabled" />
              <el-option label="停用" value="disabled" />
            </el-select>
          </el-form-item>
          <el-form-item label="手机号" prop="phone">
            <el-input v-model="form.phone" />
          </el-form-item>
          <el-form-item label="邮箱" prop="email">
            <el-input v-model="form.email" />
          </el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { RefreshRight } from '@element-plus/icons-vue'
import { userApi } from '../api'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const rows = ref([])
const editVisible = ref(false)
const saving = ref(false)
const formRef = ref()
const form = reactive({ id: null, username: '', realName: '', role: 'customer_consultant', status: 'enabled', phone: '', email: '' })
const isSelf = computed(() => auth.user?.id === form.id)

const rules = {
  realName: [{ required: true, message: '请填写姓名', trigger: 'blur' }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }],
  status: [{ required: true, message: '请选择状态', trigger: 'change' }],
  phone: [{ validator: (_, value, callback) => (!value || /^[0-9+\-\s]{6,20}$/.test(value) ? callback() : callback(new Error('手机号格式不正确'))), trigger: 'blur' }],
  email: [{ validator: (_, value, callback) => (!value || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value) ? callback() : callback(new Error('邮箱格式不正确'))), trigger: 'blur' }],
}

async function loadData() {
  const data = await userApi.list({ page: 1, pageSize: 50 })
  rows.value = data.list || []
}

function openEdit(row) {
  Object.assign(form, row)
  editVisible.value = true
}

async function submit() {
  await formRef.value?.validate()
  saving.value = true
  try {
    await userApi.update(form.id, {
      realName: form.realName,
      role: form.role,
      status: form.status,
      phone: form.phone || null,
      email: form.email || null,
    })
    ElMessage.success('成员已更新')
    editVisible.value = false
    await loadData()
    if (auth.user?.id === form.id) {
      auth.setUser({ ...auth.user, realName: form.realName, phone: form.phone || null, email: form.email || null })
    }
  } finally {
    saving.value = false
  }
}

onMounted(loadData)
</script>
