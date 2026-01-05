const ctx = document.getElementById('chart').getContext('2d');
const siren = document.getElementById("siren");

let values = [];

const chart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: [],
        datasets: [{
            label: 'People Count',
            data: values,
            borderColor: 'lime',
            tension: 0.3
        }]
    },
    options: {
        scales: {
            y: { beginAtZero: true }
        }
    }
});

setInterval(async () => {

    // 🔴 TEMP DEMO (replace with backend API)
    let inside = Math.floor(Math.random() * 120);
    let entered = inside + Math.floor(Math.random() * 20);
    let exited = Math.floor(Math.random() * 30);

    document.getElementById("inside").innerText = inside;
    document.getElementById("entered").innerText = entered;
    document.getElementById("exited").innerText = exited;

    document.getElementById("zoneA").innerText = entered;
    document.getElementById("zoneB").innerText = exited;
    document.getElementById("zoneC").innerText = inside;

    const limit = parseInt(document.getElementById("limit").value);
    const status = document.getElementById("status");

    if (inside > limit) {
        status.innerText = "LIMIT EXCEEDED";
        status.className = "danger";
        siren.play();
    } else {
        status.innerText = "SAFE";
        status.className = "safe";
        siren.pause();
        siren.currentTime = 0;
    }

    values.push(inside);
    chart.data.labels.push("");
    if (values.length > 15) {
        values.shift();
        chart.data.labels.shift();
    }
    chart.update();

}, 2000);
