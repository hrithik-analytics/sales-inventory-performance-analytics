const data = window.SALES_DATA || [];
const inr = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});
const integer = new Intl.NumberFormat("en-IN");

const filters = {
  region: document.querySelector("#regionFilter"),
  category: document.querySelector("#categoryFilter"),
  channel: document.querySelector("#channelFilter"),
};

function unique(field) {
  return [...new Set(data.map((row) => row[field]))].sort();
}

function fillSelect(element, values) {
  element.innerHTML = '<option value="All">All</option>' +
    values.map((value) => `<option value="${value}">${value}</option>`).join("");
}

function filteredData() {
  return data.filter((row) =>
    (filters.region.value === "All" || row.region === filters.region.value) &&
    (filters.category.value === "All" || row.category === filters.category.value) &&
    (filters.channel.value === "All" || row.channel === filters.channel.value)
  );
}

function sum(rows, field) {
  return rows.reduce((total, row) => total + Number(row[field] || 0), 0);
}

function group(rows, field) {
  return rows.reduce((result, row) => {
    const key = row[field];
    result[key] ||= [];
    result[key].push(row);
    return result;
  }, {});
}

function updateMetrics(rows) {
  const revenue = sum(rows, "revenue");
  const profit = sum(rows, "profit");
  const units = sum(rows, "quantity");
  const orders = new Set(rows.map((row) => row.order_id)).size;
  const margin = revenue ? profit / revenue * 100 : 0;

  document.querySelector("#revenueMetric").textContent = inr.format(revenue);
  document.querySelector("#profitMetric").textContent = inr.format(profit);
  document.querySelector("#unitsMetric").textContent = integer.format(units);
  document.querySelector("#aovMetric").textContent = inr.format(orders ? revenue / orders : 0);
  document.querySelector("#revenueSub").textContent = `${integer.format(orders)} validated orders`;
  document.querySelector("#profitSub").textContent = `${margin.toFixed(1)}% profit margin`;
  document.querySelector("#ordersSub").textContent = `${integer.format(rows.length)} transaction rows`;
  document.querySelector("#aovSub").textContent = "Revenue per order";
}

function updateCategories(rows) {
  const grouped = group(rows, "category");
  const values = Object.entries(grouped)
    .map(([name, categoryRows]) => ({ name, revenue: sum(categoryRows, "revenue") }))
    .sort((a, b) => b.revenue - a.revenue);
  const maximum = Math.max(...values.map((item) => item.revenue), 1);
  document.querySelector("#categoryBars").innerHTML = values.map((item) => `
    <div>
      <div class="bar-head"><span>${item.name}</span><span>${inr.format(item.revenue)}</span></div>
      <div class="bar-track"><div class="bar-fill" style="width:${item.revenue / maximum * 100}%"></div></div>
    </div>
  `).join("");
}

function updateProducts(rows) {
  const grouped = group(rows, "product_name");
  const products = Object.entries(grouped).map(([name, productRows]) => {
    const revenue = sum(productRows, "revenue");
    const profit = sum(productRows, "profit");
    return { name, revenue, margin: revenue ? profit / revenue * 100 : 0 };
  }).sort((a, b) => b.revenue - a.revenue).slice(0, 6);

  document.querySelector("#productTable").innerHTML = products.map((item) => `
    <tr>
      <td>${item.name}</td>
      <td>${inr.format(item.revenue)}</td>
      <td class="positive">${item.margin.toFixed(1)}%</td>
    </tr>
  `).join("");
}

