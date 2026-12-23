"""Online retail sales analysis: clean the data, answer three questions, draw a dashboard.

Run:  python sales_analysis.py
Needs: pandas, matplotlib
"""
import matplotlib
matplotlib.use("Agg")  # draw straight to a file, no window needed
import matplotlib.pyplot as plt
import pandas as pd

URL = ("https://raw.githubusercontent.com/databricks/Spark-The-Definitive-Guide/"
       "master/data/retail-data/all/online-retail-dataset.csv")

# STEP 1: load. Invoice and product codes contain letters, so read them as text.
raw = pd.read_csv(URL, encoding="latin-1", dtype={"InvoiceNo": str, "StockCode": str})
raw["InvoiceDate"] = pd.to_datetime(raw["InvoiceDate"], format="%m/%d/%Y %H:%M")
print("Raw rows:", len(raw))

# STEP 2: remove exact duplicate rows.
df = raw.drop_duplicates()
print("After duplicates:", len(df))

# STEP 3: separate real sales from cancellations (invoice starts with C).
is_cancel = df["InvoiceNo"].str.startswith("C")
sales = df[~is_cancel & (df["Quantity"] > 0) & (df["UnitPrice"] > 0)].copy()
cancels = df[is_cancel].copy()
print("Valid sales:", len(sales))

# STEP 4: keep products only. Real product codes start with 5 digits;
# POST, M, BANK CHARGES and so on are fees, not things the shop sells.
sales = sales[sales["StockCode"].str.match(r"\d{5}")].copy()
print("Product sales:", len(sales))

# STEP 5: remove sales that were later cancelled in full
# (same customer, product, quantity and price).
# shortcut: partial returns are not subtracted, add that if you need net revenue.
keys = ["CustomerID", "StockCode", "Quantity", "UnitPrice"]
cancels["Quantity"] = -cancels["Quantity"]
cancels = cancels.dropna(subset=["CustomerID"])
for t in (sales, cancels):
    t.sort_values("InvoiceDate", inplace=True)
    t["n"] = t.groupby(keys).cumcount()  # so one cancellation removes only one sale
matched = sales.reset_index().merge(cancels[keys + ["n", "InvoiceDate"]],
                                    on=keys + ["n"], suffixes=("", "_cancel"))
matched = matched[matched["InvoiceDate_cancel"] >= matched["InvoiceDate"]]
sales = sales.drop(matched["index"])
print("Removed as cancelled:", len(matched))

# STEP 6: revenue for every row.
sales["Revenue"] = sales["Quantity"] * sales["UnitPrice"]

# STEP 7: the three questions.
monthly = sales.groupby(sales["InvoiceDate"].dt.to_period("M"))["Revenue"].sum()
# Group by code, not name, because one product can have slightly different spellings.
products = (sales.groupby("StockCode")
            .agg(name=("Description", "first"), Revenue=("Revenue", "sum"))
            .nlargest(10, "Revenue"))
countries = sales.groupby("Country")["Revenue"].sum().sort_values(ascending=False)
total = sales["Revenue"].sum()
uk_share = countries["United Kingdom"] / total
orders = sales["InvoiceNo"].nunique()

# Self-check: the breakdowns must add back to the total, and no bad rows remain.
assert abs(monthly.sum() - total) < 0.01
assert abs(countries.sum() - total) < 0.01
assert (sales["Revenue"] > 0).all()

print(f"\nRevenue £{total:,.0f} | Orders {orders:,} | UK share {uk_share:.1%}")
print("\nMonthly\n", monthly.round(0).to_string())
print("\nTop products\n", products.round(0).to_string())
print("\nTop countries outside UK\n", countries.drop("United Kingdom").head(8).round(0).to_string())

# STEP 8: the dashboard.
MAIN, MUTED = "#1f4e5f", "#b9c4c8"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
fig = plt.figure(figsize=(16, 10), facecolor="white")
grid = fig.add_gridspec(2, 2, top=0.83, bottom=0.07, left=0.2, right=0.96, hspace=0.35, wspace=0.55)
fig.text(0.03, 0.95, "UK online gift retailer, Dec 2010 to 9 Dec 2011", fontsize=20, weight="bold")
fig.text(0.03, 0.90, f"Product revenue £{total/1e6:.2f}M    Orders {orders:,}    "
         f"UK share {uk_share:.0%}", fontsize=14)

ax = fig.add_axes([0.06, 0.52, 0.9, 0.31])  # top chart spans the full width
labels = [m.strftime("%b %y") for m in monthly.index]
labels[-1] += "\n(9 days)"
colors = [MAIN] * len(monthly)
colors[-1] = MUTED  # incomplete month, do not compare it with the others
ax.bar(labels, monthly / 1000, color=colors)
ax.set_title("Monthly revenue (£ thousand)", loc="left")

ax = fig.add_subplot(grid[1, 0])
ax.barh(products["name"].str.title()[::-1], products["Revenue"][::-1] / 1000, color=MAIN)
ax.set_title("Top 10 products (£ thousand)", loc="left")

ax = fig.add_subplot(grid[1, 1])
abroad = countries.drop("United Kingdom").head(8)[::-1]
ax.barh(abroad.index, abroad / 1000, color=MAIN)
ax.set_title("Top countries outside the UK (£ thousand)", loc="left")

fig.text(0.96, 0.015, "Data: UCI Online Retail (CC BY 4.0)", ha="right", color="grey", fontsize=9)
fig.savefig("dashboard.png", dpi=120)
