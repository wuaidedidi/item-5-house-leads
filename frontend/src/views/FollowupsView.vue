<template>
  <div class="page-section">
    <div class="section-head">
      <div>
        <h2 class="section-title">回访任务</h2>
        <p class="section-subtitle">通过日历查看待回访安排，及时识别复购与转介绍机会。</p>
      </div>
      <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
        <el-date-picker v-model="month" type="month" value-format="YYYY-MM" placeholder="选择月份" style="width:180px;" />
        <el-button type="primary" @click="openCreate">新建回访</el-button>
      </div>
    </div>
    <div class="section-body">
      <div class="calendar-shell">
        <div class="page-section">
          <div class="section-body">
            <el-calendar v-model="calendarDate">
              <template #date-cell="{ data }">
                <div class="calendar-cell">
                  <div style="font-weight:600;">{{ data.day.split('-').pop() }}</div>
                  <div v-if="dayTasks(data.day).length" style="display:flex;gap:4px;flex-wrap:wrap;margin-top:4px;">
                    <span v-for="item in dayTasks(data.day).slice(0, 3)" :key="item.id" :title="item.content" style="width:8px;height:8px;border-radius:999px;background:#0f766e;"></span>
                  </div>
                </div>
              </template>
            </el-calendar>
          </div>
        </div>
        <div class="page-section">
          <div class="section-head">
            <div>
              <h3 class="section-title">当月任务</h3>
              <p class="section-subtitle">{{ month || '本月' }} 的待办与完成项</p>
            </div>
          </div>
          <div class="section-body">
            <div class="calendar-list">
              <div v-for="item in filteredTasks" :key="item.id" class="rank-row">
                <div>
                  <div style="font-weight:700;">{{ item.content }}</div>
                  <div style="font-size:13px;color:var(--muted);">{{ item.date }} · {{ item.result || '待回访' }}</div>
                </div>
                <div style="display:flex;gap:8px;align-items:center;">
                  <el-tag :type="item.isOverdue ? 'danger' : item.status === 'done' ? 'success' : 'info'">
                    {{ item.isOverdue ? '逾期' : item.status }}
                  </el-tag>
                </div>
              </div>
              <div v-if="!filteredTasks.length" class="empty-state">当前月份暂无回访任务</div>
            </div>
          </div>
        </div>
      </div>
    </div>
    <FollowupModal v-model="modalVisible" :lead-id="activeLeadId" :initial-data="modalData" @saved="loadData" />
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import dayjs from 'dayjs'
import { followupApi } from '../api'
import FollowupModal from '../components/FollowupModal.vue'

const month = ref(dayjs().format('YYYY-MM'))
const calendarDate = ref(new Date())
const tasks = ref([])
const modalVisible = ref(false)
const activeLeadId = ref(null)
const modalData = ref({})

const filteredTasks = computed(() => tasks.value.filter((item) => item.date?.startsWith(month.value)))

async function loadData() {
  const data = await followupApi.calendar({ month: month.value })
  tasks.value = data || []
}

function dayTasks(day) {
  return tasks.value.filter((item) => item.date === day)
}

function openCreate() {
  activeLeadId.value = null
  modalData.value = {}
  modalVisible.value = true
}

watch(month, loadData)
onMounted(loadData)
</script>
