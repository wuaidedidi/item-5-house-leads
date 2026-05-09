<template>
  <div class="page-section">
    <div class="section-head">
      <div>
        <h2 class="section-title">客户线索池</h2>
        <p class="section-subtitle">统一管理客户录入、分配、量房预约、报价、合同和回访记录。</p>
      </div>
      <div style="display:flex;gap:10px;flex-wrap:wrap;">
        <el-button type="primary" :icon="Plus" @click="openCreate">新建线索</el-button>
        <el-button :icon="RefreshRight" @click="loadData">刷新</el-button>
      </div>
    </div>
    <div class="section-body">
      <div class="toolbar">
        <el-input v-model="query.keyword" placeholder="搜索客户姓名、手机号、小区或来源" clearable>
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="query.stage" placeholder="选择阶段" clearable class="select-tighter">
          <el-option label="新线索" value="new" />
          <el-option label="已分配" value="assigned" />
          <el-option label="已量房" value="measured" />
          <el-option label="已报价" value="quoted" />
          <el-option label="已签约" value="signed" />
          <el-option label="已成交" value="closed" />
        </el-select>
        <el-select v-model="query.segmentId" placeholder="客户分层" clearable class="select-tighter">
          <el-option v-for="seg in segments" :key="seg.id" :label="seg.name" :value="seg.id" />
        </el-select>
        <el-input-number v-model="query.assignedUserId" :min="1" placeholder="负责人ID" controls-position="right" />
        <el-button type="primary" @click="search">查询</el-button>
      </div>

      <div class="table-wrap" style="margin-top:18px;">
        <el-table
          :data="rows"
          border
          row-key="id"
          style="width:100%;"
          @row-click="openDetail"
        >
          <el-table-column prop="customerName" label="客户姓名" min-width="140" />
          <el-table-column prop="phone" label="联系电话" min-width="150" />
          <el-table-column prop="source" label="来源" min-width="120" />
          <el-table-column prop="city" label="城市" min-width="100" />
          <el-table-column prop="community" label="小区" min-width="160" show-overflow-tooltip />
          <el-table-column prop="houseType" label="户型" min-width="120" />
          <el-table-column prop="expectedAmount" label="预估签约" min-width="120">
            <template #default="{ row }">¥{{ formatMoney(row.expectedAmount) }}</template>
          </el-table-column>
          <el-table-column prop="stage" label="阶段" min-width="120">
            <template #default="{ row }">
              <el-tag>{{ stageText(row.stage) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="createdAt" label="录入时间" min-width="180">
            <template #default="{ row }">{{ formatDate(row.createdAt) }}</template>
          </el-table-column>
          <el-table-column label="操作" width="320" fixed="right">
            <template #default="{ row }">
              <el-button type="primary" link @click.stop="openDetail(row)">详情</el-button>
              <el-button type="warning" link @click.stop="editLead(row)">编辑</el-button>
              <el-button type="success" link @click.stop="openAppointment(row)">量房</el-button>
              <el-button type="warning" link @click.stop="openQuote(row)">报价</el-button>
              <el-button type="info" link @click.stop="openFollowup(row)">回访</el-button>
              <el-button type="danger" link @click.stop="removeLead(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div style="display:flex;justify-content:flex-end;margin-top:16px;">
        <el-pagination
          :total="pagination.total"
          :current-page="pagination.page"
          :page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          background
          @current-change="changePage"
          @size-change="changeSize"
        />
      </div>
    </div>

    <LeadModal v-model="leadModalVisible" :initial-data="editingLead" :segments="segments" @saved="loadData" />
    <LeadDetailDrawer
      v-model="detailVisible"
      :lead-id="activeLeadId"
      :segments="segments"
      @edit="editLead"
      @appointment="openAppointment"
      @quote="openQuote"
      @contract="openContract"
      @followup="openFollowup"
      @log="openLog"
    />
    <AppointmentModal v-model="appointmentVisible" :lead-id="activeLeadId" @saved="reloadAfterAction" />
    <QuoteModal v-model="quoteVisible" :lead-id="activeLeadId" @saved="reloadAfterAction" />
    <ContractModal v-model="contractVisible" :lead-id="activeLeadId" @saved="reloadAfterAction" />
    <FollowupModal v-model="followupVisible" :lead-id="activeLeadId" @saved="reloadAfterAction" />
    <LogModal v-model="logVisible" :lead-id="activeLeadId" @saved="reloadAfterAction" />
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, watch } from 'vue'
import dayjs from 'dayjs'
import { ElMessageBox, ElMessage } from 'element-plus'
import { Plus, RefreshRight, Search } from '@element-plus/icons-vue'
import { useRoute } from 'vue-router'
import { leadApi, segmentApi } from '../api'
import LeadModal from '../components/LeadModal.vue'
import LeadDetailDrawer from '../components/LeadDetailDrawer.vue'
import AppointmentModal from '../components/AppointmentModal.vue'
import QuoteModal from '../components/QuoteModal.vue'
import ContractModal from '../components/ContractModal.vue'
import FollowupModal from '../components/FollowupModal.vue'
import LogModal from '../components/LogModal.vue'

const route = useRoute()
const query = reactive({ keyword: '', stage: '', segmentId: null, assignedUserId: null })
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const rows = ref([])
const segments = ref([])
const leadModalVisible = ref(false)
const detailVisible = ref(false)
const appointmentVisible = ref(false)
const quoteVisible = ref(false)
const contractVisible = ref(false)
const followupVisible = ref(false)
const logVisible = ref(false)
const activeLeadId = ref(null)
const editingLead = ref({})

async function loadData() {
  const data = await leadApi.list({
    keyword: query.keyword || undefined,
    stage: query.stage || undefined,
    segmentId: query.segmentId || undefined,
    assignedUserId: query.assignedUserId || undefined,
    page: pagination.page,
    pageSize: pagination.pageSize,
  })
  rows.value = data.list || []
  pagination.total = data.total || 0
}

async function loadSegments() {
  segments.value = await segmentApi.list()
}

function search() {
  pagination.page = 1
  loadData()
}

function changePage(page) {
  pagination.page = page
  loadData()
}

function changeSize(size) {
  pagination.pageSize = size
  pagination.page = 1
  loadData()
}

function openCreate() {
  editingLead.value = {}
  leadModalVisible.value = true
}

function editLead(row) {
  editingLead.value = row
  activeLeadId.value = row.id
  leadModalVisible.value = true
  detailVisible.value = false
}

function openDetail(row) {
  activeLeadId.value = row.id
  detailVisible.value = true
}

function openAppointment(row) {
  activeLeadId.value = row.id || activeLeadId.value
  appointmentVisible.value = true
}

function openQuote(row) {
  activeLeadId.value = row.id || activeLeadId.value
  quoteVisible.value = true
}

function openContract(row) {
  activeLeadId.value = row.id || activeLeadId.value
  contractVisible.value = true
}

function openFollowup(row) {
  activeLeadId.value = row.id || activeLeadId.value
  followupVisible.value = true
}

function openLog(row) {
  activeLeadId.value = row.id || activeLeadId.value
  logVisible.value = true
}

async function removeLead(row) {
  try {
    await ElMessageBox.confirm(`确定删除客户「${row.customerName}」吗？`, '删除客户', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    })
  } catch {
    return
  }
  await leadApi.remove(row.id)
  ElMessage.success('客户已删除')
  loadData()
}

function reloadAfterAction() {
  loadData()
  if (activeLeadId.value) {
    detailVisible.value = true
  }
}

function formatDate(value) {
  return value ? dayjs(value).format('YYYY-MM-DD HH:mm') : '-'
}

function formatMoney(value) {
  return value == null ? '-' : Number(value).toLocaleString()
}

function stageText(stage) {
  const map = { new: '新线索', assigned: '已分配', measured: '已量房', quoted: '已报价', signed: '已签约', closed: '已成交' }
  return map[stage] || stage
}

onMounted(async () => {
  if (route.query.segmentId) {
    query.segmentId = Number(route.query.segmentId)
  }
  await Promise.all([loadSegments(), loadData()])
})
</script>
