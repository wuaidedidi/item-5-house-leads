<template>
  <el-dialog v-model="visible" title="沟通记录" width="760px" class="dialog-card" destroy-on-close append-to-body>
    <el-form ref="formRef" :model="form" :rules="rules" label-width="96px" status-icon>
      <div class="form-grid-2">
        <el-form-item label="联系时间" prop="contactTime" required>
          <el-date-picker v-model="form.contactTime" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" class="w-full" />
        </el-form-item>
        <el-form-item label="沟通方式" prop="channel" required>
          <el-select v-model="form.channel" class="select-tighter w-full">
            <el-option label="电话" value="电话" />
            <el-option label="微信" value="微信" />
            <el-option label="到店" value="到店" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
      </div>
      <el-form-item label="沟通内容" prop="content" required>
        <el-input v-model="form.content" maxlength="255" />
      </el-form-item>
      <el-form-item label="结果" prop="outcome">
        <el-input v-model="form.outcome" type="textarea" :rows="4" maxlength="255" show-word-limit />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" :loading="loading" @click="submit">保存</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { logApi } from '../api'

const props = defineProps({ modelValue: Boolean, leadId: Number, initialData: { type: Object, default: () => ({}) } })
const emit = defineEmits(['update:modelValue', 'saved'])
const visible = computed({ get: () => props.modelValue, set: (value) => emit('update:modelValue', value) })
const formRef = ref()
const loading = ref(false)
const form = ref({ leadId: null, userId: null, contactTime: '', channel: '电话', content: '', outcome: '' })
const rules = {
  contactTime: [{ required: true, message: '请选择联系时间', trigger: 'change' }],
  channel: [{ required: true, message: '请选择沟通方式', trigger: 'change' }],
  content: [{ required: true, message: '请填写沟通内容', trigger: 'blur' }],
}

watch(
  () => props.modelValue,
  (open) => {
    if (open) form.value = { leadId: props.leadId, userId: null, contactTime: '', channel: '电话', content: '', outcome: '', ...props.initialData, leadId: props.leadId }
  }
)

async function submit() {
  await formRef.value?.validate()
  loading.value = true
  try {
    await logApi.create({
      leadId: form.value.leadId,
      userId: form.value.userId || null,
      contactTime: form.value.contactTime,
      channel: form.value.channel,
      content: form.value.content,
      outcome: form.value.outcome || null,
    })
    ElMessage.success('沟通记录已保存')
    emit('saved')
    visible.value = false
  } finally {
    loading.value = false
  }
}
</script>
