const productInput = document.getElementById("productFilter");
const productSelect = document.getElementById("productSelect");
const fefoCheckboxes = document.querySelectorAll(".fefo-filter");
const rows = document.querySelectorAll(".item");
const MAX_DAYS = 30;

// ===== AUTO TICK ≤7 NGÀY =====
fefoCheckboxes.forEach(cb => {
    cb.checked = (cb.value === "danger" || cb.value === "critical");
});

// ===== PROGRESS BAR =====
rows.forEach(row => {
    const daysLeft = parseInt(row.dataset.days);
    const percent = Math.min((daysLeft / MAX_DAYS) * 100, 100);

    const bar = row.querySelector(".progress-bar");
    bar.style.width = percent + "%";

    if (daysLeft <= 3) bar.classList.add("critical");
    else if (daysLeft <= 7) bar.classList.add("danger");
    else if (daysLeft <= 30) bar.classList.add("warning");
    else bar.classList.add("safe");
});

// ===== DROPDOWN SẢN PHẨM =====
const productSet = new Set();
document.querySelectorAll(".product").forEach(td => {
    productSet.add(td.innerText);
});

productSet.forEach(p => {
    const opt = document.createElement("option");
    opt.value = p.toLowerCase();
    opt.textContent = p;
    opt.selected = true;
    productSelect.appendChild(opt);
});

// ===== FILTER KẾT HỢP =====
function applyFilter() {
    const keyword = productInput.value.toLowerCase();
    const selectedProducts = Array.from(productSelect.selectedOptions)
        .map(o => o.value);

    const activeStatuses = Array.from(fefoCheckboxes)
        .filter(cb => cb.checked)
        .map(cb => cb.value);

    rows.forEach(row => {
        const product = row.querySelector(".product").innerText.toLowerCase();
        const status = row.classList[1];

        const matchProduct =
            product.includes(keyword) &&
            selectedProducts.includes(product);

        const matchStatus = activeStatuses.includes(status);

        row.style.display = (matchProduct && matchStatus) ? "" : "none";
    });

    updateCharts();
}

// ===== EVENTS =====
productInput.addEventListener("keyup", applyFilter);
productSelect.addEventListener("change", applyFilter);
fefoCheckboxes.forEach(cb => cb.addEventListener("change", applyFilter));

// ===== CHARTS =====
let expiryChart, productChart;

function updateCharts() {
    updateExpiryChart();
    updateProductChart();
}

function updateExpiryChart() {
    let critical = 0, danger = 0, warning = 0;

    rows.forEach(row => {
        if (row.style.display === "none") return;
        if (row.classList.contains("critical")) critical++;
        else if (row.classList.contains("danger")) danger++;
        else if (row.classList.contains("warning")) warning++;
    });

    if (expiryChart) expiryChart.destroy();

    expiryChart = new Chart(
        document.getElementById("expiryChart"),
        {
            type: "bar",
            data: {
                labels: ["≤3 ngày", "≤7 ngày", "≤30 ngày"],
                datasets: [{
                    label: "Số lô hàng",
                    data: [critical, danger, warning],
                    backgroundColor: ["#ef4444", "#f97316", "#eab308"]
                }]
            }
        }
    );
}

function updateProductChart() {
    const map = {};

    rows.forEach(row => {
        if (row.style.display === "none") return;

        const product = row.querySelector(".product").innerText;
        const status = row.classList[1];

        if (!map[product]) {
            map[product] = { critical: 0, danger: 0, warning: 0 };
        }
        if (status !== "safe") map[product][status]++;
    });

    if (productChart) productChart.destroy();

    productChart = new Chart(
        document.getElementById("productChart"),
        {
            type: "bar",
            data: {
                labels: Object.keys(map),
                datasets: [
                    { label: "≤3 ngày", data: Object.values(map).map(v => v.critical), backgroundColor: "#ef4444" },
                    { label: "≤7 ngày", data: Object.values(map).map(v => v.danger), backgroundColor: "#f97316" },
                    { label: "≤30 ngày", data: Object.values(map).map(v => v.warning), backgroundColor: "#eab308" }
                ]
            },
            options: {
                scales: {
                    x: { stacked: true },
                    y: { stacked: true }
                }
            }
        }
    );
}


// ===== RUN =====
applyFilter();

document.getElementById("btnExportPdf").addEventListener("click", () => {
    window.location.href = "/export-pdf";
});


