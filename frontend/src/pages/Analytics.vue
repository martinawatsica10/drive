<template>
  <div class="flex flex-col h-full min-h-0 bg-surface-white">
    <div
      class="border-b w-full px-5 py-2.5 h-12 flex items-center justify-between shrink-0"
    >
      <h1 class="text-lg font-medium text-ink-gray-9">
        {{ __("Analytics") }}
      </h1>
      <Button
        :loading="loading"
        icon="refresh-ccw"
        @click="reloadAll"
      />
    </div>

    <div
      v-if="summary.error"
      class="p-5 text-red-600"
    >
      {{ summary.error }}
    </div>

    <div
      v-else
      class="overflow-auto flex-1 p-5 space-y-8"
    >
      <div
        v-if="!summary.data && summary.loading"
        class="flex justify-center py-16"
      >
        <LoadingIndicator class="size-6 text-ink-gray-6" />
      </div>

      <template v-else>
        <!-- KPIs -->
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div
            v-for="k in kpiItems"
            :key="k.label"
            class="rounded-lg border border-outline-gray-2 p-4 bg-surface-gray-2/50"
          >
            <div class="text-sm text-ink-gray-5">
              {{ k.label }}
            </div>
            <div class="text-2xl font-semibold text-ink-gray-9 tabular-nums">
              {{ k.value }}
            </div>
          </div>
        </div>

        <!-- Charts row -->
        <div class="grid grid-cols-1 xl:grid-cols-2 gap-6">
          <div
            class="rounded-lg border border-outline-gray-2 p-4 bg-surface-white"
          >
            <h2 class="text-sm font-medium text-ink-gray-7 mb-4">
              {{ __("Files by category") }}
            </h2>
            <div
              v-if="hasCategoryData"
              class="h-[280px]"
            >
              <Doughnut
                :data="categoryChartData"
                :options="doughnutOptions"
              />
            </div>
            <p
              v-else
              class="text-sm text-ink-gray-5 py-12 text-center"
            >
              {{ __("No category data yet. Upload and analyze files to see this chart.") }}
            </p>
          </div>

          <div
            class="rounded-lg border border-outline-gray-2 p-4 bg-surface-white"
          >
            <h2 class="text-sm font-medium text-ink-gray-7 mb-4">
              {{ __("Activity (last 30 days)") }}
            </h2>
            <div
              v-if="hasTimelineData"
              class="h-[280px]"
            >
              <Line
                :data="timelineChartData"
                :options="lineOptions"
              />
            </div>
            <p
              v-else
              class="text-sm text-ink-gray-5 py-12 text-center"
            >
              {{ __("No timeline data for this period.") }}
            </p>
          </div>
        </div>

        <!-- Languages -->
        <div
          class="rounded-lg border border-outline-gray-2 p-4 bg-surface-white"
        >
          <h2 class="text-sm font-medium text-ink-gray-7 mb-4">
            {{ __("Languages (top 20)") }}
          </h2>
          <div
            v-if="hasLanguageData"
            class="h-[min(360px,50vh)] max-h-[400px]"
          >
            <Bar
              :data="languageChartData"
              :options="barOptions"
            />
          </div>
          <p
            v-else
            class="text-sm text-ink-gray-5 py-8 text-center"
          >
            {{ __("No language data yet.") }}
          </p>
        </div>

        <!-- Duplicates -->
        <div
          v-if="duplicates.data?.length"
          class="rounded-lg border border-outline-gray-2 overflow-hidden"
        >
          <h2 class="text-sm font-medium text-ink-gray-7 px-4 pt-4">
            {{ __("Possible duplicates") }}
            <span class="text-ink-gray-5 font-normal">
              ({{ duplicates.data.length }})
            </span>
          </h2>
          <div class="overflow-x-auto mt-2">
            <table class="w-full text-sm">
              <thead class="bg-surface-gray-2 text-left text-ink-gray-6">
                <tr>
                  <th class="px-4 py-2 font-medium">
                    {{ __("File") }}
                  </th>
                  <th class="px-4 py-2 font-medium">
                    {{ __("Original") }}
                  </th>
                  <th class="px-4 py-2 font-medium">
                    {{ __("Category") }}
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="(row, i) in duplicates.data"
                  :key="i"
                  class="border-t border-outline-gray-2"
                >
                  <td class="px-4 py-2">
                    <RouterLink
                      :to="{
                        name: 'File',
                        params: { entityName: row.duplicate_entity },
                      }"
                      class="text-blue-600 hover:underline"
                    >
                      {{ row.duplicate_name }}
                    </RouterLink>
                  </td>
                  <td class="px-4 py-2">
                    <RouterLink
                      :to="{
                        name: 'File',
                        params: { entityName: row.original_entity },
                      }"
                      class="text-blue-600 hover:underline"
                    >
                      {{ row.original_name }}
                    </RouterLink>
                  </td>
                  <td class="px-4 py-2 text-ink-gray-6">
                    {{ row.file_category }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue"
import { createResource, Button, LoadingIndicator } from "frappe-ui"
import { Doughnut, Line, Bar } from "vue-chartjs"
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Filler,
} from "chart.js"

