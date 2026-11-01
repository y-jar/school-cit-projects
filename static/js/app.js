/* app.js - ASDSS dashboard behavior
   Jar, CIT 244: Python II, week 9

   Fetches the /api endpoints and draws the four dashboard charts with
   locally vendored Chart.js. All data stays server-side JSON: this file
   renders, it does not aggregate.

   version: 1.2 */

const chartInstances = {};
const ENDPOINTS = {
  summary: "/api/summary",
  trends: "/api/trends",
  topModels: "/api/top-models",
  topLocations: "/api/top-locations",
  forecast: "/api/forecast",
};

async function fetchJson(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`${url} failed with HTTP ${response.status}`);
  }
  return response.json();
}

function showError(message) {
  // view boundary: surface problems as text, never a blank page crash
  const banner = document.getElementById("error-banner");
  banner.textContent = message;
  banner.style.display = "block";
}

function clearError() {
  const banner = document.getElementById("error-banner");
  banner.textContent = "";
  banner.style.display = "none";
}

/* Chart must be destroyed before redraw or filters silently do nothing */
function resetChart(canvasId) {
  const previous = chartInstances[canvasId];
  if (previous) {
    previous.destroy();
  }
  return document.getElementById(canvasId).getContext("2d");
}

function currentFiltersQuery() {
  const parts = [];
  const location = document.getElementById("filter-location").value;
  const model = document.getElementById("filter-model").value;
  const fromYear = document.getElementById("filter-from").value;
  const toYear = document.getElementById("filter-to").value;
  if (location) parts.push(`location=${encodeURIComponent(location)}`);
  if (model) parts.push(`model=${encodeURIComponent(model)}`);
  if (fromYear) parts.push(`from=${fromYear}`);
  if (toYear) parts.push(`to=${toYear}`);
  return parts.length ? "?" + parts.join("&") : "";
}

function refreshSummary() {
  return fetchJson(ENDPOINTS.summary + currentFiltersQuery())
    .then((summary) => {
      document.getElementById("stat-count").textContent = summary.record_count.toLocaleString();
      document.getElementById("stat-units").textContent = summary.total_units.toLocaleString();
      document.getElementById("stat-first").textContent = summary.first_month;
      document.getElementById("stat-last").textContent = summary.last_month;
    })
    .catch(showError);
}

function drawTrends() {
  return fetchJson(ENDPOINTS.trends + currentFiltersQuery())
    .then((trends) => {
      const context = resetChart("chart-trends");
      chartInstances["chart-trends"] = new Chart(context, {
        type: "line",
        data: {
          labels: trends.map((entry) => `${entry.year}-${String(entry.month).padStart(2, "0")}`),
          datasets: [{
            label: "Units sold per month",
            data: trends.map((entry) => entry.units),
            borderColor: "#38bdf8",
            pointRadius: 2,
            tension: 0.1,
          }],
        },
        options: {
          responsive: true,
          scales: {
            y: { beginAtZero: true },
            x: {
              ticks: { maxTicksLimit: 12, maxRotation: 0 },
            },
          },
        },
      });
    })
    .catch(showError);
}

function drawTopModels() {
  return fetchJson(ENDPOINTS.topModels + currentFiltersQuery())
    .then((models) => {
      const context = resetChart("chart-models");
      chartInstances["chart-models"] = new Chart(context, {
        type: "bar",
        data: {
          labels: models.map((entry) => entry.model),
          datasets: [{
            label: "Total units",
            data: models.map((entry) => entry.units),
            backgroundColor: "#38bdf8",
          }],
        },
        options: { responsive: true, scales: { y: { beginAtZero: true } } },
      });
    })
    .catch(showError);
}

function drawTopLocations() {
  return fetchJson(ENDPOINTS.topLocations + currentFiltersQuery())
    .then((locations) => {
      const context = resetChart("chart-locations");
      chartInstances["chart-locations"] = new Chart(context, {
        type: "bar",
        data: {
          labels: locations.map((entry) => entry.location),
          datasets: [{
            label: "Total units",
            data: locations.map((entry) => entry.units),
            backgroundColor: "#34d399",
          }],
        },
        options: { responsive: true, scales: { y: { beginAtZero: true } } },
      });
    })
    .catch(showError);
}

/* history solid, sma overlays thin, projection dashed from the last
   observed point so the two datasets connect visually */
