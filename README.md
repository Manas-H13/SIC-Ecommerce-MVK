E-Commerce Sales Analysis & Recommendation Dashboard

An interactive Streamlit dashboard for exploring e-commerce sales, ranking products, getting product recommendations, and monitoring inventory and pending orders. It is branded as Timber & Loom Mercantile · Project 6 and uses a rustic, wood-toned theme.

The project also doubles as a hands-on demo of core data structures and algorithms (stack, queue, binary search, quick sort) applied to a real analytics workflow, alongside Pandas and NumPy.

Features

The dashboard has a global sidebar filter (date range, category, optional product) and five tabs.

Tab	What it does
Trends & Categories	Monthly revenue trend, month-over-month growth chart, and category-wise revenue (chart + table)
Top & Low Products	Top 10 and bottom 10 products by revenue, ranked with a hand-written quick sort
Lookup & Recommendations	Product lookup by ID via binary search, a "Recently Viewed" stack, top sellers in the same category, and "Frequently Bought Together" suggestions
Inventory & Queue	Restock and overstock alerts (quartile-based), plus a FIFO queue of pending orders you can process one at a time
Download Reports	CSV exports of filtered sales, top 10, low performers, restock list and overstock list

A KPI strip at the top shows Completed Transactions, Total Units Sold, Total Revenue, Average Order Value and Latest Monthly Growth, all reacting to the sidebar filters. Revenue figures are formatted in Indian units (₹, k, L, Cr).

Business rules
Only orders with status Completed count toward revenue, units and rankings. Cancelled and Pending items are excluded (the header shows how many are excluded in the current view).
Rows with missing dates, order IDs or product IDs, non-positive quantity, or negative price are dropped.
The app stops with an error if the dataset has fewer than 500 transactions.
Data structures & algorithms used
Concept	Where it is used
Stack (LIFO)	"Recently Viewed" products; re-viewing a product moves it to the top; "Pop Last Viewed" removes the top
Queue (FIFO, collections.deque)	Pending orders, processed from oldest to newest with "Process next order"
Binary search	Looks up a Product ID in the sorted list of product IDs
Quick sort (manual)	Ranks products by revenue for Top/Bottom 10 and for category recommendations
Pair counting (itertools.combinations)	Builds co-purchase counts for "Frequently Bought Together" from completed orders
NumPy percentiles	25th/75th percentile thresholds for restock and overstock alerts

Inventory alert logic

Restock needed: units sold in the top 25% and stock quantity in the bottom 25%.
Overstocked: units sold in the bottom 25% and stock quantity in the top 25%.
Tech Stack
Python 3
Streamlit: UI and interactivity
Pandas: data loading and aggregation
NumPy: numerical calculations (growth, percentiles, means)
Matplotlib: charts
Project Structure
SIC-Ecommerce-MVK/
├── app.py              # Streamlit application (UI, analytics, data structures)
├── requirements.txt    # Python dependencies
└── data/
    ├── products.csv    # Product catalogue (550 products, 22 categories)
    └── sales.csv       # Order line items (~230k rows, Jan 2023 to Dec 2025)
Dataset

data/products.csv: product_id, product_name, category, subcategory, brand, price, cost_price, stock_quantity, rating_average, rating_count

data/sales.csv: order_item_id, order_id, order_date, customer_id, product_id, product_name, category, quantity, unit_price, discount_percentage, sales_price, total_amount, order_status

Quick facts about the bundled data:

Date range: 2023-01-01 to 2025-12-31
About 229,950 order line items across about 90,000 unique orders
Order status: Completed (205,224), Cancelled (20,410), Pending (4,315)
22 product categories, including Electronics, Fashion, Grocery, Home & Kitchen, Beauty and Furniture
Getting Started
Prerequisites
Python 3.9 or newer
pip
Installation
bash
# 1. Clone the repository
git clone https://github.com/Manas-H13/SIC-Ecommerce-MVK.git
cd SIC-Ecommerce-MVK

# 2. (Recommended) create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

A recent version of Streamlit is recommended, since the app uses newer parameters such as width="stretch" and alt= on charts and tables.

Run the app
bash
streamlit run app.py

Then open the local URL Streamlit prints (usually http://localhost:8501).

The first load reads and processes the ~30 MB sales file and builds co-purchase counts, so it may take a few seconds. Results are cached afterwards.

How to Use
Filter the data with the sidebar (date range, categories, optional specific products). KPIs, charts and tables update automatically.
Open Trends & Categories for revenue over time and by category.
Open Top & Low Products to see best and worst performers.
In Lookup & Recommendations, enter a Product ID (for example PROD10246) and click Lookup. The product is pushed onto the Recently Viewed stack, and recommendations update. Use Pop Last Viewed to remove the top item.
In Inventory & Queue, review restock and overstock alerts, and click Process next order to dequeue pending orders.
In Download Reports, export any of the CSV reports for your current filters.
Using Your Own Data

Replace data/products.csv and data/sales.csv with files that keep the same column names and formats (dates as YYYY-MM-DD, order_status values of Completed, Cancelled or Pending). The app needs at least 500 sales rows.

License

No license has been specified for this repository yet. Add a LICENSE file if you plan to share or reuse the code.
