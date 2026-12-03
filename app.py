from collections import Counter, deque
import html
from itertools import combinations
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="E-Commerce Sales & Recommendation Dashboard",
    page_icon="🪵",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = Path(__file__).resolve().parent / "data"

RUSTIC_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=DM+Sans:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', Georgia, serif;
    color: #2D1E14;
}

.stApp {
    background-color: #FAF6EE;
}

section[data-testid="stSidebar"] {
    background-color: #F2E9DA;
    border-right: 1px solid #D9C8B0;
}

h1, h2, h3, .rustic-serif {
    font-family: 'Playfair Display', Georgia, serif !important;
    color: #2D1E14;
}

.block-container {
    padding-top: 3.6rem;
    padding-bottom: 2.5rem;
    max-width: 1200px;
}

.masthead {
    border-bottom: 2px solid #C9B293;
    padding-bottom: 12px;
    margin-bottom: 18px;
}
.masthead-kicker {
    font-size: 0.75rem;
    letter-spacing: 1.8px;
    text-transform: uppercase;
    color: #8B4513;
    font-weight: 700;
    margin-bottom: 4px;
}
.masthead-title {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: clamp(1.5rem, 2.4vw, 2.1rem);
    font-weight: 700;
    color: #2D1E14;
    margin: 0;
    line-height: 1.2;
}
.masthead-sub {
    color: #6B5544;
    font-size: 0.9rem;
    margin-top: 5px;
}

.kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
    gap: 12px;
    margin-bottom: 18px;
}
.kpi-box {
    background: #F4ECE0;
    border: 1px solid #D9C8B0;
    border-top: 3px solid #8B4513;
    border-radius: 8px;
    padding: 13px 15px;
}
.kpi-box.brass { border-top-color: #B8862D; }
.kpi-box.olive { border-top-color: #556B45; }
.kpi-box.clay  { border-top-color: #B35C37; }
.kpi-box.oak   { border-top-color: #6E472B; }
.kpi-label {
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    color: #6B5544;
    font-weight: 700;
}
.kpi-val {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 1.45rem;
    font-weight: 700;
    color: #2D1E14;
    margin: 5px 0 3px 0;
    white-space: nowrap;
}
.kpi-sub {
    font-size: 0.76rem;
    color: #7A6352;
}

.card {
    background: #F5EDE1;
    border: 1px solid #D9C8B0;
    border-radius: 8px;
    padding: 13px 15px;
    margin-bottom: 10px;
}
.tag {
    display: inline-block;
    background: #8B4513;
    color: #FFFDF8;
    font-size: 0.72rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 4px;
}
.tag.olive { background: #556B45; }
.tag.clay  { background: #A34A38; }
.tag.brass { background: #A67924; }

.list-row {
    background: #FFFDF9;
    border: 1px solid #DFD1BC;
    border-left: 4px solid #8B4513;
    border-radius: 6px;
    padding: 9px 12px;
    margin-bottom: 8px;
}
.list-row.queue {
    border-left-color: #B8862D;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background-color: #F2E9DA;
    padding: 5px;
    border-radius: 8px;
    border: 1px solid #D9C8B0;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 6px;
    padding: 7px 14px;
    font-weight: 600;
    font-size: 0.86rem;
    color: #5C4332;
}
.stTabs [aria-selected="true"] {
    background-color: #8B4513 !important;
    color: #FFFDF8 !important;
}
</style>
"""
st.markdown(RUSTIC_CSS, unsafe_allow_html=True)


class Stack:
    def __init__(self):
        self.items = []

    def push(self, item):
        if item in self.items:
            self.items.remove(item)
        self.items.append(item)

    def pop(self):
        if len(self.items) == 0:
            return None
        return self.items.pop()

    def view(self):
        return list(reversed(self.items))


class Queue:
    def __init__(self):
        self.items = deque()

    def enqueue(self, item):
        self.items.append(item)

    def dequeue(self):
        if len(self.items) == 0:
            return None
        return self.items.popleft()

    def size(self):
        return len(self.items)

    def view(self):
        return list(self.items)


def binary_search(sorted_ids, target_id):
    target_id = target_id.strip().upper()
    low = 0
    high = len(sorted_ids) - 1
    while low <= high:
        mid = (low + high) // 2
        if sorted_ids[mid] == target_id:
            return mid
        elif sorted_ids[mid] < target_id:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def quick_sort(items):
    if len(items) <= 1:
        return items
    pivot = items[len(items) // 2]["revenue"]
    left = [x for x in items if x["revenue"] > pivot]
    middle = [x for x in items if x["revenue"] == pivot]
    right = [x for x in items if x["revenue"] < pivot]
    return quick_sort(left) + middle + quick_sort(right)


def format_inr(value):
    if value >= 1e7:
        return f"₹{value / 1e7:.2f} Cr"
    if value >= 1e5:
        return f"₹{value / 1e5:.1f} L"
    if value >= 1e3:
        return f"₹{value / 1e3:.1f}k"
    return f"₹{value:,.0f}"


@st.cache_data
def load_data():
    products = pd.read_csv(DATA_DIR / "products.csv")
    sales = pd.read_csv(DATA_DIR / "sales.csv")
    sales["order_date"] = pd.to_datetime(sales["order_date"], errors="coerce")
    return products, sales


@st.cache_data
def compute_completed_insights():
    _, sales_raw = load_data()
    valid_sales = sales_raw.dropna(subset=["order_date", "order_id", "product_id"])
    valid_sales = valid_sales[(valid_sales["quantity"] > 0) & (valid_sales["sales_price"] >= 0)]
    completed = valid_sales[valid_sales["order_status"] == "Completed"]

    pair_counts = Counter()
    for _, group in completed.groupby("order_id")["product_id"]:
        unique_items = sorted(set(group))
        if len(unique_items) > 1:
            pair_counts.update(combinations(unique_items, 2))

    all_prod_agg = (
        completed.groupby("product_id", as_index=False)
        .agg(units_sold=("quantity", "sum"), revenue=("total_amount", "sum"))
    )
    return dict(pair_counts), all_prod_agg


def build_pending_queue(sales_df):
    q = Queue()
    pending_rows = sales_df[sales_df["order_status"] == "Pending"].sort_values(["order_date", "order_id"])
    if pending_rows.empty:
        return q

    pending_orders = (
        pending_rows.groupby("order_id", sort=False, as_index=False)
        .agg(
            order_date=("order_date", "min"),
            customer_id=("customer_id", "first"),
            product_id=("product_id", "first"),
            product_name=("product_name", "first"),
            item_count=("product_id", "count"),
            total_amount=("total_amount", "sum"),
        )
        .sort_values(["order_date", "order_id"])
    )
    for _, row in pending_orders.iterrows():
        item_count = int(row["item_count"])
        summary_name = row["product_name"]
        if item_count > 1:
            summary_name = f"{summary_name} (+{item_count - 1} more)"
        q.enqueue({
            "order_id": row["order_id"],
            "order_date": row["order_date"].strftime("%Y-%m-%d"),
            "customer_id": row["customer_id"],
            "product_id": row["product_id"],
            "product_name": summary_name,
            "items": item_count,
            "total_amount": round(float(row["total_amount"]), 2),
        })
    return q


def pop_last_viewed():
    popped = st.session_state.recent_stack.pop()
    if popped:
        st.session_state.pop_feedback = ("toast", f"Popped {popped} from Recently Viewed stack.")
    else:
        st.session_state.pop_feedback = ("info", "Stack is empty.")


def process_next_pending_order():
    processed = st.session_state.pending_queue.dequeue()
    if processed:
        st.session_state.processed_orders.insert(0, processed)
        st.session_state.queue_feedback = (
            "success",
            f"Processed order {processed['order_id']} ({processed['product_name']}).",
        )
    else:
        st.session_state.queue_feedback = ("info", "Pending order queue is empty.")


def style_chart(ax, fig):
    fig.patch.set_facecolor("#FAF6EE")
    ax.set_facecolor("#FAF6EE")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#DFD0BC")
    ax.spines["bottom"].set_color("#DFD0BC")
    ax.tick_params(colors="#6D5645", labelsize=8.5)
    ax.yaxis.label.set_color("#2D1E14")
    ax.xaxis.label.set_color("#2D1E14")
    ax.title.set_color("#2D1E14")


products_raw, sales_raw = load_data()

if len(sales_raw) < 500:
    st.error(f"Dataset has only {len(sales_raw)} transactions. Minimum 500 required.")
    st.stop()

products_df = products_raw.drop_duplicates(subset=["product_id"]).reset_index(drop=True)
sales_df = sales_raw.dropna(subset=["order_date", "order_id", "product_id"]).copy()
sales_df = sales_df[(sales_df["quantity"] > 0) & (sales_df["sales_price"] >= 0)].copy()

cancelled_count = int((sales_df["order_status"] == "Cancelled").sum())
pending_count = int((sales_df["order_status"] == "Pending").sum())
excluded_count = cancelled_count + pending_count

if "recent_stack" not in st.session_state:
    st.session_state.recent_stack = Stack()

if "pending_queue" not in st.session_state:
    st.session_state.pending_queue = build_pending_queue(sales_df)

if "processed_orders" not in st.session_state:
    st.session_state.processed_orders = []

if "pop_feedback" not in st.session_state:
    st.session_state.pop_feedback = None

if "queue_feedback" not in st.session_state:
    st.session_state.queue_feedback = None

with st.sidebar:
    st.markdown("### Mercantile Filters")
    st.divider()

    min_date = sales_df["order_date"].min().date()
    max_date = sales_df["order_date"].max().date()
    date_range = st.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="date_range",
    )

    categories = sorted(products_df["category"].unique().tolist())
    selected_categories = st.multiselect(
        "Category",
        options=categories,
        default=categories,
        key="selected_categories",
    )

    available_products = products_df[products_df["category"].isin(selected_categories)].sort_values("product_id")
    product_names_map = dict(zip(available_products["product_id"], available_products["product_name"]))
    selected_products = st.multiselect(
        "Product (optional)",
        options=available_products["product_id"].tolist(),
        format_func=lambda pid: f"{pid} - {product_names_map[pid]}",
        key="selected_products",
    )

    st.divider()
    st.caption(
        f"Total valid rows: **{len(sales_df):,}**  \n"
        f"Unique products: **{len(products_df)}**  \n"
        f"Excluded from revenue: **{excluded_count:,}**  \n"
        f"(Cancelled: {cancelled_count:,} | Pending: {pending_count:,})"
    )

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = sorted([pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])])
elif isinstance(date_range, (tuple, list)) and len(date_range) == 1:
    start_date = end_date = pd.to_datetime(date_range[0])
elif date_range is not None and not isinstance(date_range, (tuple, list)):
    start_date = end_date = pd.to_datetime(date_range)
else:
    start_date, end_date = pd.to_datetime(min_date), pd.to_datetime(max_date)

end_date_exclusive = end_date + pd.Timedelta(days=1)

filter_mask = (
    (sales_df["order_date"] >= start_date)
    & (sales_df["order_date"] < end_date_exclusive)
    & (sales_df["category"].isin(selected_categories))
)
if selected_products:
    filter_mask = filter_mask & (sales_df["product_id"].isin(selected_products))

filtered_all = sales_df[filter_mask]
filtered_completed = filtered_all[filtered_all["order_status"] == "Completed"].copy()

filtered_cancelled = int((filtered_all["order_status"] == "Cancelled").sum())
filtered_pending = int((filtered_all["order_status"] == "Pending").sum())
filtered_excluded = filtered_cancelled + filtered_pending

completed_txns = len(filtered_completed)
if completed_txns > 0:
    total_units = int(np.sum(filtered_completed["quantity"].to_numpy()))
    total_revenue = float(np.sum(filtered_completed["total_amount"].to_numpy()))
    order_sums = filtered_completed.groupby("order_id")["total_amount"].sum().to_numpy()
    avg_order_value = float(np.mean(order_sums))
else:
    total_units = 0
    total_revenue = 0.0
    avg_order_value = 0.0

if completed_txns > 0:
    monthly_raw = (
        filtered_completed.assign(month=filtered_completed["order_date"].dt.to_period("M"))
        .groupby("month")["total_amount"]
        .sum()
        .sort_index()
    )
    full_months = pd.period_range(monthly_raw.index.min(), monthly_raw.index.max(), freq="M")
    monthly_df = monthly_raw.reindex(full_months, fill_value=0.0).rename_axis("month").reset_index()
    monthly_df["month_label"] = monthly_df["month"].dt.strftime("%b %y")
    monthly_rev = monthly_df["total_amount"].to_numpy(dtype=float)
    if len(monthly_rev) >= 2:
        prev_rev = monthly_rev[:-1]
        diffs = np.diff(monthly_rev)
        growth_arr = np.full_like(diffs, np.nan, dtype=float)
        np.divide(diffs * 100.0, prev_rev, out=growth_arr, where=prev_rev > 0)
        growth_df = pd.DataFrame({
            "month_label": monthly_df["month_label"].iloc[1:].tolist(),
            "growth_pct": growth_arr,
        })
        finite_growth = growth_arr[np.isfinite(growth_arr)]
        latest_growth = float(finite_growth[-1]) if len(finite_growth) > 0 else 0.0
    else:
        growth_df = pd.DataFrame(columns=["month_label", "growth_pct"])
        latest_growth = 0.0
else:
    monthly_df = pd.DataFrame(columns=["month_label", "total_amount"])
    growth_df = pd.DataFrame(columns=["month_label", "growth_pct"])
    latest_growth = 0.0

prod_agg = (
    filtered_completed.groupby("product_id", as_index=False)
    .agg(units_sold=("quantity", "sum"), revenue=("total_amount", "sum"))
)
scoped_products = products_df[products_df["category"].isin(selected_categories)].copy()
if selected_products:
    scoped_products = scoped_products[scoped_products["product_id"].isin(selected_products)]

prod_stats_df = scoped_products.merge(prod_agg, on="product_id", how="left")
prod_stats_df["units_sold"] = prod_stats_df["units_sold"].fillna(0).astype(int)
prod_stats_df["revenue"] = prod_stats_df["revenue"].fillna(0.0).round(2)

prod_records = prod_stats_df.to_dict(orient="records")
ranked_products = quick_sort(prod_records)
top_10_list = ranked_products[:10]
low_10_list = list(reversed(ranked_products[-10:])) if len(ranked_products) > 0 else []

top_10_df = pd.DataFrame(top_10_list)
low_10_df = pd.DataFrame(low_10_list)

cat_rev_df = (
    filtered_completed.groupby("category", as_index=False)["total_amount"]
    .sum()
    .sort_values("total_amount", ascending=False)
    .reset_index(drop=True)
)

inv_df = prod_stats_df[["product_id", "product_name", "category", "stock_quantity", "units_sold", "revenue"]].copy()
if len(inv_df) >= 4:
    u_75 = float(np.percentile(inv_df["units_sold"].to_numpy(), 75))
    u_25 = float(np.percentile(inv_df["units_sold"].to_numpy(), 25))
    s_25 = float(np.percentile(inv_df["stock_quantity"].to_numpy(), 25))
    s_75 = float(np.percentile(inv_df["stock_quantity"].to_numpy(), 75))
    restock_df = inv_df[(inv_df["units_sold"] >= u_75) & (inv_df["stock_quantity"] <= s_25)].sort_values("units_sold", ascending=False)
    overstock_df = inv_df[(inv_df["units_sold"] <= u_25) & (inv_df["stock_quantity"] >= s_75)].sort_values("stock_quantity", ascending=False)
else:
    restock_df = inv_df.iloc[0:0].copy()
    overstock_df = inv_df.iloc[0:0].copy()

fbt_dict, all_prod_agg = compute_completed_insights()

st.markdown(
    f"""
    <div class="masthead">
        <div class="masthead-kicker">Timber &amp; Loom Mercantile · Project 6</div>
        <h1 class="masthead-title">E-Commerce Sales Analysis &amp; Recommendations</h1>
        <div class="masthead-sub">
            Showing Completed orders only · Excluded {filtered_excluded:,} non-completed items in current view ({filtered_cancelled:,} Cancelled, {filtered_pending:,} Pending).
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

growth_sign = "+" if latest_growth >= 0 else ""
st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-box">
            <div class="kpi-label">Completed Transactions</div>
            <div class="kpi-val">{completed_txns:,}</div>
            <div class="kpi-sub">Cancelled &amp; Pending excluded</div>
        </div>
        <div class="kpi-box brass">
            <div class="kpi-label">Total Units Sold</div>
            <div class="kpi-val">{total_units:,}</div>
            <div class="kpi-sub">Completed items shipped</div>
        </div>
        <div class="kpi-box olive">
            <div class="kpi-label">Total Revenue</div>
            <div class="kpi-val">{format_inr(total_revenue)}</div>
            <div class="kpi-sub">₹{total_revenue:,.0f}</div>
        </div>
        <div class="kpi-box clay">
            <div class="kpi-label">Avg Order Value</div>
            <div class="kpi-val">₹{avg_order_value:,.2f}</div>
            <div class="kpi-sub">Mean per completed order</div>
        </div>
        <div class="kpi-box oak">
            <div class="kpi-label">Latest Monthly Growth</div>
            <div class="kpi-val">{growth_sign}{latest_growth:.1f}%</div>
            <div class="kpi-sub">Month-over-month (NumPy)</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Trends & Categories",
    "Top & Low Products",
    "Lookup & Recommendations",
    "Inventory & Queue",
    "Download Reports",
])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        fig_trend, ax_trend = plt.subplots(figsize=(6.8, 4.2), dpi=130)
        style_chart(ax_trend, fig_trend)
        if not monthly_df.empty:
            x = np.arange(len(monthly_df))
            y = monthly_df["total_amount"].to_numpy(dtype=float)
            ax_trend.plot(x, y, color="#8B4513", linewidth=2.2, marker="o", markersize=4, markerfacecolor="#C58F2B")
            ax_trend.fill_between(x, y, color="#D8B384", alpha=0.25)
            step = max(1, len(monthly_df) // 10)
            ticks = list(range(0, len(monthly_df), step))
            ax_trend.set_xticks(ticks)
            ax_trend.set_xticklabels([monthly_df["month_label"].iloc[i] for i in ticks], rotation=28, ha="right")
            ax_trend.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: format_inr(v)))
            ax_trend.grid(axis="y", linestyle="--", linewidth=0.7, color="#DFD0BC", alpha=0.8)
        else:
            ax_trend.text(0.5, 0.5, "No completed orders in current filter", ha="center", va="center", transform=ax_trend.transAxes, color="#6B5544")
        ax_trend.set_title("Monthly Sales Trend", fontsize=11.5, fontweight="bold", family="serif")
        ax_trend.set_ylabel("Revenue")
        fig_trend.tight_layout()
        st.pyplot(fig_trend, alt="Monthly completed sales revenue trend over the selected date range")
        plt.close(fig_trend)

    with c2:
        fig_growth, ax_growth = plt.subplots(figsize=(6.8, 4.2), dpi=130)
        style_chart(ax_growth, fig_growth)
        growth_plot = growth_df.dropna(subset=["growth_pct"]) if not growth_df.empty else growth_df
        if not growth_plot.empty:
            xg = np.arange(len(growth_plot))
            yg = growth_plot["growth_pct"].to_numpy(dtype=float)
            bar_colors = ["#556B45" if val >= 0 else "#A34A38" for val in yg]
            ax_growth.bar(xg, yg, color=bar_colors, edgecolor="#2D1E14", linewidth=0.4)
            ax_growth.axhline(0, color="#2D1E14", linewidth=0.8)
            step_g = max(1, len(growth_plot) // 10)
            ticks_g = list(range(0, len(growth_plot), step_g))
            ax_growth.set_xticks(ticks_g)
            ax_growth.set_xticklabels([growth_plot["month_label"].iloc[i] for i in ticks_g], rotation=28, ha="right")
            ax_growth.grid(axis="y", linestyle="--", linewidth=0.7, color="#DFD0BC", alpha=0.8)
        else:
            ax_growth.text(0.5, 0.5, "Need at least 2 active months for MoM growth", ha="center", va="center", transform=ax_growth.transAxes, color="#6B5544")
        ax_growth.set_title("Month-over-Month Growth (%)", fontsize=11.5, fontweight="bold", family="serif")
        ax_growth.set_ylabel("Growth %")
        fig_growth.tight_layout()
        st.pyplot(fig_growth, alt="Month-over-month percentage revenue growth across filtered months")
        plt.close(fig_growth)

    st.subheader("Category-Wise Revenue")
    c_chart, c_table = st.columns([1.25, 0.85])
    with c_chart:
        fig_cat, ax_cat = plt.subplots(figsize=(7.0, max(4.2, 0.27 * max(1, len(cat_rev_df)) + 1.0)), dpi=130)
        style_chart(ax_cat, fig_cat)
        if not cat_rev_df.empty:
            cat_plot = cat_rev_df.sort_values("total_amount", ascending=True)
            palette = ["#8B4513", "#B35C37", "#C58F2B", "#556B45", "#7C5A46", "#9E7B56"]
            colors = [palette[i % len(palette)] for i in range(len(cat_plot))]
            ax_cat.barh(cat_plot["category"], cat_plot["total_amount"], color=colors, edgecolor="#2D1E14", linewidth=0.5)
            ax_cat.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: format_inr(v)))
            ax_cat.grid(axis="x", linestyle="--", linewidth=0.7, color="#DFD0BC", alpha=0.8)
        else:
            ax_cat.text(0.5, 0.5, "No category revenue in current filter", ha="center", va="center", transform=ax_cat.transAxes, color="#6B5544")
        ax_cat.set_title("Category Revenue Breakdown", fontsize=11.5, fontweight="bold", family="serif")
        ax_cat.set_xlabel("Completed Revenue")
        fig_cat.tight_layout()
        st.pyplot(fig_cat, alt="Completed revenue breakdown across selected product categories")
        plt.close(fig_cat)

    with c_table:
        cat_display = cat_rev_df.copy()
        cat_display.columns = ["Category", "Total Revenue (₹)"]
        st.dataframe(
            cat_display,
            width="stretch",
            hide_index=True,
            alt="Completed revenue summary by product category",
        )

with tab2:
    st.subheader("Top 10 Selling Products (Ranked via Manual Quick Sort)")
    fig_top, ax_top = plt.subplots(figsize=(8.2, 4.3), dpi=130)
    style_chart(ax_top, fig_top)
    if top_10_list:
        items_rev = list(reversed(top_10_list))
        labels_top = [
            p["product_name"][:32] + "..." if len(p["product_name"]) > 32 else p["product_name"]
            for p in items_rev
        ]
        vals_top = [p["revenue"] for p in items_rev]
        colors_top = ["#556B45" if i >= len(items_rev) - 3 else "#A0522D" for i in range(len(items_rev))]
        bars = ax_top.barh(labels_top, vals_top, color=colors_top, edgecolor="#2D1E14", linewidth=0.5)
        max_v = max(vals_top) if vals_top else 1
        max_v = max(max_v, 1.0)
        for bar, val in zip(bars, vals_top):
            ax_top.text(val + max_v * 0.015, bar.get_y() + bar.get_height() / 2, format_inr(val), va="center", fontsize=8, fontweight="bold")
        ax_top.set_xlim(0, max_v * 1.2)
        ax_top.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: format_inr(v)))
        ax_top.grid(axis="x", linestyle="--", linewidth=0.7, color="#DFD0BC", alpha=0.8)
    else:
        ax_top.text(0.5, 0.5, "No products match the current filters", ha="center", va="center", transform=ax_top.transAxes, color="#6B5544")
    ax_top.set_title("Top 10 Products by Revenue", fontsize=11.5, fontweight="bold", family="serif")
    fig_top.tight_layout()
    st.pyplot(fig_top, alt="Top 10 products ranked by completed revenue in the current filter")
    plt.close(fig_top)

    st.markdown("#### Best-Performing Products (Top 10)")
    if not top_10_df.empty:
        show_top = top_10_df[["product_id", "product_name", "category", "units_sold", "revenue"]].copy()
        show_top.columns = ["ID", "Product", "Category", "Units", "Revenue (₹)"]
        st.dataframe(show_top, width="stretch", hide_index=True, alt="Top 10 best-performing products by revenue")
    else:
        st.info("No products match the current filters.")

    st.markdown("#### Low-Performing Products (Bottom 10)")
    if not low_10_df.empty:
        show_low = low_10_df[["product_id", "product_name", "category", "units_sold", "revenue"]].copy()
        show_low.columns = ["ID", "Product", "Category", "Units", "Revenue (₹)"]
        st.dataframe(show_low, width="stretch", hide_index=True, alt="Bottom 10 low-performing products by revenue")
    else:
        st.info("No products match the current filters.")

with tab3:
    lookup_col, stack_col = st.columns([1.3, 0.9])

    sorted_product_ids = sorted(products_df["product_id"].tolist())

    with lookup_col:
        st.subheader("Binary Search Product Lookup")
        with st.form("lookup_form"):
            c_in, c_btn = st.columns([3, 1], vertical_alignment="bottom")
            with c_in:
                search_id = st.text_input("Enter Product ID", value="PROD10246", key="lookup_product_id")
            with c_btn:
                search_submitted = st.form_submit_button("Lookup", width="stretch")

        if search_submitted:
            cleaned_id = search_id.strip()
            if not cleaned_id:
                st.warning("Please enter a Product ID to search.")
            else:
                idx = binary_search(sorted_product_ids, cleaned_id)
                if idx != -1:
                    found_id = sorted_product_ids[idx]
                    st.session_state.recent_stack.push(found_id)
                    st.success(f"Found {found_id} at sorted index {idx} and pushed onto Stack.")
                else:
                    st.warning(f"Product ID '{cleaned_id}' not found.")

        viewed_ids = st.session_state.recent_stack.view()
        if viewed_ids:
            active_pid = viewed_ids[0]
        elif top_10_list:
            active_pid = top_10_list[0]["product_id"]
        else:
            active_pid = products_df.iloc[0]["product_id"]

        active_row = products_df[products_df["product_id"] == active_pid].iloc[0]
        active_stats = prod_stats_df[prod_stats_df["product_id"] == active_pid]
        active_units = int(active_stats.iloc[0]["units_sold"]) if not active_stats.empty else 0
        active_rev = float(active_stats.iloc[0]["revenue"]) if not active_stats.empty else 0.0

        st.markdown(
            f"""
            <div class="card">
                <span class="tag">{html.escape(str(active_row['product_id']))}</span>
                <span class="tag brass" style="margin-left:6px;">{html.escape(str(active_row['category']))} · {html.escape(str(active_row['subcategory']))}</span>
                <h4 style="margin:8px 0 4px 0;">{html.escape(str(active_row['product_name']))}</h4>
                <div style="font-size:0.86rem; color:#6B5544;">
                    Brand: <strong>{html.escape(str(active_row['brand']))}</strong> · Price: <strong>₹{active_row['price']:,.0f}</strong> ·
                    Stock: <strong>{active_row['stock_quantity']:,}</strong> · Rating: <strong>{active_row['rating_average']}</strong> ({active_row['rating_count']})
                </div>
                <div style="font-size:0.86rem; margin-top:6px;">
                    Filtered Units Sold: <strong>{active_units:,}</strong> · Filtered Revenue: <strong>{format_inr(active_rev)}</strong>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(f"#### Recommended Products (Top Sellers in {active_row['category']})")
        cat_candidates = products_df[
            (products_df["category"] == active_row["category"])
            & (products_df["product_id"] != active_pid)
        ].merge(all_prod_agg, on="product_id", how="left")
        cat_candidates["revenue"] = cat_candidates["revenue"].fillna(0.0)
        cat_candidates["units_sold"] = cat_candidates["units_sold"].fillna(0).astype(int)
        cat_ranked = quick_sort(cat_candidates.to_dict(orient="records"))[:4]

        if cat_ranked:
            rec_cols = st.columns(2)
            for i, rec in enumerate(cat_ranked):
                with rec_cols[i % 2]:
                    st.markdown(
                        f"""
                        <div class="card">
                            <span class="tag olive">{html.escape(str(rec['product_id']))}</span>
                            <div style="font-weight:700; margin-top:6px;">{html.escape(str(rec['product_name']))}</div>
                            <div style="font-size:0.82rem; color:#6B5544;">
                                ₹{rec['price']:,.0f} · {rec['units_sold']:,} sold · {format_inr(rec['revenue'])}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        st.markdown(f"#### Frequently Bought Together with {active_pid}")
        partner_counts = []
        for (p1, p2), cnt in fbt_dict.items():
            if p1 == active_pid:
                partner_counts.append((p2, cnt))
            elif p2 == active_pid:
                partner_counts.append((p1, cnt))
        partner_counts = sorted(partner_counts, key=lambda x: x[1], reverse=True)[:5]

        if partner_counts:
            fbt_rows = []
            for pid, cnt in partner_counts:
                match = products_df[products_df["product_id"] == pid]
                if match.empty:
                    continue
                p_info = match.iloc[0]
                fbt_rows.append({
                    "ID": pid,
                    "Product": p_info["product_name"],
                    "Price (₹)": round(float(p_info["price"]), 2),
                    "Bought Together": cnt,
                })
            if fbt_rows:
                st.dataframe(
                    pd.DataFrame(fbt_rows),
                    width="stretch",
                    hide_index=True,
                    alt=f"Top co-purchased products frequently bought with {active_pid}",
                )
            else:
                st.info("No co-purchased pairs recorded for this product.")
        else:
            st.info("No co-purchased pairs recorded for this product.")

    with stack_col:
        st.subheader("Recently Viewed (Stack)")
        st.button("Pop Last Viewed", width="stretch", key="pop_last_viewed", on_click=pop_last_viewed)

        if st.session_state.pop_feedback is not None:
            fb_kind, fb_msg = st.session_state.pop_feedback
            st.session_state.pop_feedback = None
            if fb_kind == "toast":
                st.toast(fb_msg)
            else:
                st.info(fb_msg)

        stack_items = st.session_state.recent_stack.view()
        if not stack_items:
            st.info("Stack is empty. Use Binary Search to look up a product.")
        else:
            for idx, pid in enumerate(stack_items):
                row = products_df[products_df["product_id"] == pid].iloc[0]
                label = "TOP" if idx == 0 else f"#{idx + 1}"
                st.markdown(
                    f"""
                    <div class="list-row">
                        <div style="display:flex; justify-content:space-between; font-size:0.74rem; color:#8B4513; font-weight:700;">
                            <span>{html.escape(str(pid))} · {html.escape(str(row['category']))}</span>
                            <span>{label}</span>
                        </div>
                        <div style="font-weight:600; margin-top:2px;">{html.escape(str(row['product_name']))}</div>
                        <div style="font-size:0.8rem; color:#6B5544;">₹{row['price']:,.0f}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

with tab4:
    st.subheader("Inventory Alerts (NumPy Percentile)")
    if len(inv_df) < 4:
        st.info("Select at least 4 products in the sidebar to compute quartile inventory alerts.")
    st.markdown(f"#### Restock Needed ({len(restock_df)})")
    st.caption("Top 25% units sold & bottom 25% stock quantity")
    restock_show = restock_df[["product_id", "product_name", "category", "stock_quantity", "units_sold"]].copy()
    restock_show.columns = ["ID", "Product", "Category", "Stock", "Units Sold"]
    st.dataframe(restock_show, width="stretch", hide_index=True, alt="High-demand products with low stock needing restock")

    st.markdown(f"#### Overstocked ({len(overstock_df)})")
    st.caption("Bottom 25% units sold & top 25% stock quantity")
    overstock_show = overstock_df[["product_id", "product_name", "category", "stock_quantity", "units_sold"]].copy()
    overstock_show.columns = ["ID", "Product", "Category", "Stock", "Units Sold"]
    st.dataframe(overstock_show, width="stretch", hide_index=True, alt="Low-demand products with high stock levels")

    st.divider()
    q_col, proc_col = st.columns([1.2, 0.9])
    with q_col:
        st.subheader(f"Pending Orders Queue ({st.session_state.pending_queue.size():,} unique orders)")
        st.button(
            "Process next order",
            width="stretch",
            key="process_next_order",
            on_click=process_next_pending_order,
        )

        if st.session_state.queue_feedback is not None:
            q_kind, q_msg = st.session_state.queue_feedback
            st.session_state.queue_feedback = None
            if q_kind == "success":
                st.success(q_msg)
            else:
                st.info(q_msg)

        queue_items = st.session_state.pending_queue.view()
        if queue_items:
            st.caption("Showing next 8 orders at front of FIFO queue:")
            for idx, order in enumerate(queue_items[:8]):
                pos = "FRONT" if idx == 0 else f"#{idx + 1}"
                st.markdown(
                    f"""
                    <div class="list-row queue">
                        <div style="display:flex; justify-content:space-between; font-size:0.74rem; color:#8B4513; font-weight:700;">
                            <span>{html.escape(str(order['order_id']))} · {html.escape(str(order['order_date']))}</span>
                            <span>{pos}</span>
                        </div>
                        <div style="font-weight:600; margin-top:2px;">{html.escape(str(order['product_name']))}</div>
                        <div style="font-size:0.8rem; color:#6B5544;">{html.escape(str(order['customer_id']))} · {order['items']} item(s) · ₹{order['total_amount']:,.2f}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("All pending orders have been processed.")

    with proc_col:
        st.subheader("Recently Processed Orders")
        if st.session_state.processed_orders:
            proc_df = pd.DataFrame(st.session_state.processed_orders[:10])[
                ["order_id", "order_date", "customer_id", "items", "total_amount", "product_name"]
            ].copy()
            proc_df.columns = ["Order ID", "Date", "Customer", "Items", "Total (₹)", "Summary"]
            st.dataframe(proc_df, width="stretch", hide_index=True, alt="Recently processed pending orders")
        else:
            st.info("Click 'Process next order' to dequeue from the Pending Queue.")

with tab5:
    st.subheader("Download CSV Reports")
    st.caption("Export filtered datasets, rankings, and inventory alerts.")

    d1, d2, d3 = st.columns(3)
    with d1:
        st.download_button(
            "Filtered Sales CSV",
            data=filtered_completed.to_csv(index=False).encode("utf-8"),
            file_name="filtered_completed_sales.csv",
            mime="text/csv",
            width="stretch",
            key="dl_filtered_sales",
            disabled=filtered_completed.empty,
        )
        st.download_button(
            "Restock List CSV",
            data=restock_df.to_csv(index=False).encode("utf-8"),
            file_name="restock_needed.csv",
            mime="text/csv",
            width="stretch",
            key="dl_restock",
            disabled=restock_df.empty,
        )

    with d2:
        st.download_button(
            "Top 10 Products CSV",
            data=top_10_df.to_csv(index=False).encode("utf-8"),
            file_name="top_10_products.csv",
            mime="text/csv",
            width="stretch",
            key="dl_top_10",
            disabled=top_10_df.empty,
        )
        st.download_button(
            "Overstock List CSV",
            data=overstock_df.to_csv(index=False).encode("utf-8"),
            file_name="overstocked_products.csv",
            mime="text/csv",
            width="stretch",
            key="dl_overstock",
            disabled=overstock_df.empty,
        )

    with d3:
        st.download_button(
            "Low Performers CSV",
            data=low_10_df.to_csv(index=False).encode("utf-8"),
            file_name="low_performing_products.csv",
            mime="text/csv",
            width="stretch",
            key="dl_low_10",
            disabled=low_10_df.empty,
        )
