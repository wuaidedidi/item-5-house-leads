<template>
  <el-drawer v-model="visible" size="960px" title="客户详情" class="detail-drawer" destroy-on-close>
    <div v-if="detail" class="detail-grid">
      <div class="page-section">
        <div class="section-head">
          <div>
            <h3 class="section-title">{{ detail.lead.customerName }}</h3>
            <p class="section-subtitle">{{ detail.lead.phone }} · {{ detail.lead.source }} · {{ detail.lead.stage }}</p>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end;">
            <el-button size="small" @click="$emit('edit', detail.lead)">编辑</el-button>
            <el-button size="small" type="primary" @click="$emit('appointment', detail.lead)">量房预约</el-button>
            <el-button size="small" type="warning" @click="$emit('quote', detail.lead)">报价方案</el-button>
            <el-button size="small" type="success" @click="$emit('contract', detail.lead)">合同跟进</el-button>
            <el-button size="small" @click="$emit('followup', detail.lead)">回访记录</el-button>
            <el-button size="small" @click="$emit('log', detail.lead)">沟通记录</el-button>
          </div>
        </div>
        <div class="section-body">
          <el-descriptions :column="2" border>
            <el-descriptions-item label="城市">{{ detail.lead.city || '-' }}</el-descriptions-item>
            <el-descriptions-item label="小区">{{ detail.lead.community || '-' }}</el-descriptions-item>
            <el-descriptions-item label="户型">{{ detail.lead.houseType || '-' }}</el-descriptions-item>
            <el-descriptions-item label="面积">{{ detail.lead.area || '-' }}㎡</el-descriptions-item>
            <el-descriptions-item label="预算">{{ detail.lead.budget ? `¥${detail.lead.budget}` : '-' }}</el-descriptions-item>
            <el-descriptions-item label="预估签约">{{ detail.lead.expectedAmount ? `¥${detail.lead.expectedAmount}` : '-' }}</el-descriptions-item>
            <el-descriptions-item label="客户分层">{{ segmentName(detail.lead.customerSegmentId) }}</el-descriptions-item>
            <el-descriptions-item label="备注">{{ detail.lead.remarks || '-' }}</el-descriptions-item>
          </el-descriptions>
        </div>
      </div>
      <div class="page-section">
        <div class="section-head">
          <div>
            <h3 class="section-title">业务轨迹</h3>
            <p class="section-subtitle">量房、报价、合同、回访和沟通记录</p>
          </div>
        </div>
        <div class="section-body">
          <el-tabs>
            <el-tab-pane label="量房">
              <div class="calendar-list">
                <div v-for="item in detail.appointments" :key="item.id" class="rank-row">
                  <div>
                    <div style="font-weight:600;">{{ item.status }}</div>
                    <div style="font-size:13px;color:var(--muted);">{{ formatDateTime(item.appointmentAt) }}</div>
                  </div>
                  <el-tag :type="item.status === 'completed' ? 'success' : 'warning'">{{ item.status }}</el-tag>
                </div>
                <div v-if="!detail.appointments.length" class="empty-state">暂无量房记录</div>
              </div>
            </el-tab-pane>
            <el-tab-pane label="报价">
              <div class="calendar-list">
                <div v-for="item in detail.quotes" :key="item.id" class="rank-row">
                  <div>
                    <div style="font-weight:600;">{{ item.version }} · ¥{{ item.amount }}</div>
                    <div style="font-size:13px;color:var(--muted);">{{ item.items?.join(' / ') || '暂无明细' }}</div>
                  </div>
                  <el-tag type="warning">{{ item.status }}</el-tag>
                </div>
                <div v-if="!detail.quotes.length" class="empty-state">暂无报价方案</div>
              </div>
            </el-tab-pane>
            <el-tab-pane label="合同">
              <div class="calendar-list">
                <div v-for="item in detail.contracts" :key="item.id" class="rank-row">
                  <div>
                    <div style="font-weight:600;">{{ item.contractNo }}</div>
                    <div style="font-size:13px;color:var(--muted);">签约金额 ¥{{ item.amount }}，定金 ¥{{ item.depositAmount }}</div>
                  </div>
                  <el-tag type="success">{{ item.status }}</el-tag>
                </div>
                <div v-if="!detail.contracts.length" class="empty-state">暂无合同记录</div>
              </div>
            </el-tab-pane>
            <el-tab-pane label="回访">
              <div class="calendar-list">
                <div v-for="item in detail.followups" :key="item.id" class="rank-row">
                  <div>
                    <div style="font-weight:600;">{{ item.content }}</div>
                    <div style="font-size:13px;color:var(--muted);">{{ item.followupDate }} · {{ item.result || '待回访' }}</div>
                  </div>
                  <el-tag :type="item.isOverdue ? 'danger' : item.status === 'done' ? 'success' : 'info'">
                    {{ item.isOverdue ? '逾期' : item.status }}
                  </el-tag>
                </div>
                <div v-if="!detail.followups.length" class="empty-state">暂无回访任务</div>
              </div>
            </el-tab-pane>
            <el-tab-pane label="沟通">
              <div class="calendar-list">
                <div v-for="item in detail.logs" :key="item.id" class="rank-row">
                  <div>
                    <div style="font-weight:600;">{{ item.channel }} · {{ item.content }}</div>
                    <div style="font-size:13px;color:var(--muted);">{{ formatDateTime(item.contactTime) }} · {{ item.outcome || '无结果' }}</div>
                  </div>
                </div>
                <div v-if="!detail.logs.length" class="empty-state">暂无沟通记录</div>
              </div>
            </el-tab-pane>
          </el-tabs>
        </div>
      </div>
    </div>
  </el-drawer>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import dayjs from 'dayjs'
import { leadApi } from '../api'

const props = defineProps({
  modelValue: Boolean,
  leadId: Number,
  segments: { type: Array, default: () => [] },
})
const emit = defineEmits(['update:modelValue', 'edit', 'appointment', 'quote', 'contract', 'followup', 'log'])

const visible = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value),
})
const detail = ref(null)

watch(
  () => [props.modelValue, props.leadId],
  async ([open, leadId]) => {
    if (open && leadId) {
      detail.value = await leadApi.detail(leadId)
    }
  },
  { immediate: true }
)

function segmentName(id) {
  return props.segments.find((item) => item.id === id)?.name || '-'
}

function formatDateTime(value) {
  return value ? dayjs(value).format('YYYY-MM-DD HH:mm') : '-'
}
</script>
