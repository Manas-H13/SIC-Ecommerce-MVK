E-Commerce Sales Analysis & Recommendation Dashboard

A Streamlit dashboard for sales analytics, product ranking, recommendations and order management, built on ~230k order lines (Jan 2023 to Dec 2025) across 550 products and 22 categories.

Features
Trends & Categories: monthly revenue, month-over-month growth, category revenue
Top & Low Products: Top 10 and Bottom 10 by revenue
Lookup & Recommendations: product search by ID, recently viewed list, same-category top sellers, frequently bought together
Inventory & Queue: restock and overstock alerts, pending-order queue
Download Reports: CSV exports of the current view

Sidebar filters (date range, category, product) apply to every tab. Only Completed orders count towards revenue; Cancelled and Pending are excluded.

Data Structures & Algorithms
Concept	Used for
Stack	Recently viewed products
Queue (FIFO)	Pending orders
Binary search	Product ID lookup
Quick sort	Top/Bottom 10 and recommendations
NumPy percentiles	Restock (high sales, low stock) and overstock (low sales, high stock) alerts
Project Structure
text
├── app.py              # Streamlit app
├── requirements.txt    # Dependencies
└── data/
    ├── products.csv    # Product catalogue
    └── sales.csv       # Order line items
Getting Started

Requires Python 3.10+ (tested on 3.13).

bash
git clone https://github.com/Manas-H13/SIC-Ecommerce-MVK.git
cd SIC-Ecommerce-MVK
pip install -r requirements.txt
streamlit run app.py

Then open http://localhost:8501. The first load takes a few seconds while the data is processed.

Tech Stack

Python, Streamlit, Pandas, NumPy, Matplotlib

License

No license specified yet.
