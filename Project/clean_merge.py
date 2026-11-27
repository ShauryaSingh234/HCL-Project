import csv
from collections import defaultdict
import pandas as pd

products = pd.read_csv("data/products.csv")
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
returns = pd.read_csv("data/returns.csv", parse_dates=["return_date"])

report = []
report.append(f"Orders loaded: {len(orders)}")
report.append(f"Returns loaded: {len(returns)}")
report.append(f"Duplicate order rows: {orders.duplicated('order_id').sum()}")
report.append(f"Duplicate return rows: {returns.duplicated('return_id').sum()}")
report.append(f"Null values in orders: {int(orders.isna().sum().sum())}")
report.append(f"Null values in returns: {int(returns.isna().sum().sum())}")

orders = orders.drop_duplicates("order_id").dropna()
returns = returns.drop_duplicates("return_id").dropna()
returns["reason"] = returns["reason"].str.strip().str.title()

merged = returns.merge(orders[["order_id", "product_id", "quantity", "order_date"]],
                       on=["order_id", "product_id"], how="left")

orphans = merged[merged["quantity"].isna()][["return_id", "order_id", "product_id", "return_date", "return_qty", "reason"]]
valid = merged[merged["quantity"].notna()].copy()
report.append(f"Orphan returns (no matching order): {len(orphans)}")

early = valid[valid["return_date"] < valid["order_date"]]
report.append(f"Returns dated before order date: {len(early)}")
valid = valid[valid["return_date"] >= valid["order_date"]]

valid = valid.sort_values(["order_id", "product_id", "return_date", "return_id"])
valid["prev"] = valid.groupby(["order_id", "product_id"])["return_qty"].cumsum() - valid["return_qty"]
valid["allowed"] = (valid["quantity"] - valid["prev"]).clip(lower=0).combine(valid["return_qty"], min)
repeat_lines = valid.groupby(["order_id", "product_id"]).size()
report.append(f"Order lines returned more than once: {(repeat_lines > 1).sum()}")
report.append(f"Partial returns (return qty < order qty): {(valid['return_qty'] < valid['quantity']).sum()}")
excess = valid[valid["allowed"] < valid["return_qty"]]
report.append(f"Return rows exceeding ordered quantity (capped): {len(excess)}")
valid["return_qty"] = valid["allowed"].astype(int)
valid = valid[valid["return_qty"] > 0]
clean_returns = valid[["return_id", "order_id", "product_id", "return_date", "return_qty", "reason"]]
report.append(f"Clean return rows kept: {len(clean_returns)}")

sold = orders.groupby("product_id")["quantity"].sum().rename("units_sold")
ret = clean_returns.groupby("product_id")["return_qty"].sum().rename("units_returned")
by_product = products.join(sold, on="product_id").join(ret, on="product_id").fillna({"units_returned": 0})
by_product["units_returned"] = by_product["units_returned"].astype(int)
by_product["return_rate_pct"] = (100 * by_product["units_returned"] / by_product["units_sold"]).round(2)
by_category = by_product.groupby("category")[["units_sold", "units_returned"]].sum().reset_index()
by_category["return_rate_pct"] = (100 * by_category["units_returned"] / by_category["units_sold"]).round(2)
top_reasons = clean_returns.groupby("reason")["return_qty"].sum().sort_values(ascending=False).head(5).reset_index()
top_reasons.columns = ["reason", "units_returned"]
overall = round(100 * by_product["units_returned"].sum() / by_product["units_sold"].sum(), 2)
report.append(f"Overall return rate: {overall}%")

sold_manual = defaultdict(int)
with open("data/orders.csv") as f:
    for row in csv.DictReader(f):
        sold_manual[int(row["product_id"])] += int(row["quantity"])
ret_manual = defaultdict(int)
for row in clean_returns.itertuples():
    ret_manual[row.product_id] += row.return_qty
check = []
for pid in [1, 6, 8, 11, 16]:
    rate = round(100 * ret_manual[pid] / sold_manual[pid], 2)
    pandas_rate = by_product.loc[by_product.product_id == pid, "return_rate_pct"].iloc[0]
    check.append([pid, sold_manual[pid], ret_manual[pid], rate, pandas_rate, "PASS" if rate == pandas_rate else "FAIL"])
check = pd.DataFrame(check, columns=["product_id", "units_sold", "units_returned", "manual_rate_pct", "pandas_rate_pct", "result"])

fact = clean_returns.merge(orders[["order_id", "order_date", "customer_id", "unit_price"]], on="order_id")
fact = fact.merge(products, on="product_id")
fact["refund_amount"] = fact["return_qty"] * fact["unit_price"]

orders.to_csv("output/orders_clean.csv", index=False)
clean_returns.to_csv("output/returns_clean.csv", index=False)
orphans.to_csv("output/orphan_returns.csv", index=False)
fact.to_csv("output/returns_fact.csv", index=False)
by_product.to_csv("output/return_rate_by_product.csv", index=False)
by_category.to_csv("output/return_rate_by_category.csv", index=False)
top_reasons.to_csv("output/top_5_reasons.csv", index=False)
check.to_csv("output/manual_verification.csv", index=False)
with open("output/data_quality_report.txt", "w") as f:
    f.write("\n".join(report))

def q(v):
    return "'" + str(v).replace("'", "''") + "'"

def d(v):
    return f"DATE '{pd.Timestamp(v).strftime('%Y-%m-%d')}'"

with open("output/insert_data.sql", "w") as f:
    for r in products.itertuples():
        f.write(f"INSERT INTO products VALUES ({r.product_id}, {q(r.product_name)}, {q(r.category)});\n")
    for r in orders.itertuples():
        f.write(f"INSERT INTO orders VALUES ({r.order_id}, {d(r.order_date)}, {r.customer_id}, {r.product_id}, {r.quantity}, {r.unit_price});\n")
    for r in clean_returns.itertuples():
        f.write(f"INSERT INTO returns VALUES ({r.return_id}, {r.order_id}, {r.product_id}, {d(r.return_date)}, {r.return_qty}, {q(r.reason)});\n")
    for r in orphans.itertuples():
        f.write(f"INSERT INTO orphan_returns VALUES ({r.return_id}, {r.order_id}, {r.product_id}, {d(r.return_date)}, {r.return_qty}, {q(r.reason)});\n")
    f.write("COMMIT;\n")

print("\n".join(report))
print(by_category.to_string(index=False))
print(top_reasons.to_string(index=False))
print(check.to_string(index=False))
print(by_product.sort_values("return_rate_pct", ascending=False).head(5).to_string(index=False))
