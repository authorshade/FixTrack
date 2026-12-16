// Panel grafikleri: veriler sayfadaki JSON bloğundan okunur.
document.addEventListener("DOMContentLoaded", function () {
  var node = document.getElementById("chart-data");
  if (!node || typeof Chart === "undefined") return;
  var data = JSON.parse(node.textContent);
  var palette = ["#FF6A00", "#0D0D0D", "#B3B3B3", "#FF8533", "#555555", "#2ECC71", "#E74C3C", "#999999"];

  var statusEl = document.getElementById("statusChart");
  if (statusEl) {
    new Chart(statusEl, {
      type: "doughnut",
      data: {
        labels: data.status.labels,
        datasets: [{ data: data.status.values, backgroundColor: palette }]
      },
      options: { maintainAspectRatio: false, plugins: { legend: { position: "right" } } }
    });
  }

  var revenueEl = document.getElementById("revenueChart");
  if (revenueEl && data.revenue) {
    new Chart(revenueEl, {
      type: "bar",
      data: {
        labels: data.revenue.labels,
        datasets: [{ label: "Tahsilat", data: data.revenue.values, backgroundColor: "#FF6A00" }]
      },
      options: { maintainAspectRatio: false, plugins: { legend: { display: false } } }
    });
  }
});