ChartJS.register(
  ArcElement,
  Tooltip,
  Legend,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Filler
)

const CHART_COLORS = [
  "#60a5fa",
  "#34d399",
  "#fbbf24",
  "#f87171",
  "#a78bfa",
  "#2dd4bf",
  "#fb923c",
  "#e879f9",
  "#94a3b8",
  "#4ade80",
]

const summary = createResource({
  url: "drive.api.analytics.get_analytics_summary",
  auto: true,
})

const timeline = createResource({
  url: "drive.api.analytics.get_timeline",
  auto: true,
  params: { days: 30 },
})

const languages = createResource({
  url: "drive.api.analytics.get_language_distribution",
  auto: true,
})

const duplicates = createResource({
  url: "drive.api.analytics.get_duplicates",
  auto: true,
})

const loading = computed(
  () =>
    summary.loading ||
    timeline.loading ||
    languages.loading ||
    duplicates.loading
)

function reloadAll() {
  summary.reload()
  timeline.reload()
  languages.reload()
  duplicates.reload()
}

const kpiItems = computed(() => {
  const s = summary.data || {}
  return [
    { label: __("Total analyzed"), value: s.total_files ?? 0 },
    { label: __("Duplicates flagged"), value: s.duplicate_count ?? 0 },
    { label: __("Failed extractions"), value: s.failed_count ?? 0 },
    { label: __("Distinct languages"), value: s.language_count ?? 0 },
  ]
})

const hasCategoryData = computed(() => {
  const bc = summary.data?.by_category
  return bc && Object.keys(bc).length > 0
})

const categoryChartData = computed(() => {
  const bc = summary.data?.by_category || {}
  const labels = Object.keys(bc)
  const data = Object.values(bc)
  return {
    labels,
    datasets: [
      {
        data,
        backgroundColor: labels.map((_, i) => CHART_COLORS[i % CHART_COLORS.length]),
        borderWidth: 0,
      },
    ],
  }
})

const doughnutOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: "right",
      labels: { boxWidth: 12 },
    },
  },
}

const hasTimelineData = computed(() => timeline.data?.length > 0)

const timelineChartData = computed(() => {
  const rows = timeline.data || []
  return {
    labels: rows.map((r) => String(r.date)),
    datasets: [
      {
        label: __("Files processed"),
        data: rows.map((r) => r.files_processed || 0),
        borderColor: "#3b82f6",
        backgroundColor: "rgba(59, 130, 246, 0.1)",
        fill: true,
        tension: 0.3,
      },
    ],
  }
})

const lineOptions = {
  responsive: true,
  maintainAspectRatio: false,
  scales: {
    y: { beginAtZero: true, ticks: { precision: 0 } },
  },
  plugins: { legend: { display: false } },
}

const hasLanguageData = computed(() => languages.data?.length > 0)

const languageChartData = computed(() => {
  const rows = languages.data || []
  return {
    labels: rows.map((r) => r.language || "?"),
    datasets: [
      {
        label: __("Files"),
        data: rows.map((r) => r.count),
        backgroundColor: rows.map(
          (_, i) => CHART_COLORS[i % CHART_COLORS.length]
        ),
      },
    ],
  }
})

const barOptions = {
  responsive: true,
  maintainAspectRatio: false,
  indexAxis: "y",
  scales: {
    x: { beginAtZero: true, ticks: { precision: 0 } },
  },
  plugins: { legend: { display: false } },
}
</script>
