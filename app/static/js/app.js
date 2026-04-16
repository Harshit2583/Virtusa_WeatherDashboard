(() => {
  const $ = (id) => document.getElementById(id);
  const $$ = (selector) => Array.from(document.querySelectorAll(selector));

  function setTheme(theme) {
    document.documentElement.setAttribute("data-bs-theme", theme);
    localStorage.setItem("theme", theme);
    const btn = $("themeToggle");
    if (btn) btn.textContent = theme === "dark" ? "Light mode" : "Dark mode";
  }

  function initTheme() {
    const saved = localStorage.getItem("theme");
    if (saved === "dark" || saved === "light") {
      setTheme(saved);
      return;
    }
    const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    setTheme(prefersDark ? "dark" : "light");
  }

  function markActiveNav() {
    const path = window.location.pathname;
    $$("nav .nav-link").forEach((link) => {
      const href = link.getAttribute("href");
      const active = href === path;
      link.classList.toggle("active", active);
      if (active) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    });
  }

  function showError(message) {
    const box = $("errorBox");
    if (!box) return;
    if (!message) {
      box.classList.add("d-none");
      box.textContent = "";
      return;
    }
    box.classList.remove("d-none");
    box.textContent = message;
  }

  async function getJson(url) {
    const res = await fetch(url, { headers: { "Accept": "application/json" } });
    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.ok === false) {
      throw new Error(data.error || `Request failed (${res.status})`);
    }
    return data;
  }

  function formatC(x) {
    if (x === null || x === undefined || Number.isNaN(x)) return "—";
    return `${x.toFixed(1)}°C`;
  }

  function formatPct(x) {
    if (x === null || x === undefined || Number.isNaN(x)) return "—";
    return `${x.toFixed(0)}%`;
  }

  function formatDate(iso) {
    try {
      return new Date(iso).toLocaleString();
    } catch {
      return iso;
    }
  }

  function initHome() {
    const cityInput = $("cityInput");
    const fetchBtn = $("fetchBtn");
    const auto = $("autoRefresh");
    const exportLink = $("exportLink");

    let timer = null;

    async function fetchCurrent() {
      showError("");
      const city = (cityInput?.value || "").trim();
      try {
        const data = await getJson(`/api/current?city=${encodeURIComponent(city)}`);
        const r = data.data;
        $("cityOut").textContent = r.city || "—";
        $("tempOut").textContent = formatC(r.temperature_c);
        $("humOut").textContent = formatPct(r.humidity_pct);
        $("metaOut").textContent = `${formatDate(r.observed_at)} • ${r.weather_main || "—"}`;
        if (exportLink) {
          exportLink.href = `/api/export.csv?city=${encodeURIComponent(r.city || city)}&days=30`;
        }
      } catch (e) {
        showError(e.message);
      }
    }

    function updateTimer() {
      if (timer) {
        clearInterval(timer);
        timer = null;
      }
      if (auto && auto.checked) {
        timer = setInterval(fetchCurrent, 60000);
      }
    }

    fetchBtn?.addEventListener("click", fetchCurrent);
    cityInput?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") fetchCurrent();
    });
    auto?.addEventListener("change", updateTimer);

    fetchCurrent();
  }

  function initTrends() {
    const cityInput = $("cityInput");
    const daysSelect = $("daysSelect");
    const loadBtn = $("loadBtn");

    let tempChart = null;
    let humChart = null;

    function buildLineChart(canvas, label, labels, data, color) {
      const ctx = canvas.getContext("2d");
      return new Chart(ctx, {
        type: "line",
        data: {
          labels,
          datasets: [
            {
              label,
              data,
              borderColor: color,
              backgroundColor: `${color}66`,
              tension: 0.25,
              pointRadius: 2,
              pointHoverRadius: 4,
              fill: true,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            x: {
              grid: { color: "rgba(255,255,255,0.08)" },
              ticks: {
                callback: function (value) {
                  const iso = labels[value];
                  return iso ? new Date(iso).toLocaleDateString() : "";
                },
                maxRotation: 0,
                autoSkip: true,
              },
            },
            y: {
              grid: { color: "rgba(255,255,255,0.08)" },
              ticks: { color: "#d6ddf5" },
            },
          },
          plugins: {
            legend: { labels: { color: "#dbe3ff" } },
          },
        },
      });
    }

    async function loadTrends() {
      showError("");
      const city = (cityInput?.value || "").trim();
      const days = daysSelect?.value || "7";
      try {
        const payload = await getJson(`/api/trends?city=${encodeURIComponent(city)}&days=${encodeURIComponent(days)}`);
        const labels = payload.data.labels;
        const temps = payload.data.temperature_c;
        const hums = payload.data.humidity_pct;

        const tCanvas = $("tempChart");
        const hCanvas = $("humChart");

        if (tempChart) tempChart.destroy();
        if (humChart) humChart.destroy();

        tempChart = buildLineChart(tCanvas, "Temperature (°C)", labels, temps, "#0d6efd");
        humChart = buildLineChart(hCanvas, "Humidity (%)", labels, hums, "#20c997");
      } catch (e) {
        showError(e.message);
      }
    }

    loadBtn?.addEventListener("click", loadTrends);
    cityInput?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") loadTrends();
    });
    loadTrends();
  }

  function initPrediction() {
    const cityInput = $("cityInput");
    const aheadSelect = $("aheadSelect");
    const historySelect = $("historySelect");
    const predictBtn = $("predictBtn");

    let predChart = null;

    function buildPredChart(labels, temps) {
      const ctx = $("predChart").getContext("2d");
      return new Chart(ctx, {
        type: "bar",
        data: {
          labels,
          datasets: [
            {
              label: "Predicted Temp (°C)",
              data: temps,
              backgroundColor: "#8b5cf6cc",
              borderRadius: 8,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { labels: { color: "#dbe3ff" } },
          },
          scales: {
            x: { grid: { color: "rgba(255,255,255,0.08)" }, ticks: { color: "#d6ddf5" } },
            y: { grid: { color: "rgba(255,255,255,0.08)" }, ticks: { color: "#d6ddf5" } },
          },
        },
      });
    }

    async function predict() {
      showError("");
      const city = (cityInput?.value || "").trim();
      const days = aheadSelect?.value || "5";
      const historyDays = historySelect?.value || "30";
      try {
        const payload = await getJson(
          `/api/predict?city=${encodeURIComponent(city)}&days=${encodeURIComponent(days)}&history_days=${encodeURIComponent(historyDays)}`
        );

        const labels = payload.data.map((p) => new Date(p.date).toLocaleDateString());
        const temps = payload.data.map((p) => p.temperature_c);

        $("metaOut").textContent = `${payload.city} • history points: ${payload.history_points} • model: ${payload.model}`;

        const tbody = $("predTable");
        tbody.innerHTML = payload.data
          .map((p) => `<tr><td>${new Date(p.date).toLocaleDateString()}</td><td class="text-end">${p.temperature_c.toFixed(1)}</td></tr>`)
          .join("");

        if (predChart) predChart.destroy();
        predChart = buildPredChart(labels, temps);
      } catch (e) {
        showError(e.message);
        $("metaOut").textContent = "—";
        $("predTable").innerHTML = "";
        if (predChart) predChart.destroy();
        predChart = null;
      }
    }

    predictBtn?.addEventListener("click", predict);
    cityInput?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") predict();
    });
    predict();
  }

  document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    markActiveNav();
    $("themeToggle")?.addEventListener("click", () => {
      const cur = document.documentElement.getAttribute("data-bs-theme") || "light";
      setTheme(cur === "dark" ? "light" : "dark");
    });

    if (window.PAGE === "home") initHome();
    if (window.PAGE === "trends") initTrends();
    if (window.PAGE === "prediction") initPrediction();
  });
})();

