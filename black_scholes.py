import math
from scipy.stats import norm


def _validate(S, K, T, r, sigma):
    """Raise a clear error if any input is invalid."""
    if S <= 0:
        raise ValueError("Stock price S must be greater than 0.")
    if K <= 0:
        raise ValueError("Strike price K must be greater than 0.")
    if T <= 0:
        raise ValueError("Time to expiry T must be greater than 0 (in years).")
    if sigma <= 0:
        raise ValueError("Volatility sigma must be greater than 0.")
    # r can be negative (negative interest rates exist), so no check for r.


def _d1_d2(S, K, T, r, sigma):
    """Compute d1 and d2, the two building blocks of Black-Scholes."""
    d1 = (math.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    return d1, d2


def call_price(S, K, T, r, sigma):
    """Price of a European call option."""
    _validate(S, K, T, r, sigma)  
    d1, d2 = _d1_d2(S, K, T, r, sigma)
    return S * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)


def put_price(S, K, T, r, sigma):
    """Price of a European put option."""
    _validate(S, K, T, r, sigma)  
    d1, d2 = _d1_d2(S, K, T, r, sigma)
    return K * math.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)



def greeks(S, K, T, r, sigma, option_type="call"):
    """
    Return the Greeks of a European option as a dictionary.

    Units:
      delta - change in option price per $1 change in S
      gamma - change in delta per $1 change in S
      vega  - change in option price per 1% change in volatility
      theta - change in option price per 1 day passing
      rho   - change in option price per 1% change in interest rate
    """
    _validate(S, K, T, r, sigma)
    if option_type not in ("call", "put"):
        raise ValueError("option_type must be 'call' or 'put'.")

    d1, d2 = _d1_d2(S, K, T, r, sigma)
    pdf_d1 = norm.pdf(d1)              # n(d1): height of the bell curve
    discount = math.exp(-r * T)        # e^(-rT)
    sqrt_T = math.sqrt(T)

    # Gamma and Vega are the same for calls and puts
    gamma = pdf_d1 / (S * sigma * sqrt_T)
    vega = S * pdf_d1 * sqrt_T

    # The part of theta that is the same for both
    theta_common = -S * pdf_d1 * sigma / (2 * sqrt_T)

    if option_type == "call":
        delta = norm.cdf(d1)
        theta = theta_common - r * K * discount * norm.cdf(d2)
        rho = K * T * discount * norm.cdf(d2)
    else:
        delta = norm.cdf(d1) - 1
        theta = theta_common + r * K * discount * norm.cdf(-d2)
        rho = -K * T * discount * norm.cdf(-d2)

    return {
        "delta": delta,
        "gamma": gamma,
        "vega": vega / 100,     # per 1% vol
        "theta": theta / 365,   # per day
        "rho": rho / 100,       # per 1% rate
    }


if __name__ == "__main__":
    S, K, T, r, sigma = 100, 100, 1, 0.05, 0.20

    c = call_price(S, K, T, r, sigma)
    p = put_price(S, K, T, r, sigma)
    print(f"Call price: {c:.4f}")
    print(f"Put price:  {p:.4f}")

    print("\nCall Greeks:")
    for name, value in greeks(S, K, T, r, sigma, "call").items():
        print(f"  {name:>5}: {value:.4f}")

    print("\nPut Greeks:")
    for name, value in greeks(S, K, T, r, sigma, "put").items():
        print(f"  {name:>5}: {value:.4f}")

   
    h = 0.01
    numerical_delta = (call_price(S + h, K, T, r, sigma) - call_price(S - h, K, T, r, sigma)) / (2 * h)
    print(f"\nDelta check: formula {greeks(S, K, T, r, sigma)['delta']:.6f} "
          f"vs numerical {numerical_delta:.6f}")


    try:
        call_price(100, 100, 0, 0.05, 0.20)
    except ValueError as e:
        print(f"\nValidation works: {e}")