# European Option Pricer

An interactive web app that prices European call and put options using the **Black-Scholes model**, with the Greeks, a price chart and a volatility heatmap.

## 🔗 Live demo

**👉 https://black-scholes-option-pricer-mqaf.onrender.com

> ⏳ **Please be patient on the first load.** This site runs on Render's free plan, which puts the app to sleep after about 15 minutes without visitors. When you open the link, it can take **about a minute** for the server to wake up. After that, the site responds instantly.

![Screenshot of the option pricer](images/screenshot.png)

---

## ✨ Features

- **Black-Scholes pricing** for European calls and puts
- **All five Greeks:** Delta, Gamma, Vega, Theta, Rho, shown in intuitive units (per $1, per 1%, per day)
- **Price vs. stock price chart:** the option's value today compared with its payoff at expiry. The gap between them is the time value.
- **Heatmap:** option prices across a grid of stock prices and volatilities
- **Input validation** with clear error messages (for example, time to expiry must be greater than 0)
- **Exploration notebook** covering the theory, experiments, and numerical checks of the Greeks

---

## 📐 The model

The Black-Scholes formula for a European option:

$$d_1 = \frac{\ln(S/K) + (r + \tfrac{1}{2}\sigma^2)T}{\sigma\sqrt{T}} \qquad d_2 = d_1 - \sigma\sqrt{T}$$

$$\text{Call} = S\,N(d_1) - K e^{-rT} N(d_2)$$

$$\text{Put} = K e^{-rT} N(-d_2) - S\,N(-d_1)$$

| Symbol | Meaning |
|---|---|
| S | Current stock price |
| K | Strike price |
| T | Time to expiry (years) |
| r | Risk-free interest rate |
| σ | Volatility |
| N(x) | Standard normal cumulative distribution function |

### The Greeks

| Greek | Measures sensitivity of the option price to… | Units shown |
|---|---|---|
| Delta (Δ) | the stock price | per $1 move in S |
| Gamma (Γ) | delta's sensitivity to the stock price | per $1 move in S |
| Vega (ν) | volatility | per 1 percentage point |
| Theta (Θ) | the passage of time | per day |
| Rho (ρ) | the interest rate | per 1 percentage point |

**Correctness checks:** put-call parity (C − P = S − Ke^(−rT)) is verified, and Delta and Vega are confirmed numerically by "bump and reprice" finite differences.

---

## 🛠 Tech stack

| Layer | Tools |
|---|---|
| Pricing engine | Python, NumPy, SciPy |
| Back end / API | Flask |
| Front end | HTML, CSS, JavaScript, Plotly.js |
| Deployment | Gunicorn, Render |
| Exploration | Jupyter Notebook, Matplotlib |

---

## 🔌 API

The front end talks to a small JSON API, which you can also call directly.

**`GET /api/price`**: price and Greeks
```
/api/price?S=100&K=100&T=1&r=0.05&sigma=0.2&type=call
```
```json
{
  "type": "call",
  "price": 10.4506,
  "greeks": { "delta": 0.6368, "gamma": 0.0188, "vega": 0.3752, "theta": -0.0176, "rho": 0.5323 },
  "inputs": { "S": 100, "K": 100, "T": 1, "r": 0.05, "sigma": 0.2 }
}
```

**`GET /api/charts`**: data for the price chart and heatmap (same parameters).

Invalid input returns HTTP **400** with a message, for example:
```json
{ "error": "Time to expiry T must be greater than 0 (in years)." }
```

---

## 📁 Project structure

```
option-pricer/
├── app.py                  # Flask app: web page + API endpoints
├── black_scholes.py        # Pricing engine: prices, Greeks, validation
├── templates/
│   └── index.html          # Web page
├── static/
│   ├── style.css           # Styling
│   └── script.js           # Calls the API, draws charts
├── notebooks/
│   └── exploration.ipynb   # Theory, experiments, numerical checks
├── requirements.txt        # Packages needed to run the website
└── requirements-dev.txt    # Full environment, including Jupyter
```

---

## 💻 Run locally

```bash
git clone https://github.com/bhavyanshj18-hue/Black-Scholes-Option-Pricer.git
cd Black-Scholes-Option-Pricer
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
python app.py
```


To run just the pricing engine and its self-checks:
```bash
python black_scholes.py
```

---

## 🚀 Possible extensions

- Implied volatility solver (back out σ from a market price)
- Monte Carlo pricer to compare against Black-Scholes
- Binomial tree pricing for American options
- Dividend yield support

---

## ⚠️ Disclaimer

This project is for educational purposes only and is not financial advice.
