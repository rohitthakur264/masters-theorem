import os
import math
import numpy as np
import matplotlib.pyplot as plt
from flask import Flask, render_template, request

app = Flask(__name__)
PLOT_FOLDER = "static/plots"
os.makedirs(PLOT_FOLDER, exist_ok=True)

def master_theorem(a, b, k, p):
    steps = []
    log_val = math.log(a, b)

    steps.append(f"<b>📌 Recurrence Relation:</b> T(n) = {a}T(n/{b}) + Θ(n^{k} · log^{p}(n))")
    steps.append(f"<b>Step 1:</b> Compute log base {b} of {a}: log_{b}({a}) = {log_val:.4f}")

    # Case detection
    if k < log_val:
        complexity = f"Θ(n^{log_val:.4f})"
        case = 1
    elif k == log_val:
        complexity = f"Θ(n^{k} · log^{p+1}(n))"
        case = 2
    else:
        complexity = f"Θ(n^{k})"
        case = 3

    # Step 2 explanation
    steps.append("<b>Step 2:</b> Compare f(n) with n^log_b(a)")
    if case == 1:
        steps.append(f"   Since k = {k} < log_b(a) = {log_val:.4f}, ✅ <b>Case 1 applies</b>")
        steps.append(f"   → Recursive part dominates → T(n) = {complexity}")
    elif case == 2:
        steps.append(f"   Since k = log_b(a) = {log_val:.4f}, ✅ <b>Case 2 applies</b>")
        steps.append(f"   → Both parts contribute equally → T(n) = {complexity}")
    else:
        steps.append(f"   Since k = {k} > log_b(a) = {log_val:.4f}, ✅ <b>Case 3 applies</b>")
        steps.append(f"   → f(n) dominates → T(n) = {complexity}")

    # Space complexity
    space_complexity = "Θ(log n) (recursion depth)"
    steps.append(f"<b>Step 3:</b> Space Complexity = {space_complexity}")

    # -------- Graph --------
    n_values = np.linspace(2, 500, 200)
    f_values = [(n**k) * (math.log(n)**p if p > 0 else 1) for n in n_values]
    critical_values = [n**log_val for n in n_values]

    if case == 1:
        t_values = critical_values
    elif case == 2:
        t_values = [(n**k) * (math.log(n)**(p+1)) for n in n_values]
    else:
        t_values = [n**k for n in n_values]

    plt.figure(figsize=(8,6))
    plt.plot(n_values, f_values, label=f"f(n) = n^{k} · log^{p}(n)")
    plt.plot(n_values, critical_values, label=f"n^log_b(a) = n^{log_val:.2f}")
    plt.plot(n_values, t_values, label=f"T(n) ≈ {complexity}", linestyle="--", linewidth=2)

    plt.title("Master’s Theorem Growth Comparison")
    plt.xlabel("n")
    plt.ylabel("Function Value")
    plt.legend()
    plt.grid(True)

    plot_path = os.path.join(PLOT_FOLDER, "plot.png")
    plt.savefig(plot_path)
    plt.close()

    return steps, complexity, space_complexity, "plot.png"

@app.route("/", methods=["GET", "POST"])
def index():
    steps = None
    time_complexity = None
    space_complexity = None
    plot_filename = None

    if request.method == "POST":
        try:
            a = int(request.form["a"])
            b = int(request.form["b"])
            k = int(request.form["k"])
            p = int(request.form["p"])

            steps, time_complexity, space_complexity, plot_filename = master_theorem(a, b, k, p)
        except Exception as e:
            steps = [f"❌ Error: {e}"]
            time_complexity = "N/A"
            space_complexity = "N/A"

    return render_template(
        "index.html",
        steps=steps,
        time_complexity=time_complexity,
        space_complexity=space_complexity,
        plot_filename=plot_filename
    )

if __name__ == "__main__":
    app.run(debug=True)
