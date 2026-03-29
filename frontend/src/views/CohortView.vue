<script setup lang="ts">
import { ref, onMounted, watch, computed } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { HeatmapChart } from 'echarts/charts'
import {
  TooltipComponent,
  GridComponent,
  VisualMapComponent,
  TitleComponent,
} from 'echarts/components'
import VChart from 'vue-echarts'
import axios from 'axios'

use([CanvasRenderer, HeatmapChart, TooltipComponent, GridComponent, VisualMapComponent, TitleComponent])

interface CohortRow {
  week: string
  cohort_size: number
  retention: Record<string, number>
}

const cohorts = ref<CohortRow[]>([])
const loading = ref(true)

const sourceFilter = ref<string>('')
const vipFilter = ref<string>('')
const countryFilter = ref<string>('')

const sources = ['organic', 'paid_search', 'social_media', 'affiliate', 'referral']
const vipLevels = [0, 1, 2, 3, 4, 5]
const countries = ['CN', 'VN', 'TH', 'PH', 'ID', 'MY', 'KR', 'JP', 'IN', 'BR']

async function fetchData() {
  loading.value = true
  try {
    const params: Record<string, string | number> = {}
    if (sourceFilter.value) params.source = sourceFilter.value
    if (vipFilter.value !== '') params.vip_level = Number(vipFilter.value)
    if (countryFilter.value) params.country = countryFilter.value
    const { data } = await axios.get('/api/cohort', { params })
    cohorts.value = data.cohorts
  } catch {
    // Use fallback empty
    cohorts.value = []
  } finally {
    loading.value = false
  }
}

onMounted(fetchData)
watch([sourceFilter, vipFilter, countryFilter], fetchData)

const days = computed(() => Array.from({ length: 30 }, (_, i) => `D${i + 1}`))

const chartOption = computed(() => {
  const weeks = cohorts.value.map((c) => `${c.week} (${c.cohort_size})`)
  const dayLabels = days.value

  const heatmapData: [number, number, number][] = []
  cohorts.value.forEach((cohort, yi) => {
    for (let d = 1; d <= 30; d++) {
      const val = cohort.retention[`day_${d}`] ?? 0
      heatmapData.push([d - 1, yi, val])
    }
  })

  return {
    backgroundColor: 'transparent',
    tooltip: {
      backgroundColor: '#1f2937',
      borderColor: '#374151',
      textStyle: { color: '#f3f4f6', fontSize: 12 },
      formatter: (p: any) => {
        const [dayIdx, weekIdx, val] = p.data
        return `<b>${weeks[weekIdx]}</b><br/>Day ${dayIdx + 1}: <b>${val}%</b>`
      },
    },
    grid: {
      top: 40,
      bottom: 80,
      left: 140,
      right: 60,
    },
    xAxis: {
      type: 'category',
      data: dayLabels,
      splitArea: { show: true },
      axisLabel: { color: '#9ca3af', fontSize: 11 },
      axisLine: { lineStyle: { color: '#374151' } },
    },
    yAxis: {
      type: 'category',
      data: weeks,
      splitArea: { show: true },
      axisLabel: { color: '#9ca3af', fontSize: 11 },
      axisLine: { lineStyle: { color: '#374151' } },
    },
    visualMap: {
      min: 0,
      max: 80,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: 10,
      inRange: {
        color: ['#450a0a', '#991b1b', '#dc2626', '#f59e0b', '#eab308', '#22c55e', '#16a34a'],
      },
      textStyle: { color: '#9ca3af' },
    },
    series: [
      {
        type: 'heatmap',
        data: heatmapData,
        label: {
          show: true,
          color: '#f3f4f6',
          fontSize: 10,
          formatter: (p: any) => `${p.data[2]}`,
        },
        emphasis: {
          itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.5)' },
        },
      },
    ],
  }
})
</script>

<template>
  <div>
    <!-- Page Header -->
    <div class="mb-6">
      <h2 class="text-2xl font-bold text-white">Cohort Retention Analysis</h2>
      <p class="mt-1 text-sm text-gray-400">Weekly registration cohorts, Day 1 - Day 30 retention rates</p>
    </div>

    <!-- Filters -->
    <div class="flex flex-wrap gap-4 mb-6">
      <div class="flex flex-col gap-1">
        <label class="text-xs text-gray-500 uppercase tracking-wider">Registration Source</label>
        <select
          v-model="sourceFilter"
          class="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-sm text-gray-200 focus:outline-none focus:border-violet-500 min-w-[160px]"
        >
          <option value="">All Sources</option>
          <option v-for="s in sources" :key="s" :value="s">{{ s.replace('_', ' ') }}</option>
        </select>
      </div>

      <div class="flex flex-col gap-1">
        <label class="text-xs text-gray-500 uppercase tracking-wider">VIP Level</label>
        <select
          v-model="vipFilter"
          class="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-sm text-gray-200 focus:outline-none focus:border-violet-500 min-w-[120px]"
        >
          <option value="">All VIP</option>
          <option v-for="v in vipLevels" :key="v" :value="String(v)">VIP {{ v }}</option>
        </select>
      </div>

      <div class="flex flex-col gap-1">
        <label class="text-xs text-gray-500 uppercase tracking-wider">Country</label>
        <select
          v-model="countryFilter"
          class="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-sm text-gray-200 focus:outline-none focus:border-violet-500 min-w-[120px]"
        >
          <option value="">All Countries</option>
          <option v-for="c in countries" :key="c" :value="c">{{ c }}</option>
        </select>
      </div>
    </div>

    <!-- Chart -->
    <div class="bg-gray-900/50 border border-gray-800 rounded-xl p-4">
      <div v-if="loading" class="flex items-center justify-center h-[500px]">
        <div class="animate-spin w-8 h-8 border-2 border-violet-500 border-t-transparent rounded-full"></div>
      </div>
      <v-chart
        v-else
        :option="chartOption"
        style="height: 500px; width: 100%"
        autoresize
      />
    </div>

    <!-- Legend -->
    <div class="mt-4 flex items-center gap-6 text-xs text-gray-500">
      <div class="flex items-center gap-2">
        <span class="w-3 h-3 rounded-sm bg-green-600"></span>
        <span>&gt; 50% retention</span>
      </div>
      <div class="flex items-center gap-2">
        <span class="w-3 h-3 rounded-sm bg-yellow-500"></span>
        <span>20% - 50% retention</span>
      </div>
      <div class="flex items-center gap-2">
        <span class="w-3 h-3 rounded-sm bg-red-600"></span>
        <span>&lt; 20% retention</span>
      </div>
    </div>
  </div>
</template>
