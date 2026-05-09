<template>
  <el-dialog v-model="visible" title="合同跟进" width="820px" class="dialog-card" destroy-on-close append-to-body>
    <el-form ref="formRef" :model="form" :rules="rules" label-width="100px" status-icon>
      <div class="form-grid-2">
        <el-form-item label="合同编号" prop="contractNo" required>
          <el-input v-model="form.contractNo" maxlength="50" />
        </el-form-item>
        <el-form-item label="签约时间" prop="signedAt" required>
          <el-date-picker v-model="form.signedAt" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" class="w-full" />
        </el-form-item>
        <el-form-item label="合同金额" prop="amount" required>
          <el-input-number v-model="form.amount" :min="0" :step="1000" class="w-full" controls-position="right" />
        </el-form-item>
        <el-form-item label="定金金额" prop="depositAmount">
          <el-input-number v-model="form.depositAmount" :min="0" :step="1000" class="w-full" controls-position="right" />
        </el-form-item>
        <el-form-item label="关联报价" prop="quotePlanId">
          <el-input-number v-model="form.quotePlanId" :min="1" class="w-full" controls-position="right" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" class="select-tighter w-full">
            <el-option label="草稿" value="draft" />
            <el-option label="已签约" value="signed" />
            <el-option label="已履约" value="fulfilled" />
            <el-option label="作废" value="void" />
          </el-select>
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
import { contractApi } from '../api'

const props = defineProps({ modelValue: Boolean, leadId: Number, initialData: { type: Object, default: () => ({}) } })
const emit = defineEmits(['update:modelValue', 'saved'])
const visible = computed({ get: () => props.modelValue, set: (value) => emit('update:modelValue', value) })
const formRef = ref()
const loading = ref(false)
const form = ref({ leadId: null, quotePlanId: null, contractNo: '', signedAt: '', amount: null, depositAmount: 0, status: 'signed', notes: '' })
const rules = {
  contractNo: [{ required: true, message: '请填写合同编号', trigger: 'blur' }],
  signedAt: [{ required: true, message: '请选择签约时间', trigger: 'change' }],
  amount: [{ required: true, message: '请填写合同金额', trigger: 'change' }],
}

watch(
  () => props.modelValue,
  (open) => {
    if (open) form.value = { leadId: props.leadId, quotePlanId: null, contractNo: '', signedAt: '', amount: null, depositAmount: 0, status: 'signed', notes: '', ...props.initialData, leadId: props.leadId }
  }
)

async function submit() {
  await formRef.value?.validate()
  loading.value = true
  try {
    await contractApi.create({
      leadId: form.value.leadId,
      quotePlanId: form.value.quotePlanId || null,
      contractNo: form.value.contractNo,
      signedAt: form.value.signedAt,
      amount: form.value.amount,
      depositAmount: form.value.depositAmount || 0,
      status: form.value.status,
      notes: form.value.notes || null,
    })
    ElMessage.success('合同已保存')
    emit('saved')
    visible.value = false
  } finally {
    loading.value = false
  }
}
</script>
