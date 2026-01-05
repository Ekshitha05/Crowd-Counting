<script>
const siren = document.getElementById("siren");
let sirenPlaying = false;

const ctx = document.getElementById("chart").getContext("2d");

const chart = new Chart(ctx, {
    type: "line",
    data: {
        labels: [],
        datasets: [
            {
                label: "People Inside",
                data: [],
                borderColor: "lime",
                tension: 0.3
            },
            {
                label: "Limit",
                data: [],
                borderColor: "red",
                borderDash: [5, 5]
            }
        ]
    },
    options: {
        animation: false,
        scales: {
            y: { beginAtZero: true }
        }
    }
});

async function updateDashboard() {
    const res = await fetch("/data");   // ✅ CORRECT ENDPOINT
    const data = await res.json();

    // Numbers
    document.getElementById("inside").innerText = data.zoneC;
    document.getElementById("entered").innerText = data.zoneA;
    document.getElementById("exited").innerText = data.zoneB;

    document.getElementById("zoneA").innerText = data.zoneA;
    document.getElementById("zoneB").innerText = data.zoneB;
    document.getElementById("zoneC").innerText = data.zoneC;

    const status = document.getElementById("status");

    // 🚨 LIMIT LOGIC + SIREN
    if (data.playSiren) {
        status.innerText = "LIMIT EXCEEDED";
        status.className = "danger";

        if (!sirenPlaying) {
            siren.currentTime = 0;
            siren.play().catch(() => {});
            sirenPlaying = true;
        }
    } else {
        status.innerText = "SAFE";
        status.className = "safe";
        siren.pause();
        siren.currentTime = 0;
        sirenPlaying = false;
    }

    // 📈 GRAPH UPDATE
    chart.data.labels.push("");
    chart.data.datasets[0].data.push(data.zoneC);
    chart.data.datasets[1].data.push(data.limit);

    if (chart.data.labels.length > 20) {
        chart.data.labels.shift();
        chart.data.datasets.forEach(ds => ds.data.shift());
    }

    chart.update();
}

// 🔢 LIMIT CHANGE (USER CONTROL)
document.getElementById("limitInput").addEventListener("change", e => {
    fetch(`/set_limit?limit=${e.target.value}`, { method: "POST" });
});

// 🔄 AUTO UPDATE
setInterval(updateDashboard, 2000);
</script>
