<template>
  <div class="page-section soft-grid">
    <div class="section-head">
      <div>
        <h2 class="section-title">销售看板</h2>
        <p class="section-subtitle">关注新增线索、量房转化、签约金额、回访风险和顾问成单表现。</p>
      </div>
      <el-button :icon="RefreshRight" @click="loadData">刷新数据</el-button>
    </div>
    <div class="section-body">
      <div class="metric-grid">
        <div v-for="item in overview" :key="item.label" class="metric-card">
          <div class="metric-label">{{ item.label }}</div>
          <div class="metric-value">{{ item.value }}</div>
          <div class="metric-trend">{{ item.trend }}</div>
        </div>
      </div>
      <div class="detail-grid" style="margin-top:18px;">
        <div class="page-section">
          <div class="section-head"><div><h3 class="section-title">线索趋势</h3><p class="section-subtitle">最近 7 天新增线索</p></div></div>
          <div class="section-body">
            <div ref="trendRef" style="height:320px;"></div>
          </div>
        </div>
        <div class="page-section">
          <div class="section-head"><div><h3 class="section-title">客户分层</h3><p class="section-subtitle">当前客户池结构</p></div></div>
          <div class="section-body">
            <div ref="segmentRef" style="height:320px;"></div>
          </div>
        </div>
      </div>
      <div class="detail-grid" style="margin-top:18px;">
        <div class="page-section">
          <div class="section-head"><div><h3 class="section-title">顾问成单排行</h3><p class="section-subtitle">按本月签约金额排序</p></div></div>
          <div class="section-body">
            <div class="rank-list">
              <div v-for="row in salesRank" :key="row.userId" class="rank-row">
                <div>
                  <div style="font-weight:700;">{{ row.realName }}</div>
                  <div style="font-size:13px;color:var(--muted);">签约 {{ row.signedCount }} 单</div>
                </div>
                <div style="font-weight:700;color:var(--brand);">¥{{ Number(row.signedAmount || 0).toLocaleString() }}</div>
              </div>
            </div>
          </div>
        </div>
        <div class="page-section">
          <div class="section-head"><div><h3 class="section-title">最新线索</h3><p class="section-subtitle">最近录入的客户</p></div></div>
          <div class="section-body">
            <div class="calendar-list">
              <div v-for="item in recentLeads" :key="item.id" class="rank-row">
                <div>
                  <div style="font-weight:700;">{{ item.customerName }}</div>
                  <div style="font-size:13px;color:var(--muted);">{{ item.phone }} · {{ item.source }}</div>
                </div>
                <el-tag>{{ item.stage }}</el-tag>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { nextTick, onMounted, onUnmounted, ref } from 'vue'
import * as echarts from 'echarts'
import { RefreshRight } from '@element-plus/icons-vue'
import { dashboardApi } from '../api'

const overview = ref([])
const leadTrend = ref([])
const segmentSummary = ref([])
const salesRank = ref([])
const recentLeads = ref([])
const trendRef = ref()
const segmentRef = ref()
let trendChart
let segmentChart
let handleResize

async function loadData() {
  const data = await dashboardApi.overview()
  overview.value = data.overview || []
  leadTrend.value = data.leadTrend || []
  segmentSummary.value = data.segmentSummary || []
  salesRank.value = data.salesRank || []
  recentLeads.value = data.recentLeads || []
  await nextTick()
  renderCharts()
}

function renderCharts() {
  if (trendRef.value) {
    trendChart?.dispose()
    trendChart = echarts.init(trendRef.value)
    trendChart.setOption({
      grid: { left: 36, right: 20, top: 20, bottom: 24 },
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: leadTrend.value.map((i) => i.date), axisLabel: { color: '#64748b' } },
      yAxis: { type: 'value', axisLabel: { color: '#64748b' }, splitLine: { lineStyle: { color: 'rgba(15,23,42,0.06)' } } },
      series: [{
        type: 'line',
        data: leadTrend.value.map((i) => i.count),
        smooth: true,
        symbolSize: 8,
        itemStyle: { color: '#0f766e' },
        lineStyle: { width: 3, color: '#0f766e' },
        areaStyle: { color: 'rgba(15,118,110,0.12)' },
      }],
    })
  }
  if (segmentRef.value) {
    segmentChart?.dispose()
    segmentChart = echarts.init(segmentRef.value)
    segmentChart.setOption({
      tooltip: { trigger: 'item' },
      legend: { bottom: 0, left: 'center' },
      series: [{
        type: 'pie',
        radius: ['50%', '72%'],
        center: ['50%', '45%'],
        data: segmentSummary.value.map((item) => ({ name: item.name, value: item.value })),
        itemStyle: { borderRadius: 8, borderColor: '#fff', borderWidth: 3 },
        label: { color: '#334155' },
      }],
    })
  }
}

onMounted(async () => {
  await loadData()
  handleResize = () => {
    trendChart?.resize()
    segmentChart?.resize()
  }
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (handleResize) {
    window.removeEventListener('resize', handleResize)
  }
  trendChart?.dispose()
  segmentChart?.dispose()
})
</script>