function drawForecast() {
  return fetchJson(ENDPOINTS.forecast + currentFiltersQuery())
    .then((forecast) => {
      if (forecast.error) {
        // server guarantees this shape on an empty filtered view
        resetChart("chart-forecast");
        document.getElementById("forecast-caption").textContent = "";
        showError(forecast.error);
        return;
      }
      const context = resetChart("chart-forecast");
      const lastUnits = forecast.units[forecast.units.length - 1];
      // datasets shorter than the label list would start at index 0, so the
      // projection is null-padded to begin at the last observed month
      const projectionPadding = new Array(forecast.months.length - 1).fill(null);
      document.getElementById("forecast-caption").textContent =
        `Forecast (${forecast.window_label}, slope ${forecast.slope_per_month}/mo)`;
      chartInstances["chart-forecast"] = new Chart(context, {
        type: "line",
        data: {
          labels: [...forecast.months, ...forecast.forecast_months],
          datasets: [
            {
              label: "Observed",
              data: forecast.units,
              borderColor: "#38bdf8",
              pointRadius: 2,
              tension: 0.1,
            },
            {
              label: "SMA (3 mo)",
              data: forecast.sma3,
              borderColor: "#fbbf24",
              borderWidth: 1,
              pointRadius: 0,
              tension: 0.1,
            },
            {
              label: "SMA (12 mo)",
              data: forecast.sma12,
              borderColor: "#f87171",
              borderWidth: 1,
              pointRadius: 0,
              tension: 0.1,
            },
            {
              label: "Projected",
              data: [...projectionPadding, lastUnits, ...forecast.forecast_units],
              borderColor: "#a78bfa",
              borderDash: [6, 4],
              pointRadius: 0,
              tension: 0.1,
            },
          ],
        },
        options: {
          responsive: true,
          scales: {
            y: { beginAtZero: true },
            x: { ticks: { maxTicksLimit: 14, maxRotation: 0 } },
          },
        },
      });
    })
    .catch(showError);
}

/* chart image download: Canvas API toBase64Image produces a data url */
function exportChartPng() {
  const chart = chartInstances["chart-trends"];
  if (!chart) {
    showError("No trend chart drawn yet, cannot export.");
    return;
  }
  const link = document.createElement("a");
  link.download = "asdss_trends.png";
  link.href = chart.toBase64Image("image/png", 1);
  link.click();
}

function exportCsvLink() {
  // link carries the exact same filter query the charts use
  document.getElementById("export-csv").setAttribute(
    "href", "/export/csv" + currentFiltersQuery()
  );
}

function refreshAll() {
  exportCsvLink();
  return Promise.all([
    refreshSummary(),
    drawTrends(),
    drawTopModels(),
    drawTopLocations(),
    drawForecast(),
  ]);
}

/* dropdown options come from the rankings so they can never drift from data */
function populateFilters() {
  return Promise.all([
    fetchJson(ENDPOINTS.topLocations),
    fetchJson(ENDPOINTS.topModels),
  ]).then(([locations, models]) => {
    const locationSelect = document.getElementById("filter-location");
    for (const entry of locations) {
      locationSelect.appendChild(new Option(entry.location, entry.location));
    }
    const modelSelect = document.getElementById("filter-model");
    for (const entry of models) {
      modelSelect.appendChild(new Option(entry.model, entry.model));
    }
    // year bounds come from the summary range
    return fetchJson(ENDPOINTS.summary).then((summary) => {
      const firstYear = Number(summary.first_month.slice(0, 4));
      const lastYear = Number(summary.last_month.slice(0, 4));
      const fromSelect = document.getElementById("filter-from");
      const toSelect = document.getElementById("filter-to");
      for (let year = firstYear; year <= lastYear; year += 1) {
        fromSelect.appendChild(new Option(year, year));
        toSelect.appendChild(new Option(year, year));
      }
      // default range: everything from the start through the last full year
      toSelect.value = String(lastYear);
    });
  }).catch(showError);
}

document.addEventListener("DOMContentLoaded", () => {
  for (const selectId of ["filter-location", "filter-model", "filter-from", "filter-to"]) {
    document.getElementById(selectId).addEventListener("change", refreshAll);
  }
  document.getElementById("export-png").addEventListener("click", exportChartPng);
  clearError();
  refreshAll().then(populateFilters);
});
