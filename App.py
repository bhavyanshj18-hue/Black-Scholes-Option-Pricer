import math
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

        if option_type == "call":
            value = call_price(**inputs)
        elif option_type == "put":
            value = put_price(**inputs)
        else:
            raise ValueError("type must be 'call' or 'put'.")

        option_greeks = greeks(**inputs, option_type=option_type)

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    return jsonify({
        "type": option_type,
        "inputs": inputs,
        "price": value,
        "greeks": option_greeks,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5001)