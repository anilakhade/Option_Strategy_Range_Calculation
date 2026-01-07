positions = []
spot_rate = 0

def build_price_range(spot, pct=0.30):
    low = int(spot * (1 - pct))
    high = int(spot * (1 + pct))
    return list(range(low, high + 1))

def payoff_at_price(S, positions):
    total_payoff = 0

    for leg in positions:
        K = leg["Strike"]
        qty = leg["Net_Qty"]
        premium = leg["Net_Rate"]

        if leg["Opt_Type"] == "CE":
            intrinsic = max(S - K, 0)
        else:  # PE
            intrinsic = max(K - S, 0)

        mtm = (intrinsic - premium) * qty
        total_payoff += mtm

    return total_payoff

def build_payoff_curve(spot, positions):
    prices = build_price_range(spot)
    payoff_curve = {}

    for S in prices:
        payoff_curve[S] = payoff_at_price(S, positions)

    return payoff_curve

def find_breakevens(payoff_curve):
    prices = list(payoff_curve.keys())
    payoffs = list(payoff_curve.values())

    breakevens = []

    for i in range(1, len(prices)):
        if payoffs[i - 1] * payoffs[i] <= 0:
            be = (prices[i - 1] + prices[i]) / 2
            breakevens.append(be)

    return breakevens

payoff_curve = build_payoff_curve(spot_rate, positions)
breakevens = find_breakevens(payoff_curve)

def parse_positions_from_text(raw_text):
    positions = []

    lines = raw_text.strip().split("\n")

    for line in lines:
        strike, opt_type, qty, rate = line.split("\t")

        positions.append({
            "Strike": float(strike),
            "Opt_Type": opt_type.strip().upper(),
            "Net_Qty": int(qty),
            "Net_Rate": float(rate)
        })

    return positions

def breakevens_from_excel_text(raw_text, spot):
    positions = parse_positions_from_text(raw_text)
    payoff_curve = build_payoff_curve(spot, positions)
    bes = find_breakevens(payoff_curve)
    return bes

import ipywidgets as widgets
from IPython.display import display, clear_output

# ---------- UI ----------

positions_box = widgets.Textarea(
    description="Positions",
    placeholder="Paste Excel block here (TAB separated)\n\nStrike\tOpt_Type\tNet_Qty\tNet_Rate",
    layout=widgets.Layout(width="95%", height="250px")
)

spot_box = widgets.FloatText(
    description="Spot",
    value=None
)

run_btn = widgets.Button(
    description="Calculate Breakevens",
    button_style="success"
)

output = widgets.Output()


def on_run_clicked(b):
    with output:
        clear_output()

        if not positions_box.value.strip():
            print("Paste positions first")
            return

        if spot_box.value is None or spot_box.value <= 0:
            print("Enter valid spot price")
            return

        try:
            bes = breakevens_from_excel_text(
                positions_box.value,
                spot_box.value
            )

            if not bes:
                print("No breakeven found in range")
                return

            print("Breakevens:")
            for be in bes:
                pct = (be / spot_box.value - 1) * 100
                print(f"  {round(be)} ({pct:.2f}%)")

        except Exception as e:
            print("Error:", e)

run_btn.on_click(on_run_clicked)
display(positions_box, spot_box, run_btn, output)

