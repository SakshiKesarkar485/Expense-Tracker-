import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# ---------------------------
# App Title
# ---------------------------
st.set_page_config(page_title="Expense Tracker", layout="wide")
st.title("💰 Personal Expense Tracker")

# ---------------------------
# Load Data
# ---------------------------
@st.cache_data
def load_data():
    try:
        return pd.read_csv("expenses.csv")
    except:
        return pd.DataFrame(columns=["Date", "Category", "Description", "Amount"])

df = load_data()

# ---------------------------
# Sidebar - Add Expense
# ---------------------------
st.sidebar.header("➕ Add New Expense")

date = st.sidebar.date_input("Date", datetime.today())
category = st.sidebar.selectbox(
    "Category",
    ["Food", "Travel", "Shopping", "Rent", "Bills", "Entertainment", "Other"]
)
description = st.sidebar.text_input("Description")
amount = st.sidebar.number_input("Amount (₹)", min_value=0.0, format="%.2f")

if st.sidebar.button("Add Expense"):
    new_data = pd.DataFrame([[date, category, description, amount]],
                            columns=["Date", "Category", "Description", "Amount"])
    df = pd.concat([df, new_data], ignore_index=True)
    df.to_csv("expenses.csv", index=False)
    st.sidebar.success("Expense Added Successfully!")

# ---------------------------
# Display Data
# ---------------------------
st.subheader("📄 All Expenses")
st.dataframe(df, use_container_width=True)

# ---------------------------
# Filters
# ---------------------------
st.subheader("🔍 Filter Expenses")

col1, col2 = st.columns(2)
with col1:
    selected_category = st.selectbox("Select Category", ["All"] + list(df["Category"].unique()))
with col2:
    selected_month = st.selectbox(
        "Select Month",
        ["All"] + sorted(pd.to_datetime(df["Date"]).dt.strftime("%B").unique())
    )

filtered_df = df.copy()

if selected_category != "All":
    filtered_df = filtered_df[filtered_df["Category"] == selected_category]

if selected_month != "All":
    filtered_df["Month"] = pd.to_datetime(filtered_df["Date"]).dt.strftime("%B")
    filtered_df = filtered_df[filtered_df["Month"] == selected_month]

# ---------------------------
# Analytics Section
# ---------------------------
import plotly.express as px

st.subheader("📊 Expense Analytics")

if not filtered_df.empty:

    total_expense = filtered_df["Amount"].sum()
    st.metric("💰 Total Expense", f"₹ {total_expense:.2f}")

    # ===============================
    # PIE CHART (Better Design)
    # ===============================
    pie_fig = px.pie(
        filtered_df,
        names="Category",
        values="Amount",
        title="Category-wise Expense Distribution",
        hole=0.4,   # Donut chart
        color_discrete_sequence=px.colors.sequential.Blues
    )

    pie_fig.update_traces(textinfo="percent+label")
    pie_fig.update_layout(title_x=0.5)

    st.plotly_chart(pie_fig, use_container_width=True)

    # ===============================
    # BAR CHART (Better Design)
    # ===============================
    bar_fig = px.bar(
        filtered_df,
        x="Category",
        y="Amount",
        color="Category",
        title="Expense by Category",
        text_auto=True,
        color_discrete_sequence=px.colors.qualitative.Set2
    )

    bar_fig.update_layout(
        xaxis_title="Category",
        yaxis_title="Amount (₹)",
        title_x=0.5
    )

    st.plotly_chart(bar_fig, use_container_width=True)

else:
    st.warning("⚠️ Add some expenses to see analytics.")



# ---------------------------
# Insights
# ---------------------------
st.subheader("📌 Insights")

if not filtered_df.empty:
    highest = filtered_df.groupby("Category")["Amount"].sum().idxmax()
    st.info(f"💡 You spend the most on **{highest}**")
else:
    st.warning("No data to show insights.")


from fpdf import FPDF
import io

st.subheader("📤 Export Reports")

col1, col2 = st.columns(2)

# ---------------------------
# EXPORT TO EXCEL
# ---------------------------
with col1:
    if st.button("📊 Export to Excel"):
        excel_buffer = io.BytesIO()
        filtered_df.to_excel(excel_buffer, index=False, engine="openpyxl")
        excel_buffer.seek(0)

        st.download_button(
            label="Download Excel File",
            data=excel_buffer,
            file_name="expense_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

# ---------------------------
# EXPORT TO PDF (FIXED)
# ---------------------------
with col2:
    if st.button("📄 Export to PDF"):
        pdf = FPDF()
        pdf.add_page()

        # Unicode font
        pdf.add_font("DejaVu", "", "DejaVuSans.ttf", uni=True)
        pdf.set_font("DejaVu", size=10)

        pdf.cell(0, 10, "Expense Report", ln=True, align="C")
        pdf.ln(5)

        for _, row in filtered_df.iterrows():
            line = f"{row['Date']} | {row['Category']} | {row['Description']} | ₹{row['Amount']}"
            pdf.multi_cell(0, 8, line)

        # ✅ CORRECT WAY
        pdf_bytes = pdf.output(dest="S").encode("latin-1")

        st.download_button(
            label="Download PDF Report",
            data=pdf_bytes,
            file_name="expense_report.pdf",
            mime="application/pdf"
        )

import streamlit as st
import pandas as pd

st.subheader("📤 Upload Expense File")

uploaded_file = st.file_uploader(
    "Upload CSV or Excel file",
    type=["csv", "xlsx"]
)

if uploaded_file:
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.success("File uploaded successfully ✅")
    st.dataframe(df)

    # Save uploaded data
    if st.button("Add to Expense Records"):
        df.to_csv("expenses.csv", mode="a", index=False, header=False)
        st.success("Expenses added successfully!")

required_columns = ["Date", "Category", "Description", "Amount"]

if uploaded_file:
    if all(col in df.columns for col in required_columns):
        st.success("✅ Correct file format")
    else:
        st.error("❌ File must contain: Date, Category, Description, Amount")
import matplotlib.pyplot as plt

category_sum = df.groupby("Category")["Amount"].sum()
st.info("💡 Tip: Upload monthly expenses in CSV or Excel format for instant analysis.")

st.subheader("📊 Expense Distribution")
fig, ax = plt.subplots()
ax.pie(category_sum, labels=category_sum.index, autopct="%1.1f%%")
ax.set_title("Expenses by Category")
st.pyplot(fig)
