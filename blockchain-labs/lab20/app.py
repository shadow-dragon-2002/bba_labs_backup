from flask import Flask, request, render_template_string
import random
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

P = 2087  # small prime – good for demo/learning only – NOT secure for real use

def polynom(x, coefficients, mod=P):
    """
    Evaluate polynomial at x modulo mod.
    coefficients[0] = constant term (the secret)
    coefficients[1..k-1] = random coefficients
    """
    result = 0
    for i, coeff in enumerate(coefficients):
        # result += coeff * x^i mod P
        result = (result + (coeff % mod) * pow(x, i, mod)) % mod
    return result


def generate_shares(secret, k, n, mod=P):
    if not (1 <= k <= n):
        raise ValueError("Invalid threshold: k must be between 1 and n")
    if secret < 0 or secret >= mod:
        raise ValueError(f"Secret must be in range [0, {mod-1}]")

    # coefficients[0] = secret, [1..k-1] = random
    coeffs = [secret] + [random.randint(0, mod-1) for _ in range(k-1)]
    logging.info(f"Polynomial coefficients: {coeffs}")

    shares = []
    for i in range(1, n+1):
        y = polynom(i, coeffs, mod)
        shares.append((i, y))

    logging.info(f"Generated shares: {shares}")
    return shares, k   # return k too so we can show it in UI


def reconstruct_secret(shares, mod=P):
    """
    Lagrange interpolation to find f(0) over finite field (mod P).
    """
    if len(shares) < 2:
        raise ValueError("Need at least 2 shares to attempt reconstruction")

    xs = [p[0] for p in shares]
    ys = [p[1] for p in shares]
    k = len(shares)

    secret = 0
    for i in range(k):
        xi = xs[i]
        yi = ys[i]
        li = yi
        for j in range(k):
            if i == j:
                continue
            xj = xs[j]
            # term for L_i(0) = product over j≠i of  (0 - xj) / (xi - xj)
            num = (-xj) % mod
            denom = (xi - xj) % mod
            inv_denom = pow(denom, mod - 2, mod)   # modular inverse
            li = (li * num * inv_denom) % mod
        secret = (secret + li) % mod

    logging.info(f"Reconstructed from {k} shares → {secret}")
    return secret


# ── HTML Template ───────────────────────────────────────────────────────────────
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Shamir's Secret Sharing Demo</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 900px; margin: 0 auto; padding: 20px; background: #f8f9fa; }
        h1 { color: #2c3e50; text-align: center; }
        .section { margin: 30px 0; padding: 25px; background: white; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        label { display: block; margin: 12px 0 6px; font-weight: bold; }
        input, textarea { width: 100%; padding: 10px; margin-bottom: 12px; border: 1px solid #ccc; border-radius: 5px; font-family: monospace; }
        button { padding: 12px 24px; background: #007bff; color: white; border: none; border-radius: 5px; cursor: pointer; font-size: 1.05em; }
        button:hover { background: #0056b3; }
        pre { background: #f1f3f5; padding: 15px; border-radius: 6px; overflow-x: auto; font-size: 0.95em; }
        .error { color: #dc3545; font-weight: bold; margin: 15px 0; }
        .success { color: #28a745; font-weight: bold; font-size: 1.4em; margin: 15px 0; }
        .note { color: #6c757d; font-size: 0.9em; text-align: center; margin-top: 40px; }
    </style>
</head>
<body>
    <h1>Shamir's Secret Sharing (k,n) – Educational Demo</h1>
    <p style="text-align:center;">Field prime: {{ p }}</p>

    <div class="section">
        <h2>1. Generate Shares</h2>
        <form method="POST">
            <input type="hidden" name="action" value="generate">
            
            <label>Secret (integer 0–{{ p-1 }}):</label>
            <input type="number" name="secret" min="0" max="{{ p-1 }}" required>

            <label>Threshold k (minimum shares needed):</label>
            <input type="number" name="threshold" min="2" max="15" value="3" required>

            <label>Total shares n:</label>
            <input type="number" name="total" min="2" max="20" value="5" required>

            <button type="submit">Generate Shares</button>
        </form>

        {% if result %}
        <h3>Generated Shares (threshold = {{ threshold }}):</h3>
        <pre>{% for x,y in result %}({{ x }}, {{ y }})\n{% endfor %}</pre>
        <p class="success">Keep at least {{ threshold }} of these shares safe!</p>
        {% endif %}

        {% if error %}
        <p class="error">{{ error }}</p>
        {% endif %}
    </div>

    <div class="section">
        <h2>2. Reconstruct Secret</h2>
        <form method="POST">
            <input type="hidden" name="action" value="reconstruct">
            
            <label>Paste shares (one per line – format: (x,y) or x,y):</label>
            <textarea name="shares" rows="9" placeholder="Examples:\n(1, 1456)\n(3, 789)\n(4, 2012)\n\nor:\n1,1456\n3,789\n4,2012" required></textarea>
            <button type="submit">Reconstruct Secret</button>
        </form>

        {% if reconstructed is not none %}
            {% if reconstructed.error %}
            <p class="error">Error: {{ reconstructed.error }}</p>
            {% else %}
            <h3>Reconstructed Secret:</h3>
            <p class="success">{{ reconstructed.value }}</p>
            {% endif %}
        {% endif %}

        {% if error %}
        <p class="error">{{ error }}</p>
        {% endif %}
    </div>

    <div class="note">
        <strong>Important:</strong><br>
        • Use <strong>at least k shares</strong> from the same generation.<br>
        • Fewer than k shares → wrong result (that's expected).<br>
        • More than k shares → still correct (Lagrange works).<br>
        • This is an educational demo — Do NOT use for real secrets!
    </div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    reconstructed = None
    error = None
    threshold = None

    if request.method == "POST":
        action = request.form.get("action")

        if action == "generate":
            try:
                secret = int(request.form["secret"])
                k = int(request.form["threshold"])
                n = int(request.form["total"])
                shares, used_k = generate_shares(secret, k, n)
                result = shares
                threshold = used_k
            except ValueError as e:
                error = str(e)

        elif action == "reconstruct":
            shares_input = request.form.get("shares", "").strip()
            shares = []

            for line in shares_input.splitlines():
                line = line.strip()
                if not line:
                    continue
                # Clean up common formats
                line = line.strip("()[] \t").replace(" ", "")
                if "," not in line:
                    continue
                try:
                    parts = line.split(",", 1)
                    x = int(parts[0].strip())
                    y = int(parts[1].strip())
                    if 1 <= x <= 100 and 0 <= y < P:
                        shares.append((x, y))
                except:
                    continue

            if not shares:
                error = "No valid shares found. Use format: (1,456) or 1,456 — one per line"
            else:
                try:
                    secret = reconstruct_secret(shares)
                    reconstructed = {"value": secret}
                except Exception as e:
                    error = f"Reconstruction failed: {str(e)}"
                    reconstructed = {"error": str(e)}

    return render_template_string(
        HTML_TEMPLATE,
        p=P,
        result=result,
        threshold=threshold,
        reconstructed=reconstructed,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)