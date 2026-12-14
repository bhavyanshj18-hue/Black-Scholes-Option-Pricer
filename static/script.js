// Grab the elements we need from the page
const form = document.getElementById("pricer-form");
const errorBox = document.getElementById("error");
const results = document.getElementById("results");
const charts = document.getElementById("charts");

// Plotly settings shared by both charts
const plotConfig = { responsive: true, displayModeBar: false };

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const params = new URLSearchParams({
        S: form.S.value,
        K: form.K.value,
        T: form.T.value,
        r: Number(form.r.value) / 100,
        sigma: Number(form.sigma.value) / 100,
        type: form.type.value,
    });

    try {
        // 1. Price + Greeks
        const response = await fetch(`/api/price?${params}`);
        const data = await response.json();
        if (!response.ok) {
            showError(data.error);
            return;
        }
        showResults(data);

        // 2. Chart data
        await loadCharts(params);
    } catch (err) {
        showError("Could not reach the server. Is it running?");
    }
});

function showResults(data) {
    errorBox.classList.add("hidden");

    document.getElementById("result-type").textContent =
        data.type === "call" ? "Call" : "Put";
    document.getElementById("price").textContent = data.price.toFixed(4);

    document.getElementById("delta").textContent = data.greeks.delta.toFixed(4);
    document.getElementById("gamma").textContent = data.greeks.gamma.toFixed(4);
    document.getElementById("vega").textContent  = data.greeks.vega.toFixed(4);
    document.getElementById("theta").textContent = data.greeks.theta.toFixed(4);
    document.getElementById("rho").textContent   = data.greeks.rho.toFixed(4);

    results.classList.remove("hidden");
}

async function loadCharts(params) {
    const response = await fetch(`/api/charts?${params}`);
    const data = await response.json();
    if (!response.ok) {
        showError(data.error);
        return;
    }

    // Unhide first: Plotly needs a visible box to measure its size
    charts.classList.remove("hidden");
    drawLineChart(data);
    drawHeatmap(data);
}

function drawLineChart(data) {
    const traces = [
        {
            x: data.curve.S,
            y: data.curve.price,
            mode: "lines",
            name: "Option price today",
            line: { width: 3, color: "#2563eb" },
        },
        {
            x: data.curve.S,
            y: data.curve.payoff,
            mode: "lines",
            name: "Payoff at expiry",
            line: { dash: "dash", color: "#9aa5b1" },
        },
        {
            x: [data.current.S],
            y: [data.current.price],
            mode: "markers",
            name: "Your input",
            marker: { size: 10, color: "#dc2626" },
        },
    ];

    const layout = {
        margin: { t: 40, r: 20, b: 50, l: 60 },
        xaxis: { title: { text: "Stock price S" } },
        yaxis: { title: { text: "Option value" } },
        legend: { orientation: "h", x: 0, y: 1.15 },
        // Vertical dotted line at the strike price
        shapes: [{
            type: "line",
            x0: data.K, x1: data.K,
            y0: 0, y1: 1, yref: "paper",
            line: { dash: "dot", color: "gray" },
        }],
    };

    Plotly.react("line-chart", traces, layout, plotConfig);
}

function drawHeatmap(data) {
    const trace = {
        type: "heatmap",
        x: data.heatmap.S,
        y: data.heatmap.sigma_pct,
        z: data.heatmap.prices,
        colorscale: "Viridis",
        texttemplate: "%{z:.2f}",   // write the price inside each cell
        hovertemplate: "S = %{x}<br>Volatility = %{y}%<br>Price = %{z:.2f}<extra></extra>",
        colorbar: { title: { text: "Price" } },
    };

    const layout = {
        margin: { t: 20, r: 20, b: 50, l: 60 },
        xaxis: { title: { text: "Stock price S" } },
        yaxis: { title: { text: "Volatility (%)" } },
    };

    Plotly.react("heatmap", [trace], layout, plotConfig);
}

function showError(message) {
    results.classList.add("hidden");
    charts.classList.add("hidden");
    errorBox.textContent = message;
    errorBox.classList.remove("hidden");
}