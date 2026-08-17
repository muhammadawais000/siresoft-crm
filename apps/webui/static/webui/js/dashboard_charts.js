(function () {
  const data = JSON.parse(document.getElementById("chart-data").textContent);

  const palette = ["#3457b2", "#5478cb", "#82a0de", "#10b981", "#f59e0b", "#f43f5e"];
  Chart.defaults.font.family = "Inter, ui-sans-serif, system-ui, sans-serif";
  Chart.defaults.color = "#475569";

  new Chart(document.getElementById("chart-lead-status"), {
    type: "doughnut",
    data: {
      labels: data.leadStatus.labels,
      datasets: [{ data: data.leadStatus.data, backgroundColor: palette, borderWidth: 0 }],
    },
    options: { plugins: { legend: { position: "bottom" } }, maintainAspectRatio: false },
  });

  new Chart(document.getElementById("chart-pipeline-stage"), {
    type: "bar",
    data: {
      labels: data.pipelineByStage.labels,
      datasets: [{ label: "Open value ($)", data: data.pipelineByStage.data, backgroundColor: "#3457b2", borderRadius: 4 }],
    },
    options: {
      plugins: { legend: { display: false } },
      maintainAspectRatio: false,
      scales: { y: { beginAtZero: true } },
    },
  });

  new Chart(document.getElementById("chart-leads-trend"), {
    type: "line",
    data: {
      labels: data.leadsTrend.labels,
      datasets: [{
        label: "Leads created",
        data: data.leadsTrend.data,
        borderColor: "#3457b2",
        backgroundColor: "rgba(52,87,178,0.1)",
        fill: true,
        tension: 0.35,
        pointRadius: 2,
      }],
    },
    options: {
      plugins: { legend: { display: false } },
      maintainAspectRatio: false,
      scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
    },
  });

  new Chart(document.getElementById("chart-deals-outcome"), {
    type: "bar",
    data: {
      labels: data.dealsOutcome.labels,
      datasets: [{
        label: "Deals",
        data: data.dealsOutcome.data,
        backgroundColor: ["#10b981", "#f43f5e"],
        borderRadius: 4,
      }],
    },
    options: {
      indexAxis: "y",
      plugins: { legend: { display: false } },
      maintainAspectRatio: false,
      scales: { x: { beginAtZero: true, ticks: { precision: 0 } } },
    },
  });
})();
