<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'

interface RiskFactor {
  factor: string
  label: string
  weight: number
  detail: string
}

interface RiskUser {
  user_id: string
  risk_score: number
  risk_level: string
  risk_factors: RiskFactor[]
  total_deposits: number
  deposit_count: number
  last_deposit: string
  registration_date: string
  country: string
  vip_level: number
}

const users = ref<RiskUser[]>([])
const total = ref(0)
const loading = ref(true)
const expandedRow = ref<string | null>(null)
const minScore = ref(0)
const currentPage = ref(1)
const pageSize = 20

async function fetchData() {
  loading.value = true
  try {
    const { data } = await axios.get('/api/risk', {
      params: {
        min_score: minScore.value,
        limit: pageSize,
        offset: (currentPage.value - 1) * pageSize,
      },
    })
    users.value = data.users
    total.value = data.total
  } catch {
    users.value = []
  } finally {
    loading.value = false
  }
}

onMounted(fetchData)

function toggleExpand(uid: string) {
  expandedRow.value = expandedRow.value === uid ? null : uid
}

function riskColor(level: string) {
  switch (level) {
    case 'critical': return 'bg-red-500/10 text-red-400 border-red-500/30'
    case 'high': return 'bg-orange-500/10 text-orange-400 border-orange-500/30'
    case 'medium': return 'bg-yellow-500/10 text-yellow-400 border-yellow-500/30'
    default: return 'bg-green-500/10 text-green-400 border-green-500/30'
  }
}

function scoreBgWidth(score: number) {
  return `${Math.min(score, 100)}%`
}

function scoreBgColor(score: number) {
  if (score >= 75) return 'bg-red-500'
  if (score >= 50) return 'bg-orange-500'
  if (score >= 25) return 'bg-yellow-500'
  return 'bg-green-500'
}

function factorBadgeColor(factor: string) {
  const colors: Record<string, string> = {
    velocity_spike: 'bg-red-500/10 text-red-400',
    amount_pattern_anomaly: 'bg-orange-500/10 text-orange-400',
    device_fingerprint_mismatch: 'bg-purple-500/10 text-purple-400',
    geo_ip_conflict: 'bg-blue-500/10 text-blue-400',
    multiple_accounts_same_device: 'bg-pink-500/10 text-pink-400',
    bonus_abuse_pattern: 'bg-yellow-500/10 text-yellow-400',
    session_time_anomaly: 'bg-cyan-500/10 text-cyan-400',
  }
  return colors[factor] || 'bg-gray-500/10 text-gray-400'
}

const totalPages = computed(() => Math.ceil(total.value / pageSize))

function goPage(p: number) {
  if (p < 1 || p > totalPages.value) return
  currentPage.value = p
  fetchData()
}

function applyFilter() {
  currentPage.value = 1
  fetchData()
}

