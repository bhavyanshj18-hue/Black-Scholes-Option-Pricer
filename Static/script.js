// Grab the elements we need from the page
const form = document.getElementById("pricer-form");
const errorBox = document.getElementById("error");
const results = document.getElementById("results");

// Run this when the form is submitted (Calculate clicked, or Enter pressed)
form.addEventListener("submit", async (event) => {
    event.preventDefault();   // stop the browser reloading the page

    // 1. Read the inputs. Rate and volatility are in %, so convert to decimals.
    const params = new URLSearchParams({
        S: form.S.value,
        K: form.K.value,
        T: form.T.value,
        r: Number(form.r.value) / 100,
        sigma: Number(form.sigma.value) / 100,
        type: form.type.value,
    });

    try {
        // 2. Call the Flask API
        const response = await fetch(`/api/price?${params}`);
        const data = await response.json();

        // 3. If Flask returned an error (status 400), show its message
        if (!response.ok) {
            showError(data.error);
            return;
        }

        // 4. Otherwise show the results
        showResults(data);
    } catch (err) {
        // fetch failed completely, e.g. the server isn't running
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

function showError(message) {
    results.classList.add("hidden");
    errorBox.textContent = message;
    errorBox.classList.remove("hidden");
}