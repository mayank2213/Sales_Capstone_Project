import pandas as pd
import matplotlib.pyplot as plt

DATA_FILE = "S3-4_Capstone_Task_Pick_dataset_define_3_questions_set_up_skeleton_notebook.xlsx"
WATERMARK_TEXT = "GitHub Copilot"


def format_currency(value):
    return f"${value:,.2f}"


def format_percent(value):
    return f"{value:.2f}%"


def add_watermark(fig):
    fig.text(
        0.99,
        0.01,
        WATERMARK_TEXT,
        ha="right",
        va="bottom",
        fontsize=8,
        color="gray",
        alpha=0.6,
    )


def compute_insights(df):
    df["Date"] = pd.to_datetime(df["Date"])
    df["Revenue"] = df["Quantity"] * df["Price"]
    df["Year"] = df["Date"].dt.year
    df["Month"] = df["Date"].dt.month
    df["Hour"] = df["Date"].dt.hour

    total_revenue = df["Revenue"].sum()

    monthly_sales = (
        df.groupby(["Year", "Month"])["Revenue"].sum().sort_index()
    )
    mom_growth = (monthly_sales.pct_change() * 100).round(2)

    yearly_sales = df.groupby("Year")["Revenue"].sum().sort_index()
    yoy_growth = (yearly_sales.pct_change() * 100).round(2)

    hour_orders = df.groupby("Hour")["Order ID"].count()
    best_hour = int(hour_orders.idxmax())
    time_window_start = (best_hour // 3) * 3
    most_ordered_time_window = f"{time_window_start:02d}:00-{(time_window_start + 3) % 24:02d}:00"

    customer_sales = df.groupby("Customer ID")["Revenue"].sum()
    clv = customer_sales.mean()

    latest_date = df["Date"].max()
    last_purchase = df.groupby("Customer ID")["Date"].max()
    churn_customers = last_purchase < (latest_date - pd.Timedelta(days=90))
    churn_rate = churn_customers.mean() * 100

    order_value = df.groupby("Order ID")["Revenue"].sum()
    aov = order_value.mean()

    region_sales = df.groupby("Region")["Revenue"].sum().sort_values(ascending=False)
    category_sales = df.groupby("Category")["Revenue"].sum().sort_values(ascending=False)
    product_sales = df.groupby("Product")["Revenue"].sum().sort_values(ascending=False)

    monthly_product_revenue = (
        df.groupby(["Month", "Product"])["Revenue"].sum().unstack(fill_value=0)
    )
    decline = monthly_product_revenue.diff().mean().sort_values()
    declining_products = decline[decline < 0]

    product_quantity = df.groupby("Product")["Quantity"].sum().sort_values(ascending=False)
    best_product = product_quantity.index[0]

    product_month_quantity = (
        df.groupby(["Month", "Product"])["Quantity"].sum().reset_index()
    )
    best_product_by_month = (
        product_month_quantity.sort_values(["Month", "Quantity"], ascending=[True, False])
        .groupby("Month")
        .first()[["Product", "Quantity"]]
    )

    return {
        "total_revenue": total_revenue,
        "monthly_sales": monthly_sales,
        "mom_growth": mom_growth,
        "yearly_sales": yearly_sales,
        "yoy_growth": yoy_growth,
        "most_ordered_time_window": most_ordered_time_window,
        "best_hour": best_hour,
        "clv": clv,
        "churn_rate": churn_rate,
        "aov": aov,
        "region_sales": region_sales,
        "category_sales": category_sales,
        "product_sales": product_sales,
        "declining_products": declining_products,
        "product_quantity": product_quantity,
        "best_product": best_product,
        "best_product_by_month": best_product_by_month,
    }


def show_graphs(insights):
    fig = plt.figure(figsize=(20, 18), constrained_layout=True)
    axs = fig.subplots(3, 2)

    insights["region_sales"].plot(kind="bar", ax=axs[0, 0], color="#4c72b0")
    axs[0, 0].set_title("Q8: Sales by Region")
    axs[0, 0].set_ylabel("Revenue")
    axs[0, 0].tick_params(axis="x", rotation=45)

    insights["category_sales"].plot(kind="bar", ax=axs[0, 1], color="#dd8452")
    axs[0, 1].set_title("Q8: Sales by Category")
    axs[0, 1].set_ylabel("Revenue")
    axs[0, 1].tick_params(axis="x", rotation=45)

    insights["product_sales"].head(15).plot(kind="bar", ax=axs[1, 0], color="#55a868")
    axs[1, 0].set_title("Q8: Top 15 Products by Revenue")
    axs[1, 0].set_ylabel("Revenue")
    axs[1, 0].tick_params(axis="x", rotation=45)

    insights["monthly_sales"].plot(marker="o", linewidth=2, ax=axs[1, 1], color="#8172b3")
    axs[1, 1].set_title("Q2/3: Monthly Sales Trend")
    axs[1, 1].set_ylabel("Revenue")
    axs[1, 1].set_xlabel("Year-Month")
    axs[1, 1].grid(True)

    insights["product_quantity"].head(10).plot(kind="bar", ax=axs[2, 0], color="#c44e52")
    axs[2, 0].set_title("Q10: Top 10 Products by Quantity")
    axs[2, 0].set_ylabel("Quantity")
    axs[2, 0].tick_params(axis="x", rotation=45)

    if insights["declining_products"].empty:
        axs[2, 1].text(
            0.5,
            0.5,
            "No declining products detected",
            ha="center",
            va="center",
            fontsize=14,
        )
        axs[2, 1].set_title("Declining Products")
        axs[2, 1].axis("off")
    else:
        insights["declining_products"].plot(kind="bar", ax=axs[2, 1], color="#9370db")
        axs[2, 1].set_title("Declining Products (Avg. Monthly Revenue Change)")
        axs[2, 1].set_ylabel("Revenue Change")
        axs[2, 1].tick_params(axis="x", rotation=45)

    fig.suptitle("Sales Insights Dashboard", fontsize=20)
    add_watermark(fig)
    plt.show()


def print_insights(insights):
    print("=" * 60)
    print("SALES INSIGHT SUMMARY")
    print("=" * 60)
    print("1. Total revenue:", format_currency(insights["total_revenue"]))
    print()
    print("2. Month-over-month growth:")
    for (year, month), value in insights["mom_growth"].items():
        if not pd.isna(value):
            sign = "+" if value >= 0 else ""
            print(f"   {year}-{month:02d}: {sign}{format_percent(value)}")
    print()
    print("3. Year-over-year growth:")
    if insights["yoy_growth"].dropna().empty:
        print("   Not enough data to calculate year-over-year growth")
    else:
        for year, value in insights["yoy_growth"].items():
            if not pd.isna(value):
                sign = "+" if value >= 0 else ""
                print(f"   {year}: {sign}{format_percent(value)}")
    print()
    print("4. Most ordered time-window:", insights["most_ordered_time_window"])
    print("5. Customer lifetime value:", format_currency(insights["clv"]))
    print("6. Customer churn rate:", format_percent(insights["churn_rate"]))
    print("7. Average order value:", format_currency(insights["aov"]))
    print()
    print("8. Sales per region, category, and product:")
    print("   Sales per region:")
    for region, amount in insights["region_sales"].items():
        print(f"      • {region}: {format_currency(amount)}")
    print("   Sales per category:")
    for category, amount in insights["category_sales"].items():
        print(f"      • {category}: {format_currency(amount)}")
    print("   Sales per product (top 10):")
    for product, amount in insights["product_sales"].head(10).items():
        print(f"      • {product}: {format_currency(amount)}")
    print()
    print("9. Which products have declining sales?")
    if insights["declining_products"].empty:
        print("   None")
    else:
        for product, value in insights["declining_products"].items():
            sign = "+" if value > 0 else ""
            print(f"   • {product}: {sign}{format_currency(value)} monthly change")
    print()
    print("10. Product vs month evaluation:")
    print("   Most ordered product overall:", insights["best_product"], "(", int(insights["product_quantity"].iloc[0]), "units)")
    print("   Best product by month:")
    for month, row in insights["best_product_by_month"].iterrows():
        print(f"      Month {month}: {row['Product']} ({int(row['Quantity'])} units)")
    print("=" * 60)


if __name__ == "__main__":
    df = pd.read_excel(DATA_FILE)
    insights = compute_insights(df)
    print_insights(insights)
    show_graphs(insights)