function exportCSV() {
  // Fetch all matching users for export
  axios
    .get('/api/risk', { params: { min_score: minScore.value, limit: 9999, offset: 0 } })
    .then(({ data }) => {
      const rows = data.users as RiskUser[]
      const header = 'user_id,risk_score,risk_level,risk_factors,total_deposits,deposit_count,last_deposit,registration_date,country,vip_level'
      const csvRows = rows.map((u) => {
        const factors = u.risk_factors.map((f) => f.label).join('; ')
        return `${u.user_id},${u.risk_score},${u.risk_level},"${factors}",${u.total_deposits},${u.deposit_count},${u.last_deposit},${u.registration_date},${u.country},${u.vip_level}`
      })
      const csv = [header, ...csvRows].join('\n')
      const blob = new Blob([csv], { type: 'text/csv' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `risk_users_${new Date().toISOString().slice(0, 10)}.csv`
      a.click()
      URL.revokeObjectURL(url)
    })
}
</script>

<template>
  <div>
    <!-- Page Header -->
    <div class="flex items-start justify-between mb-6">
      <div>
        <h2 class="text-2xl font-bold text-white">Risk Scoring</h2>
        <p class="mt-1 text-sm text-gray-400">Flagged users with risk factor analysis &mdash; {{ total }} users total</p>
      </div>
      <button
        @click="exportCSV"
        class="flex items-center gap-2 px-4 py-2 bg-gray-800 hover:bg-gray-700 border border-gray-700 text-sm text-gray-200 rounded-lg transition-colors"
      >
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
        </svg>
        Export CSV
      </button>
    </div>

    <!-- Filters -->
    <div class="flex items-end gap-4 mb-6">
      <div class="flex flex-col gap-1">
        <label class="text-xs text-gray-500 uppercase tracking-wider">Min Risk Score</label>
        <input
          v-model.number="minScore"
          type="number"
          min="0"
          max="100"
          class="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-sm text-gray-200 w-32 focus:outline-none focus:border-violet-500"
        />
      </div>
      <button
        @click="applyFilter"
        class="px-4 py-2 bg-violet-600 hover:bg-violet-500 text-white text-sm font-medium rounded-lg transition-colors"
      >
        Filter
      </button>
    </div>

    <!-- Table -->
    <div class="bg-gray-900/50 border border-gray-800 rounded-xl overflow-hidden">
      <div v-if="loading" class="flex items-center justify-center h-[300px]">
        <div class="animate-spin w-8 h-8 border-2 border-violet-500 border-t-transparent rounded-full"></div>
      </div>
      <table v-else class="w-full text-sm">
        <thead>
          <tr class="border-b border-gray-800">
            <th class="text-left px-4 py-3 text-gray-400 font-medium">User ID</th>
            <th class="text-left px-4 py-3 text-gray-400 font-medium">Risk Score</th>
            <th class="text-left px-4 py-3 text-gray-400 font-medium">Level</th>
            <th class="text-left px-4 py-3 text-gray-400 font-medium">Risk Factors</th>
            <th class="text-right px-4 py-3 text-gray-400 font-medium">Last Deposit</th>
            <th class="text-right px-4 py-3 text-gray-400 font-medium">Total Deposits</th>
            <th class="text-right px-4 py-3 text-gray-400 font-medium">Registered</th>
          </tr>
        </thead>
        <tbody>
          <template v-for="user in users" :key="user.user_id">
            <tr
              class="border-b border-gray-800/50 hover:bg-gray-800/30 cursor-pointer transition-colors"
              @click="toggleExpand(user.user_id)"
            >
              <td class="px-4 py-3 font-mono text-white">{{ user.user_id }}</td>
              <td class="px-4 py-3">
                <div class="flex items-center gap-3">
                  <span class="font-bold text-white w-10">{{ user.risk_score }}</span>
                  <div class="flex-1 h-2 bg-gray-800 rounded-full overflow-hidden max-w-[100px]">
                    <div
                      class="h-full rounded-full transition-all"
                      :class="scoreBgColor(user.risk_score)"
                      :style="{ width: scoreBgWidth(user.risk_score) }"
                    ></div>
                  </div>
                </div>
              </td>
              <td class="px-4 py-3">
                <span
                  class="px-2 py-0.5 rounded-full text-xs font-medium border"
                  :class="riskColor(user.risk_level)"
                >
                  {{ user.risk_level.toUpperCase() }}
                </span>
              </td>
              <td class="px-4 py-3">
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="f in user.risk_factors.slice(0, 3)"
                    :key="f.factor"
                    class="px-2 py-0.5 rounded text-xs"
                    :class="factorBadgeColor(f.factor)"
                  >
                    {{ f.label }}
                  </span>
                  <span v-if="user.risk_factors.length > 3" class="px-2 py-0.5 rounded text-xs bg-gray-700/50 text-gray-400">
                    +{{ user.risk_factors.length - 3 }}
                  </span>
                  <span v-if="user.risk_factors.length === 0" class="text-xs text-gray-600">
                    baseline noise only
                  </span>
                </div>
              </td>
              <td class="px-4 py-3 text-right text-gray-300">{{ user.last_deposit }}</td>
              <td class="px-4 py-3 text-right text-gray-300">${{ user.total_deposits.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }) }}</td>
              <td class="px-4 py-3 text-right text-gray-300">{{ user.registration_date }}</td>
            </tr>

            <!-- Expanded Row -->
            <tr v-if="expandedRow === user.user_id">
              <td colspan="7" class="bg-gray-900/80 px-6 py-4">
                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <!-- User Profile -->
                  <div>
                    <h4 class="text-sm font-medium text-gray-300 mb-3">User Profile</h4>
                    <div class="grid grid-cols-2 gap-2 text-sm">
                      <div class="text-gray-500">Country</div>
                      <div class="text-gray-200">{{ user.country }}</div>
                      <div class="text-gray-500">VIP Level</div>
                      <div class="text-gray-200">{{ user.vip_level }}</div>
                      <div class="text-gray-500">Deposit Count</div>
                      <div class="text-gray-200">{{ user.deposit_count }}</div>
                      <div class="text-gray-500">Total Deposits</div>
                      <div class="text-gray-200">${{ user.total_deposits.toLocaleString(undefined, { minimumFractionDigits: 2 }) }}</div>
                    </div>
                  </div>

                  <!-- Risk Factor Breakdown -->
                  <div>
                    <h4 class="text-sm font-medium text-gray-300 mb-3">Risk Factor Breakdown</h4>
                    <div v-if="user.risk_factors.length === 0" class="text-sm text-gray-500">No specific risk factors detected.</div>
                    <div v-else class="space-y-2">
                      <div
                        v-for="f in user.risk_factors"
                        :key="f.factor"
                        class="flex items-center gap-3 bg-gray-800/50 rounded-lg px-3 py-2"
                      >
                        <div class="flex-1">
                          <div class="text-sm font-medium text-gray-200">{{ f.label }}</div>
                          <div class="text-xs text-gray-500">{{ f.detail }}</div>
                        </div>
                        <div class="text-sm font-bold" :class="{
                          'text-red-400': f.weight >= 20,
                          'text-orange-400': f.weight >= 10 && f.weight < 20,
                          'text-yellow-400': f.weight < 10,
                        }">
                          +{{ f.weight }}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </td>
            </tr>
          </template>
        </tbody>
      </table>
    </div>

    <!-- Pagination -->
    <div class="flex items-center justify-between mt-4">
      <div class="text-sm text-gray-500">
        Showing {{ (currentPage - 1) * pageSize + 1 }}-{{ Math.min(currentPage * pageSize, total) }} of {{ total }}
      </div>
      <div class="flex items-center gap-1">
        <button
          @click="goPage(currentPage - 1)"
          :disabled="currentPage <= 1"
          class="px-3 py-1.5 rounded text-sm border border-gray-700 text-gray-300 hover:bg-gray-800 disabled:opacity-30 disabled:cursor-not-allowed"
        >
          Prev
        </button>
        <template v-for="p in Math.min(totalPages, 7)" :key="p">
          <button
            @click="goPage(p)"
            class="px-3 py-1.5 rounded text-sm border transition-colors"
            :class="p === currentPage
              ? 'bg-violet-600 border-violet-500 text-white'
              : 'border-gray-700 text-gray-300 hover:bg-gray-800'"
          >
            {{ p }}
          </button>
        </template>
        <button
          @click="goPage(currentPage + 1)"
          :disabled="currentPage >= totalPages"
          class="px-3 py-1.5 rounded text-sm border border-gray-700 text-gray-300 hover:bg-gray-800 disabled:opacity-30 disabled:cursor-not-allowed"
        >
          Next
        </button>
      </div>
    </div>
  </div>
</template>
