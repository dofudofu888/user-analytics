<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { FunnelChart } from 'echarts/charts'
import {
  TooltipComponent,
  LegendComponent,
  TitleComponent,
} from 'echarts/components'
import VChart from 'vue-echarts'
import axios from 'axios'

use([CanvasRenderer, FunnelChart, TooltipComponent, LegendComponent, TitleComponent])

interface FunnelStep {
  step: string
  count: number
  conversion_rate: number
  dropoff_rate: number
}

interface FunnelData {
  steps: FunnelStep[]
  overall_conversion: number
  total_visits: number
}

const periodA = ref({ start: '2025-07-01', end: '2025-07-31' })
const periodB = ref({ start: '2025-08-01', end: '2025-08-31' })

const dataA = ref<FunnelData | null>(null)
const dataB = ref<FunnelData | null>(null)
const loading = ref(true)

async function fetchFunnel(start: string, end: string): Promise<FunnelData> {
  const { data } = await axios.get('/api/funnel', { params: { start_date: start, end_date: end } })
  return data
}

async function loadAll() {
  loading.value = true
  try {
    const [a, b] = await Promise.all([
      fetchFunnel(periodA.value.start, periodA.value.end),
      fetchFunnel(periodB.value.start, periodB.value.end),
    ])
    dataA.value = a
    dataB.value = b
  } catch {
    // silent
  } finally {
    loading.value = false
  }
}

onMounted(loadAll)

function funnelOption(data: FunnelData | null, title: string) {
  if (!data) return {}
  const maxCount = data.steps[0]?.count || 1
  return {
    backgroundColor: 'transparent',
    title: {
      text: title,
      left: 'center',
      top: 10,
      textStyle: { color: '#e5e7eb', fontSize: 14 },
    },
    tooltip: {
      trigger: 'item',
      backgroundColor: '#1f2937',
      borderColor: '#374151',
      textStyle: { color: '#f3f4f6', fontSize: 12 },
      formatter: (p: any) => {
        const step = data.steps[p.dataIndex]
        return `<b>${step.step}</b><br/>
          Count: ${step.count.toLocaleString()}<br/>
          Conversion: ${step.conversion_rate}%<br/>
          Drop-off: ${step.dropoff_rate}%`
      },
    },
    series: [
      {
        type: 'funnel',
        left: '10%',
        top: 60,
        bottom: 20,
        width: '80%',
        min: 0,
        max: maxCount,
        minSize: '10%',
        maxSize: '100%',
        sort: 'descending',
        gap: 4,
        label: {
          show: true,
          position: 'inside',
          color: '#fff',
          fontSize: 13,
          fontWeight: 'bold',
          formatter: (p: any) => {
            const step = data.steps[p.dataIndex]
            return `${step.step}\n${step.count.toLocaleString()} (${step.conversion_rate}%)`
          },
        },
        emphasis: {
          label: { fontSize: 15 },
        },
        itemStyle: {
          borderColor: '#111827',
          borderWidth: 2,
        },
        data: data.steps.map((s, i) => ({
          value: s.count,
          name: s.step,
          itemStyle: {
            color: ['#7c3aed', '#6366f1', '#3b82f6', '#06b6d4', '#10b981'][i],
          },
        })),
      },
    ],
  }
}

const optionA = computed(() => funnelOption(dataA.value, `Period A: ${periodA.value.start} ~ ${periodA.value.end}`))
const optionB = computed(() => funnelOption(dataB.value, `Period B: ${periodB.value.start} ~ ${periodB.value.end}`))

function formatNum(n: number) {
  return n.toLocaleString()
}
</script>

