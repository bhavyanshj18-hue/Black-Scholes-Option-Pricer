import math
import numpy as np
from flask import Flask, jsonify, request, render_template
from black_scholes import call_price, put_price, greeks

# Create the web app
app = Flask(__name__)

# The inputs every request must include
PARAMS = ["S", "K", "T", "r", "sigma"]


def read_inputs():
    """Read S, K, T, r, sigma from the URL and convert them to numbers."""
    values = {}
    for name in PARAMS:
        raw = request.args.get(name)
        if raw is None or raw.strip() == "":
            raise ValueError(f"Missing parameter: {name}")
        try:
            number = float(raw)
        except ValueError:
            raise ValueError(f"Parameter {name} must be a number, got '{raw}'.")
        if not math.isfinite(number):
            raise ValueError(f"Parameter {name} must be a finite number.")
        values[name] = number
    return values


def price_for(option_type, S, K, T, r, sigma):
    """Return the call or put price depending on option_type."""
    if option_type == "call":
        return call_price(S, K, T, r, sigma)
    if option_type == "put":
        return put_price(S, K, T, r, sigma)
    raise ValueError("type must be 'call' or 'put'.")


@app.route("/")
def home():
    """Serve the web page."""
    return render_template("index.html")


@app.route("/api/price")
def price():
    """Price a European option and return the price and Greeks as JSON."""
    try:
        inputs = read_inputs()
        option_type = request.args.get("type", "call")
        value = price_for(option_type, **inputs)
        option_greeks = greeks(**inputs, option_type=option_type)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    return jsonify({
        "type": option_type,
        "inputs": inputs,
        "price": value,
        "greeks": option_greeks,
    })


@app.route("/api/charts")
def charts():
    """Return the data for the line chart and the heatmap."""
    try:
        inputs = read_inputs()
        option_type = request.args.get("type", "call")
        S, K, T, r, sigma = (inputs[name] for name in PARAMS)

        current_price = price_for(option_type, S, K, T, r, sigma)

        # --- Line chart: price vs stock price ---
        S_curve = np.linspace(0.5 * S, 1.5 * S, 101)        # 101 points from 50% to 150% of S
        curve_prices = [price_for(option_type, s, K, T, r, sigma) for s in S_curve]
        if option_type == "call":
            payoff = [max(s - K, 0) for s in S_curve]
        else:
            payoff = [max(K - s, 0) for s in S_curve]

        # --- Heatmap: price for a grid of stock prices x volatilities ---
        S_grid = np.linspace(0.8 * S, 1.2 * S, 9)            # 9 stock prices, +/-20%
        vol_grid = np.linspace(0.5 * sigma, 1.5 * sigma, 9)  # 9 volatilities, 50%-150% of sigma
        heatmap_prices = [
            [round(price_for(option_type, s, K, T, r, v), 2) for s in S_grid]
            for v in vol_grid
        ]

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    return jsonify({
        "K": K,
        "current": {"S": S, "price": current_price},
        "curve": {
            "S": S_curve.tolist(),
            "price": curve_prices,
            "payoff": payoff,
        },
        "heatmap": {
            "S": [round(s, 2) for s in S_grid],
            "sigma_pct": [round(v * 100, 1) for v in vol_grid],
            "prices": heatmap_prices,
        },
    })


if __name__ == "__main__":
    app.run(debug=True, port=5001)