function updateInventory(rows) {
  const latest = {};
  [...rows].sort((a, b) => a.order_date.localeCompare(b.order_date)).forEach((row) => {
    latest[row.product_name] = row;
  });
  const alerts = Object.values(latest)
    .filter((row) => row.stock_on_hand <= row.reorder_level)
    .sort((a, b) => a.stock_on_hand - b.stock_on_hand);

  document.querySelector("#alertCount").textContent = `${alerts.length} alert${alerts.length === 1 ? "" : "s"}`;
  document.querySelector("#inventoryAlerts").innerHTML = alerts.length
    ? alerts.slice(0, 6).map((item) => `
      <div class="alert">
        <strong>${item.product_name}</strong>
        <span>${item.stock_on_hand}</span>
        <small>Reorder level: ${item.reorder_level}</small>
      </div>
    `).join("")
    : '<div class="empty">No reorder alerts for this selection.</div>';
}

function drawTrend(rows) {
  const canvas = document.querySelector("#trendChart");
  const context = canvas.getContext("2d");
  const ratio = window.devicePixelRatio || 1;
  const displayWidth = canvas.clientWidth;
  const displayHeight = canvas.clientHeight;
  canvas.width = displayWidth * ratio;
  canvas.height = displayHeight * ratio;
  context.scale(ratio, ratio);

  const grouped = group(rows, "month");
  const months = [...new Set(data.map((row) => row.month))].sort();
  const revenue = months.map((month) => sum(grouped[month] || [], "revenue"));
  const profit = months.map((month) => sum(grouped[month] || [], "profit"));
  const maximum = Math.max(...revenue, 1);
  const padding = { top: 22, right: 18, bottom: 38, left: 56 };
  const width = displayWidth - padding.left - padding.right;
  const height = displayHeight - padding.top - padding.bottom;

  context.clearRect(0, 0, displayWidth, displayHeight);
  context.font = "11px system-ui";
  context.strokeStyle = "rgba(141,166,182,0.16)";
  context.fillStyle = "#7893a4";
  context.lineWidth = 1;

  for (let line = 0; line <= 4; line += 1) {
    const y = padding.top + height * line / 4;
    context.beginPath();
    context.moveTo(padding.left, y);
    context.lineTo(displayWidth - padding.right, y);
    context.stroke();
    const value = maximum * (1 - line / 4);
    context.fillText(`INR ${(value / 100000).toFixed(1)}L`, 0, y + 4);
  }

  months.forEach((month, index) => {
    const x = padding.left + width * index / Math.max(months.length - 1, 1);
    context.fillText(month.slice(5), x - 7, displayHeight - 11);
  });

  function line(values, color) {
    const gradient = context.createLinearGradient(0, padding.top, 0, displayHeight);
    gradient.addColorStop(0, `${color}44`);
    gradient.addColorStop(1, `${color}00`);
    context.beginPath();
    values.forEach((value, index) => {
      const x = padding.left + width * index / Math.max(values.length - 1, 1);
      const y = padding.top + height - value / maximum * height;
      if (index === 0) context.moveTo(x, y);
      else context.lineTo(x, y);
    });
    context.strokeStyle = color;
    context.lineWidth = 2.5;
    context.stroke();

    context.lineTo(padding.left + width, padding.top + height);
    context.lineTo(padding.left, padding.top + height);
    context.closePath();
    context.fillStyle = gradient;
    context.fill();

    values.forEach((value, index) => {
      const x = padding.left + width * index / Math.max(values.length - 1, 1);
      const y = padding.top + height - value / maximum * height;
      context.beginPath();
      context.arc(x, y, 3.2, 0, Math.PI * 2);
      context.fillStyle = color;
      context.fill();
    });
  }

  line(revenue, "#37d7c4");
  line(profit, "#4d8dff");
}

function render() {
  const rows = filteredData();
  updateMetrics(rows);
  updateCategories(rows);
  updateProducts(rows);
  updateInventory(rows);
  drawTrend(rows);
}

fillSelect(filters.region, unique("region"));
fillSelect(filters.category, unique("category"));
fillSelect(filters.channel, unique("channel"));
Object.values(filters).forEach((filter) => filter.addEventListener("change", render));
document.querySelector("#resetFilters").addEventListener("click", () => {
  Object.values(filters).forEach((filter) => { filter.value = "All"; });
  render();
});
window.addEventListener("resize", render);
render();
