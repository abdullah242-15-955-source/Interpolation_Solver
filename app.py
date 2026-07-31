import streamlit as st
import pandas as pd
import math

st.set_page_config(
    page_title="Interpolation Solver",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Equal Interval Interpolation Solver")

st.markdown("""
Enter equally spaced X values and corresponding Y values.
Supports Newton Forward and Newton Backward Interpolation.
""")

st.divider()

# -------------------------
# INPUTS
# -------------------------

col1, col2 = st.columns(2)

with col1:
    x_input = st.text_input(
        "X Values (comma separated)",
        placeholder="Example: 0,1,2,3"
    )

with col2:
    y_input = st.text_input(
        "Y Values (comma separated)",
        placeholder="Example: 1,3,7,13"
    )

point_input = st.text_input(
    "Interpolation Point",
    placeholder="Example: 1.5"
)

method = st.selectbox(
    "Method",
    ["Newton Forward", "Newton Backward"]
)

# -------------------------
# CALCULATE
# -------------------------

if st.button("Calculate"):

    # -------------------------
    # Input Validation
    # -------------------------
    try:
        point = float(point_input)
    except:
        st.error("Invalid interpolation point.")
        st.stop()

    try:
        x = [float(i.strip()) for i in x_input.split(",") if i.strip()]
        y = [float(i.strip()) for i in y_input.split(",") if i.strip()]
    except:
        st.error("Invalid X or Y values.")
        st.stop()

    if len(x) != len(y):
        st.error("Number of X and Y values must be equal.")
        st.stop()

    if len(x) < 2:
        st.error("At least 2 points are required.")
        st.stop()

    # -------------------------
    # Equal Interval Check
    # -------------------------
    h = x[1] - x[0]

    for i in range(len(x) - 1):
        if abs((x[i+1] - x[i]) - h) > 1e-6:
            st.error("X values are not equally spaced.")
            st.stop()

    # -------------------------
    # FULL DIFFERENCE TABLE
    # -------------------------
    diff_table = [y]

    while len(diff_table[-1]) > 1:
        prev = diff_table[-1]
        new_diff = []
        for i in range(len(prev) - 1):
            new_diff.append(prev[i+1] - prev[i])
        diff_table.append(new_diff)

    # -------------------------
    # DISPLAY DIFFERENCE TABLE
    # -------------------------
    table_data = {"x": x, "y": y}
    for order in range(1, len(diff_table)):
        column = [None] * len(y)
        for i in range(len(diff_table[order])):
            column[i] = diff_table[order][i]
        table_data[f"Δ^{order}"] = column

    df = pd.DataFrame(table_data)
    st.subheader("📋 Full Difference Table")
    st.dataframe(df, use_container_width=True)

    # -------------------------
    # METHOD LOGIC (Forward vs Backward)
    # -------------------------
    if method == "Newton Forward":
        u = (point - x[0]) / h
        result = y[0]
        product_term = 1

        for order in range(1, len(diff_table)):
            product_term *= (u - (order - 1))
            result += (product_term * diff_table[order][0] / math.factorial(order))

        st.subheader("📖 Formula")
        st.latex(r"P(x)=y_0+u\Delta y_0+\frac{u(u-1)}{2!}\Delta^2y_0+\frac{u(u-1)(u-2)}{3!}\Delta^3y_0+\cdots")

    else:
        u = (point - x[-1]) / h
        result = y[-1]
        product_term = 1

        for order in range(1, len(diff_table)):
            product_term *= (u + (order - 1))
            result += (product_term * diff_table[order][-1] / math.factorial(order))

        st.subheader("📖 Formula")
        st.latex(r"P(x)=y_n+u\nabla y_n+\frac{u(u+1)}{2!}\nabla^2y_n+\frac{u(u+1)(u+2)}{3!}\nabla^3y_n+\cdots")

    # -------------------------
    # VALUES USED
    # -------------------------
    st.subheader("📌 Values Used")
    if method == "Newton Forward":
        st.latex(rf"x_0={x[0]},\quad y_0={y[0]},\quad x={point}")
    else:
        st.latex(rf"x_n={x[-1]},\quad y_n={y[-1]},\quad x={point}")

    # -------------------------
    # STEP 1 : CALCULATE h
    # -------------------------
    st.subheader("Step 1: Calculate h")
    st.latex(rf"h=x_1-x_0={x[1]}-{x[0]}={h}")

    # -------------------------
    # STEP 2 : CALCULATE u
    # -------------------------
    st.subheader("Step 2: Calculate u")
    if method == "Newton Forward":
        st.latex(rf"u=\frac{{x-x_0}}{{h}}=\frac{{{point}-{x[0]}}}{{{h}}}={round(u,4)}")
    else:
        st.latex(rf"u=\frac{{x-x_n}}{{h}}=\frac{{{point}-{x[-1]}}}{{{h}}}={round(u,4)}")

    # -------------------------
    # STEP 3 : CALCULATE P(x)
    # -------------------------
    st.subheader("Step 3: Calculate P(x)")

    if method == "Newton Forward":
        equation = f"P({point})={y[0]}"
        for order in range(1, len(diff_table)):
            numerator = ""
            for j in range(order):
                if j == 0:
                    numerator += f"({round(u,4)})"
                else:
                    numerator += f"({round(u-j,4)})"
            equation += rf"+\frac{{{numerator}}}{{{math.factorial(order)}}}({diff_table[order][0]})"
    else:
        equation = f"P({point})={y[-1]}"
        for order in range(1, len(diff_table)):
            numerator = ""
            for j in range(order):
                if j == 0:
                    numerator += f"({round(u,4)})"
                else:
                    numerator += f"({round(u+j,4)})"
            equation += rf"+\frac{{{numerator}}}{{{math.factorial(order)}}}({diff_table[order][-1]})"

    equation += rf"={round(result,6)}"
    st.latex(equation)

    # -------------------------
    # FINAL RESULT
    # -------------------------
    st.subheader("🎯 Final Result")
    st.metric(
        label=f"Interpolated Value at x = {point}",
        value=round(result, 6)
    )