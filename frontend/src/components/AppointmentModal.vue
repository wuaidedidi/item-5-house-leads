<template>
  <el-dialog v-model="visible" title="量房预约" width="760px" class="dialog-card" destroy-on-close append-to-body>
    <el-form ref="formRef" :model="form" :rules="rules" label-width="96px" status-icon>
      <div class="form-grid-2">
        <el-form-item label="预约时间" prop="appointmentAt" required>
          <el-date-picker v-model="form.appointmentAt" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" placeholder="请选择预约时间" class="w-full" />
        </el-form-item>
        <el-form-item label="设计师ID" prop="designerId">
          <el-input-number v-model="form.designerId" :min="1" class="w-full" controls-position="right" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" class="select-tighter w-full">
            <el-option label="已预约" value="scheduled" />
            <el-option label="已完成" value="completed" />
            <el-option label="已取消" value="canceled" />
          </el-select>
        </el-form-item>
        <el-form-item label="地址" prop="address">
          <el-input v-model="form.address" maxlength="255" />
        </el-form-item>
      </div>
      <el-form-item label="备注" prop="notes">
        <el-input v-model="form.notes" type="textarea" :rows="4" maxlength="500" show-word-limit />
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
import { appointmentApi } from '../api'

const props = defineProps({ modelValue: Boolean, leadId: Number, initialData: { type: Object, default: () => ({}) } })
const emit = defineEmits(['update:modelValue', 'saved'])
const visible = computed({ get: () => props.modelValue, set: (value) => emit('update:modelValue', value) })
const formRef = ref()
const loading = ref(false)
const form = ref({ leadId: null, appointmentAt: '', designerId: null, status: 'scheduled', address: '', notes: '' })
const rules = { appointmentAt: [{ required: true, message: '请选择预约时间', trigger: 'change' }] }

watch(
  () => props.modelValue,
  (open) => {
    if (open) form.value = { leadId: props.leadId, appointmentAt: '', designerId: null, status: 'scheduled', address: '', notes: '', ...props.initialData, leadId: props.leadId }
  }
)

async function submit() {
  await formRef.value?.validate()
  loading.value = true
  try {
    await appointmentApi.create({
      leadId: form.value.leadId,
      designerId: form.value.designerId || null,
      appointmentAt: form.value.appointmentAt,
      status: form.value.status,
      address: form.value.address || null,
      notes: form.value.notes || null,
    })
    ElMessage.success('量房预约已保存')
    emit('saved')
    visible.value = false
  } finally {
    loading.value = false
  }
}
</script>