<template>
  <div>
    <!-- Page Header -->
    <div class="mb-6">
      <h2 class="text-2xl font-bold text-white">Funnel Analysis</h2>
      <p class="mt-1 text-sm text-gray-400">User conversion funnel: Visit &rarr; Register &rarr; First Deposit &rarr; Second Deposit &rarr; VIP</p>
    </div>

    <!-- Period Selectors -->
    <div class="flex flex-wrap gap-6 mb-6">
      <div class="flex items-center gap-3 bg-gray-900/50 border border-gray-800 rounded-lg px-4 py-3">
        <span class="text-sm font-medium text-violet-400">Period A</span>
        <input v-model="periodA.start" type="date"
          class="bg-gray-800 border border-gray-700 rounded px-2 py-1 text-sm text-gray-200" />
        <span class="text-gray-600">~</span>
        <input v-model="periodA.end" type="date"
          class="bg-gray-800 border border-gray-700 rounded px-2 py-1 text-sm text-gray-200" />
      </div>
      <div class="flex items-center gap-3 bg-gray-900/50 border border-gray-800 rounded-lg px-4 py-3">
        <span class="text-sm font-medium text-cyan-400">Period B</span>
        <input v-model="periodB.start" type="date"
          class="bg-gray-800 border border-gray-700 rounded px-2 py-1 text-sm text-gray-200" />
        <span class="text-gray-600">~</span>
        <input v-model="periodB.end" type="date"
          class="bg-gray-800 border border-gray-700 rounded px-2 py-1 text-sm text-gray-200" />
      </div>
      <button
        @click="loadAll"
        class="px-4 py-2 bg-violet-600 hover:bg-violet-500 text-white text-sm font-medium rounded-lg transition-colors self-center"
      >
        Compare
      </button>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="flex items-center justify-center h-[400px]">
      <div class="animate-spin w-8 h-8 border-2 border-violet-500 border-t-transparent rounded-full"></div>
    </div>

    <template v-else>
      <!-- Side-by-side Funnels -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div class="bg-gray-900/50 border border-gray-800 rounded-xl p-4">
          <v-chart :option="optionA" style="height: 420px; width: 100%" autoresize />
        </div>
        <div class="bg-gray-900/50 border border-gray-800 rounded-xl p-4">
          <v-chart :option="optionB" style="height: 420px; width: 100%" autoresize />
        </div>
      </div>

      <!-- Comparison Table -->
      <div class="bg-gray-900/50 border border-gray-800 rounded-xl overflow-hidden">
        <table class="w-full text-sm">
          <thead>
            <tr class="border-b border-gray-800">
              <th class="text-left px-4 py-3 text-gray-400 font-medium">Step</th>
              <th class="text-right px-4 py-3 text-violet-400 font-medium">Period A Count</th>
              <th class="text-right px-4 py-3 text-violet-400 font-medium">Period A Conv.</th>
              <th class="text-right px-4 py-3 text-cyan-400 font-medium">Period B Count</th>
              <th class="text-right px-4 py-3 text-cyan-400 font-medium">Period B Conv.</th>
              <th class="text-right px-4 py-3 text-gray-400 font-medium">Delta</th>
            </tr>
          </thead>
          <tbody v-if="dataA && dataB">
            <tr
              v-for="(step, i) in dataA.steps"
              :key="step.step"
              class="border-b border-gray-800/50 hover:bg-gray-800/30"
            >
              <td class="px-4 py-3 font-medium text-white">{{ step.step }}</td>
              <td class="px-4 py-3 text-right text-gray-300">{{ formatNum(step.count) }}</td>
              <td class="px-4 py-3 text-right text-gray-300">{{ step.conversion_rate }}%</td>
              <td class="px-4 py-3 text-right text-gray-300">{{ formatNum(dataB.steps[i].count) }}</td>
              <td class="px-4 py-3 text-right text-gray-300">{{ dataB.steps[i].conversion_rate }}%</td>
              <td class="px-4 py-3 text-right font-medium"
                :class="dataB.steps[i].conversion_rate - step.conversion_rate >= 0 ? 'text-emerald-400' : 'text-red-400'"
              >
                {{ (dataB.steps[i].conversion_rate - step.conversion_rate) >= 0 ? '+' : '' }}{{ (dataB.steps[i].conversion_rate - step.conversion_rate).toFixed(2) }}%
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Summary Cards -->
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-6" v-if="dataA && dataB">
        <div class="bg-gray-900/50 border border-gray-800 rounded-xl p-4">
          <div class="text-xs text-gray-500 uppercase tracking-wider">Period A Overall</div>
          <div class="text-2xl font-bold text-violet-400 mt-1">{{ dataA.overall_conversion }}%</div>
          <div class="text-xs text-gray-500 mt-1">Visit to VIP</div>
        </div>
        <div class="bg-gray-900/50 border border-gray-800 rounded-xl p-4">
          <div class="text-xs text-gray-500 uppercase tracking-wider">Period B Overall</div>
          <div class="text-2xl font-bold text-cyan-400 mt-1">{{ dataB.overall_conversion }}%</div>
          <div class="text-xs text-gray-500 mt-1">Visit to VIP</div>
        </div>
        <div class="bg-gray-900/50 border border-gray-800 rounded-xl p-4">
          <div class="text-xs text-gray-500 uppercase tracking-wider">Period A Visits</div>
          <div class="text-2xl font-bold text-white mt-1">{{ formatNum(dataA.total_visits) }}</div>
        </div>
        <div class="bg-gray-900/50 border border-gray-800 rounded-xl p-4">
          <div class="text-xs text-gray-500 uppercase tracking-wider">Period B Visits</div>
          <div class="text-2xl font-bold text-white mt-1">{{ formatNum(dataB.total_visits) }}</div>
        </div>
      </div>
    </template>
  </div>
</template>
