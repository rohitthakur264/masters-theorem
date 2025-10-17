from flask import Flask, render_template, request
import numpy as np
import matplotlib.pyplot as plt
import math
import sympy
import os
from datetime import datetime

app = Flask(__name__)
PLOT_FOLDER = "static/plots"
os.makedirs(PLOT_FOLDER, exist_ok=True)

def evaluate_f_n(f_n_str, n_values):
    try:
        n = sympy.Symbol('n')
        f_n_expr = sympy.sympify(f_n_str, locals={'log': sympy.log, 'math': math})
        evaluated_values = [float(f_n_expr.subs(n, val)) for val in n_values]
        return np.array(evaluated_values, dtype=float)
    except Exception as e:
        # Instead of returning two values, raise exception
        raise ValueError(f"Invalid f(n) function: {e}")
    
def generate_steps(a, b, f_n_str, n_values):
    steps = []
    try:
        f_n_values = evaluate_f_n(f_n_str, n_values)
    except ValueError as e:
        return [str(e)], "", "", "", None

    try:
        # Step 1: Recurrence
        steps.append(f"<b>Step 1:</b> Recurrence Relation: T(n) = {a} * T(n/{b}) + {f_n_str}")

        # Step 2: Compute log_b(a)
        log_b_a = math.log(a, b)
        steps.append(f"<b>Step 2:</b> Compute log_b(a): log_{b}({a}) = {log_b_a:.4f}")
        steps.append(f"<b>Step 3:</b> n^log_b(a) = n^{log_b_a:.4f}")

        n_log_b_a_values = n_values ** log_b_a

        # Step 4: Determine Master Theorem Case
        epsilon = 0.01
        is_case1 = np.all(f_n_values < n_log_b_a_values * (n_values ** -epsilon))
        is_case2 = np.allclose(f_n_values, n_log_b_a_values, atol=1e-5)
        is_case3 = np.all(f_n_values > n_log_b_a_values * (n_values ** epsilon))

        if is_case1:
            case = "Case 1: f(n) is smaller than n^log_b(a)"
            time_complexity = f"Θ(n^{log_b_a:.2f})"
            space_complexity = f"Θ(log n) (recursion depth)"
        elif is_case2:
            case = "Case 2: f(n) is asymptotically equal to n^log_b(a)"
            time_complexity = f"Θ(n^{log_b_a:.2f} * log n)"
            space_complexity = f"Θ(log n) (recursion depth)"
        elif is_case3:
            case = "Case 3: f(n) is larger than n^log_b(a)"
            time_complexity = f"Θ({f_n_str})"
            space_complexity = f"Θ(log n) (recursion depth)"
        else:
            case = "Master's Theorem does not apply directly."
            time_complexity = "Cannot determine directly"
            space_complexity = "Cannot determine directly"

        steps.append(f"<b>Step 4:</b> Compare f(n) with n^log_b(a) → {case}")
        steps.append(f"<b>Step 5:</b> Time Complexity: {time_complexity}")
        steps.append(f"<b>Step 6:</b> Space Complexity: {space_complexity}")

        return steps, case, time_complexity, space_complexity, f_n_values

    except Exception as e:
        return [f"Error computing steps: {e}"], "", "", "", None

@app.route("/", methods=["GET", "POST"])
def index():
    steps = []
    plot_file = None
    case = ""
    time_complexity = ""
    space_complexity = ""
    error_message = None

    if request.method == "POST":
        try:
            a_val = float(request.form["a"])
            b_val = float(request.form["b"])
            f_n_str = request.form["f_n"]

            if a_val <= 0 or b_val <= 1:
                error_message = "Error: 'a' must be > 0 and 'b' must be > 1."
                return render_template("index.html", error=error_message)

            n_values = np.linspace(1, 100, 400)

            # Generate steps and complexities
            steps, case, time_complexity, space_complexity, f_n_values = generate_steps(a_val, b_val, f_n_str, n_values)
            if f_n_values is None:
                error_message = steps[0]
                return render_template("index.html", error=error_message)

            # Generate Plot
            log_b_a = math.log(a_val, b_val)
            n_log_b_a_values = n_values ** log_b_a

            plt.figure(figsize=(8,6))
            plt.plot(n_values, n_log_b_a_values, label=f'$n^{{log_{{{b_val}}} {a_val}}}$', color='blue')
            plt.plot(n_values, f_n_values, label=f'f(n) = {f_n_str}', color='red')
            plt.title("Master's Theorem Visualization")
            plt.xlabel("n")
            plt.ylabel("Function Value")
            plt.legend()
            plt.grid(True)
            plt.ylim(bottom=0)

            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            plot_file = f"static/plots/plot_{timestamp}.png"
            plt.savefig(plot_file)
            plt.close()

        except ValueError as ve:
            error_message = f"Invalid input: {ve}"

    return render_template("index.html", steps=steps, plot_file=plot_file, case=case,
                           time_complexity=time_complexity, space_complexity=space_complexity,
                           error=error_message)

if __name__ == "__main__":
    app.run(debug=True)
