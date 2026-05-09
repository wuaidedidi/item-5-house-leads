<template>
  <el-dialog v-model="visible" title="报价方案" width="860px" class="dialog-card" destroy-on-close append-to-body>
    <el-form ref="formRef" :model="form" :rules="rules" label-width="100px" status-icon>
      <div class="form-grid-2">
        <el-form-item label="版本" prop="version" required>
          <el-input v-model="form.version" placeholder="例如 V1 / V2" maxlength="20" />
        </el-form-item>
        <el-form-item label="金额" prop="amount" required>
          <el-input-number v-model="form.amount" :min="0" :step="1000" class="w-full" controls-position="right" />
        </el-form-item>
        <el-form-item label="优惠金额" prop="discountAmount">
          <el-input-number v-model="form.discountAmount" :min="0" :step="500" class="w-full" controls-position="right" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" class="select-tighter w-full">
            <el-option label="草稿" value="draft" />
            <el-option label="已发送" value="sent" />
            <el-option label="已通过" value="approved" />
            <el-option label="已驳回" value="rejected" />
          </el-select>
        </el-form-item>
      </div>
      <el-form-item label="报价条目" prop="items" required>
        <div style="display:grid;gap:10px;width:100%;">
          <el-input
            v-for="(item, index) in form.items"
            :key="index"
            v-model="form.items[index]"
            placeholder="请输入报价条目"
            maxlength="80"
          >
            <template #append>
              <el-button v-if="form.items.length > 1" text @click="removeItem(index)">删除</el-button>
            </template>
          </el-input>
          <el-button text type="primary" @click="addItem">+ 添加条目</el-button>
        </div>
      </el-form-item>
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
import { quoteApi } from '../api'

const props = defineProps({ modelValue: Boolean, leadId: Number, initialData: { type: Object, default: () => ({}) } })
const emit = defineEmits(['update:modelValue', 'saved'])
const visible = computed({ get: () => props.modelValue, set: (value) => emit('update:modelValue', value) })
const formRef = ref()
const loading = ref(false)
const form = ref({ leadId: null, version: 'V1', amount: null, discountAmount: 0, status: 'draft', items: ['全屋硬装'], notes: '' })
const rules = {
  version: [{ required: true, message: '请填写版本号', trigger: 'blur' }],
  amount: [{ required: true, message: '请填写报价金额', trigger: 'change' }],
  items: [{
    validator: (_, value, callback) => {
      if (!value?.filter((item) => item && item.trim()).length) return callback(new Error('请至少填写一项报价条目'))
      callback()
    },
    trigger: 'change',
  }],
}

watch(
  () => props.modelValue,
  (open) => {
    if (open) {
      form.value = { leadId: props.leadId, version: 'V1', amount: null, discountAmount: 0, status: 'draft', items: ['全屋硬装'], notes: '', ...props.initialData, leadId: props.leadId }
      if (!Array.isArray(form.value.items) || !form.value.items.length) form.value.items = ['全屋硬装']
    }
  }
)

function addItem() {
  form.value.items.push('')
}

function removeItem(index) {
  form.value.items.splice(index, 1)
}

async function submit() {
  await formRef.value?.validate()
  loading.value = true
  try {
    await quoteApi.create({
      leadId: form.value.leadId,
      designerId: form.value.designerId || null,
      version: form.value.version,
      amount: form.value.amount,
      discountAmount: form.value.discountAmount || 0,
      status: form.value.status,
      items: form.value.items.map((item) => item.trim()).filter(Boolean),
      notes: form.value.notes || null,
    })
    ElMessage.success('报价方案已保存')
    emit('saved')
    visible.value = false
  } finally {
    loading.value = false
  }
}
</script>
