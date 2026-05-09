<template>
  <el-dialog v-model="visible" title="回访任务" width="800px" class="dialog-card" destroy-on-close append-to-body>
    <el-form ref="formRef" :model="form" :rules="rules" label-width="96px" status-icon>
      <div class="form-grid-2">
        <el-form-item label="客户ID" prop="leadId" required>
          <el-input-number v-model="form.leadId" :min="1" class="w-full" controls-position="right" :disabled="Boolean(leadId)" />
        </el-form-item>
        <el-form-item label="回访日期" prop="followupDate" required>
          <el-date-picker v-model="form.followupDate" type="date" value-format="YYYY-MM-DD" class="w-full" />
        </el-form-item>
        <el-form-item label="负责人ID" prop="ownerUserId">
          <el-input-number v-model="form.ownerUserId" :min="1" class="w-full" controls-position="right" />
        </el-form-item>
        <el-form-item label="任务状态" prop="status">
          <el-select v-model="form.status" class="select-tighter w-full">
            <el-option label="待办" value="pending" />
            <el-option label="已完成" value="done" />
          </el-select>
        </el-form-item>
        <el-form-item label="关联合同" prop="contractId">
          <el-input-number v-model="form.contractId" :min="1" class="w-full" controls-position="right" />
        </el-form-item>
      </div>
      <el-form-item label="回访内容" prop="content" required>
        <el-input v-model="form.content" maxlength="255" />
      </el-form-item>
      <el-form-item label="回访结果" prop="result">
        <el-input v-model="form.result" type="textarea" :rows="4" maxlength="255" show-word-limit />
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
import { followupApi } from '../api'

const props = defineProps({ modelValue: Boolean, leadId: Number, initialData: { type: Object, default: () => ({}) } })
const emit = defineEmits(['update:modelValue', 'saved'])
const visible = computed({ get: () => props.modelValue, set: (value) => emit('update:modelValue', value) })
const formRef = ref()
const loading = ref(false)
const form = ref({ leadId: null, contractId: null, ownerUserId: null, followupDate: '', content: '', result: '', status: 'pending' })
const rules = {
  leadId: [{ required: true, message: '请填写客户ID', trigger: 'change' }],
  followupDate: [{ required: true, message: '请选择回访日期', trigger: 'change' }],
  content: [{ required: true, message: '请填写回访内容', trigger: 'blur' }],
}

watch(
  () => props.modelValue,
  (open) => {
    if (open) form.value = { leadId: props.leadId, contractId: null, ownerUserId: null, followupDate: '', content: '', result: '', status: 'pending', ...props.initialData, leadId: props.leadId }
  }
)

async function submit() {
  await formRef.value?.validate()
  loading.value = true
  try {
    await followupApi.create({
      leadId: form.value.leadId,
      contractId: form.value.contractId || null,
      ownerUserId: form.value.ownerUserId || null,
      followupDate: form.value.followupDate,
      content: form.value.content,
      result: form.value.result || null,
      status: form.value.status,
    })
    ElMessage.success('回访任务已保存')
    emit('saved')
    visible.value = false
  } finally {
    loading.value = false
  }
}
</script>
