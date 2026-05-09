<template>
  <el-dialog
    v-model="visible"
    :title="form.id ? '编辑线索' : '新建线索'"
    width="920px"
    class="dialog-card"
    destroy-on-close
    append-to-body
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="96px" status-icon>
      <div class="form-grid-2">
        <el-form-item label="客户姓名" prop="customerName" required>
          <el-input v-model="form.customerName" maxlength="50" placeholder="请输入客户姓名" />
        </el-form-item>
        <el-form-item label="联系电话" prop="phone" required>
          <el-input v-model="form.phone" maxlength="20" placeholder="请输入联系电话" />
        </el-form-item>
        <el-form-item label="线索来源" prop="source" required>
          <el-input v-model="form.source" maxlength="50" placeholder="请输入来源" />
        </el-form-item>
        <el-form-item label="城市" prop="city">
          <el-input v-model="form.city" maxlength="50" placeholder="请输入城市，可选填" />
        </el-form-item>
        <el-form-item label="小区" prop="community">
          <el-input v-model="form.community" maxlength="100" placeholder="请输入小区，可选填" />
        </el-form-item>
        <el-form-item label="户型" prop="houseType">
          <el-input v-model="form.houseType" maxlength="50" placeholder="请输入户型，可选填" />
        </el-form-item>
        <el-form-item label="面积" prop="area">
          <el-input-number v-model="form.area" :min="0" :max="9999" class="w-full" controls-position="right" />
        </el-form-item>
        <el-form-item label="预算" prop="budget">
          <el-input-number v-model="form.budget" :min="0" :step="1000" class="w-full" controls-position="right" />
        </el-form-item>
        <el-form-item label="预估签约" prop="expectedAmount">
          <el-input-number v-model="form.expectedAmount" :min="0" :step="1000" class="w-full" controls-position="right" />
        </el-form-item>
        <el-form-item label="负责人" prop="assignedUserId">
          <el-input-number v-model="form.assignedUserId" :min="1" class="w-full" controls-position="right" placeholder="可先录入后分配" />
        </el-form-item>
        <el-form-item label="客户分层" prop="customerSegmentId">
          <el-select v-model="form.customerSegmentId" placeholder="请选择分层" class="select-tighter w-full">
            <el-option v-for="seg in segments" :key="seg.id" :label="seg.name" :value="seg.id" />
          </el-select>
        </el-form-item>
      </div>
      <el-form-item label="详细备注" prop="remarks">
        <el-input v-model="form.remarks" type="textarea" :rows="4" maxlength="2000" show-word-limit placeholder="请输入跟进备注、需求重点、注意事项等" />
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
import { leadApi } from '../api'

const props = defineProps({
  modelValue: Boolean,
  segments: { type: Array, default: () => [] },
  initialData: { type: Object, default: () => ({}) },
})
const emit = defineEmits(['update:modelValue', 'saved'])

const visible = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value),
})

const formRef = ref()
const loading = ref(false)
const emptyForm = () => ({
  id: null,
  customerName: '',
  phone: '',
  source: '',
  city: '',
  community: '',
  address: '',
  houseType: '',
  area: null,
  budget: null,
  expectedAmount: null,
  remarks: '',
  assignedUserId: null,
  customerSegmentId: null,
})
const form = ref(emptyForm())

const rules = {
  customerName: [{ required: true, message: '请填写客户姓名', trigger: 'blur' }],
  phone: [
    { required: true, message: '请填写联系电话', trigger: 'blur' },
    {
      validator: (_, value, callback) => {
        if (!/^[0-9+\-\s]{6,20}$/.test(value || '')) return callback(new Error('联系电话格式不正确'))
        callback()
      },
      trigger: 'blur',
    },
  ],
  source: [{ required: true, message: '请填写线索来源', trigger: 'blur' }],
}

watch(
  () => props.modelValue,
  (open) => {
    if (open) {
      form.value = {
        ...emptyForm(),
        ...props.initialData,
      }
    }
  }
)

async function submit() {
  await formRef.value?.validate()
  loading.value = true
  try {
    const payload = {
      customerName: form.value.customerName,
      phone: form.value.phone,
      source: form.value.source,
      city: form.value.city || null,
      community: form.value.community || null,
      address: form.value.address || null,
      houseType: form.value.houseType || null,
      area: form.value.area ?? null,
      budget: form.value.budget ?? null,
      expectedAmount: form.value.expectedAmount ?? null,
      remarks: form.value.remarks || null,
      assignedUserId: form.value.assignedUserId || null,
      customerSegmentId: form.value.customerSegmentId || null,
      stage: form.value.stage || 'new',
    }
    if (form.value.id) {
      await leadApi.update(form.value.id, payload)
    } else {
      await leadApi.create(payload)
    }
    ElMessage.success(form.value.id ? '线索已更新' : '线索已创建')
    emit('saved')
    visible.value = false
  } finally {
    loading.value = false
  }
}
</script>
