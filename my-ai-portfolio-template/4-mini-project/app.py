
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Personal Expense Budget Advisor",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Personal Expense Budget Advisor")
st.write("Upload your monthly expenses and analyze your spending.")

# Budget input
budget = st.sidebar.number_input(
    "Enter Monthly Budget (₹)",
    min_value=0,
    value=30000,
    step=1000
)

# CSV uploader
uploaded_file = st.file_uploader(
    "Upload your expense CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        df = pd.read_csv(uploaded_file)

        df.columns = [
            str(col).strip().lower().replace(" ", "_")
            for col in df.columns
        ]

        # Find amount column
        amount_col = next(
            (col for col in [
                "amount_inr", "amount", "expense", "value"
            ] if col in df.columns),
            None
        )

        if amount_col is None:
            st.error("CSV must contain amount_inr or amount column.")
            st.stop()

        df[amount_col] = pd.to_numeric(
            df[amount_col].astype(str)
            .str.replace(",", "", regex=False)
            .str.replace("₹", "", regex=False),
            errors="coerce"
        )

        df = df.dropna(subset=[amount_col])
        df = df[df[amount_col] >= 0].copy()

        if df.empty:
            st.error("No valid expense records found.")
            st.stop()

        df["amount"] = df[amount_col]

        # Automatic categorization
        keywords = {
            "Food": ["food", "restaurant", "lunch", "dining"],
            "Groceries": ["grocery", "vegetable", "milk", "rice"],
            "Transport": ["bus", "cab", "fuel", "metro", "auto"],
            "Shopping": ["shopping", "clothing", "clothes"],
            "Healthcare": ["doctor", "medicine", "pharmacy"],
            "Entertainment": ["movie", "game", "streaming"],
            "Utilities": ["electricity", "internet", "mobile"],
            "Housing": ["rent", "maintenance"],
            "Education": ["book", "course", "stationery"],
            "Savings": ["saving", "investment", "deposit"]
        }

        if "category" not in df.columns:
            if "description" in df.columns:
                def categorize(description):
                    text = str(description).lower()
                    for category, words in keywords.items():
                        if any(word in text for word in words):
                            return category
                    return "Other"

                df["category"] = df["description"].apply(categorize)
            else:
                df["category"] = "Other"

        total = df["amount"].sum()
        remaining = budget - total

        # Dashboard
        st.subheader("Monthly Expense Dashboard")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Expenses", f"₹{total:,.2f}")
        col2.metric("Monthly Budget", f"₹{budget:,.2f}")
        col3.metric("Remaining Budget", f"₹{remaining:,.2f}")

        if budget > 0:
            percentage = total / budget * 100
            st.progress(min(percentage / 100, 1.0))
            st.write(f"Budget used: {percentage:.1f}%")

            if total > budget:
                st.error(
                    f"You exceeded your budget by ₹{total-budget:,.2f}"
                )
            elif percentage >= 80:
                st.warning("You have used 80% of your budget. Reduce unnecessary spending.")
            else:
                st.success("You are within your budget!")

        # Category analysis
        st.subheader("Expense Category Analysis")

        summary = df.groupby("category")["amount"].sum()
        st.dataframe(summary.reset_index(), use_container_width=True)

        # Pie chart
        fig, ax = plt.subplots()
        summary.plot(
            kind="pie",
            autopct="%1.1f%%",
            ax=ax
        )
        ax.set_ylabel("")
        ax.set_title("Expenses by Category")
        st.pyplot(fig)
        plt.close(fig)

        # Budget advice
        st.subheader("💡 Budget Advisor")

        if total > budget and budget > 0:
            st.write("• Reduce unnecessary shopping and entertainment.")
            st.write("• Set weekly spending limits.")
            st.write("• Review recurring subscriptions.")
        else:
            st.write("• Continue tracking your monthly expenses.")
            st.write("• Save part of your remaining budget.")
            st.write("• Plan essential expenses before discretionary purchases.")

        largest_category = summary.idxmax()
        st.info(
            f"Your highest spending category is {largest_category}. "
            "Review this category for possible savings."
        )

        # Full transaction data
        st.subheader("Uploaded Transactions")
        st.dataframe(df, use_container_width=True)

        # Download analyzed CSV
        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Analyzed CSV",
            data=csv,
            file_name="analyzed_expenses.csv",
            mime="text/csv"
        )

    except Exception as e:
        st.error(f"Error processing CSV: {e}")

else:
    st.info("Please upload your monthly expense CSV file.")
