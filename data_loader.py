import pandas as pd
import streamlit as st

@st.cache_data
def load_all_data():
    base_path = "data/"
    orders = pd.read_csv(base_path + "olist_orders_dataset.csv", parse_dates=["order_purchase_timestamp", "order_delivered_customer_date", "order_estimated_delivery_date"])
    order_items = pd.read_csv(base_path + "olist_order_items_dataset.csv")
    products = pd.read_csv(base_path + "olist_products_dataset.csv")
    customers = pd.read_csv(base_path + "olist_customers_dataset.csv")
    reviews = pd.read_csv(base_path + "olist_order_reviews_dataset.csv")
    payments = pd.read_csv(base_path + "olist_order_payments_dataset.csv")
    category_en = pd.read_csv(base_path + "product_category_name_translation.csv")

    # Initial Cleaning
    products = products.merge(category_en, on="product_category_name", how="left")
    products["category"] = products["product_category_name_english"].fillna(products["product_category_name"]).str.replace("_", " ").str.title()
    
    # Merge into Master Base
    base = (orders.merge(order_items, on="order_id", how="left")
            .merge(products[["product_id", "category"]], on="product_id", how="left")
            .merge(customers[["customer_id", "customer_state", "customer_unique_id"]], on="customer_id", how="left")
            .merge(reviews[["order_id", "review_score"]].drop_duplicates("order_id"), on="order_id", how="left")
            .merge(payments.groupby("order_id")["payment_value"].sum().reset_index(), on="order_id", how="left"))
    
    # Feature Engineering
    base["delivery_days"] = (base["order_delivered_customer_date"] - base["order_purchase_timestamp"]).dt.days
    base["is_late"] = base["order_delivered_customer_date"] > base["order_estimated_delivery_date"]
    
    return base