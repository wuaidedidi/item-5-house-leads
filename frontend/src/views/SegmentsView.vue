<template>
  <div class="page-section">
    <div class="section-head">
      <div>
        <h2 class="section-title">客户分层</h2>
        <p class="section-subtitle">基于当前客户池状态，帮助识别高意向、待激活、沉睡和转介绍客户。</p>
      </div>
    </div>
    <div class="section-body">
      <div class="form-grid-2">
        <div v-for="item in segmentList" :key="item.id" class="metric-card" style="display:grid;gap:10px;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <div>
              <div style="font-weight:700;font-size:18px;">{{ item.name }}</div>
              <div style="color:var(--muted);font-size:13px;">{{ item.description }}</div>
            </div>
            <el-tag :style="{ background: item.color, borderColor: item.color, color: '#fff' }">{{ item.code }}</el-tag>
          </div>
          <div style="display:flex;align-items:flex-end;justify-content:space-between;">
            <div>
              <div style="font-size:30px;font-weight:700;">{{ counts[item.id] || 0 }}</div>
              <div style="font-size:13px;color:var(--muted);">当前归属客户数</div>
            </div>
            <el-button text type="primary" @click="goLeadFilter(item.id)">查看客户</el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { dashboardApi, segmentApi } from '../api'

const router = useRouter()
const segmentList = ref([])
const counts = ref({})

async function loadData() {
  const [segments, overview] = await Promise.all([segmentApi.list(), dashboardApi.overview()])
  segmentList.value = segments || []
  counts.value = Object.fromEntries((overview.segmentSummary || []).map((item) => [segmentList.value.find((s) => s.name === item.name)?.id, item.value]))
}

function goLeadFilter(segmentId) {
  router.push({ path: '/leads', query: { segmentId } })
}

onMounted(loadData)
</script>
