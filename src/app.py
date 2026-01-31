import streamlit as st
import plotly.express as px
import os
from analysis import load_all_data, get_monthly_category_spend, generate_2026_forecast, add_category_column
from model import BudgetAdvisor
from auth import authenticate_user
import user_manager

st.set_page_config(page_title="House Budgeting", layout="wide", initial_sidebar_state="expanded")

# Authentication Check
if "user_email" not in st.session_state:
    st.session_state.user_email = None

if not st.session_state.user_email:
    st.title("🔒 Login Required")
    st.markdown("Please sign in with your Google account to access the budget.")

    if st.button("Sign in with Google", type="primary"):
        with st.spinner("Waiting for authentication... (Check your browser)"):
            try:
                email = authenticate_user()
                if email:
                    st.session_state.user_email = email
                    st.rerun()
                else:
                    st.error("Authentication failed.")
            except Exception as e:
                st.error(f"Error: {e}")

    st.stop()  # Stop execution here if not logged in

# Authorization Check
if not user_manager.is_authorized(st.session_state.user_email):
    st.title("🚫 Access Denied")
    st.error(f"User '{st.session_state.user_email}' is not authorized to view this application.")

    if st.button("Request Access"):
        if user_manager.request_access(st.session_state.user_email):
            st.success("Access request sent to Administrator.")
        else:
            st.info("Access request already pending.")

    if st.button("Logout"):
        st.session_state.user_email = None
        if os.path.exists("token.json"):
            os.remove("token.json")
        st.rerun()

    st.stop()

st.title("💰 House Budgeting")
st.markdown("*Using local LLM and individual data for privacy-focused financial insights*")
st.caption(f"Logged in as: {st.session_state.user_email}")

# Logout Button
if st.sidebar.button("Logout"):
    st.session_state.user_email = None
    if os.path.exists("token.json"):
        os.remove("token.json")
    st.rerun()

# Helper to detect file changes


def get_data_state(data_dir="data"):
    try:
        # Returns list of (filename, modified_time)
        return [
            (f, os.path.getmtime(os.path.join(data_dir, f)))
            for f in sorted(os.listdir(data_dir))
            if f.lower().endswith(".pdf")
        ]
    except FileNotFoundError:
        return []


# Load Data - now depends on file_state to trigger re-run if files change


@st.cache_data
def get_data(file_state):
    df = load_all_data("data")
    if not df.empty:
        df = add_category_column(df)
    return df


# Calculate current state and load data
if "file_state" not in st.session_state:
    st.session_state.file_state = []

current_state = get_data_state()

# Detect change and notify user
if current_state != st.session_state.file_state:
    if st.session_state.file_state:  # Skip toast on very first launch
        st.toast("File change detected! Recalculating forecast...", icon="🔄")
    st.session_state.file_state = current_state

df = get_data(current_state)

if df.empty:
    st.warning("No data found. Please add PDF statements to the `data/` folder.")
    st.stop()

# Layout using Tabs
tab1, tab2 = st.tabs(["🔮 2026 Projection", "📜 Historical Data"])

with tab1:
    st.header("Projected Budget for 2026")
    st.markdown("Based on your historical spending patterns, here is your forecasted budget for 2026.")

    forecast_df = generate_2026_forecast(df)

    if not forecast_df.empty:
        # Total Projected for 2026
        total_2026 = forecast_df["Amount"].sum()
        st.metric("Total Projected Spend (2026)", f"${total_2026:,.2f}")

        # Bar Chart: Total Spending over time (no category breakdown)
        monthly_totals = forecast_df.groupby("Month")["Amount"].sum().reset_index()
        fig_forecast = px.bar(
            monthly_totals,
            x="Month",
            y="Amount",
            title="Monthly Spending Projection (Total)",
            text=monthly_totals["Amount"].apply(lambda x: f"${x:,.0f}"),  # Rounded labels
        )
        fig_forecast.update_traces(
            marker_color="#1f77b4",
            textposition="outside",
            textfont=dict(size=11, color="#1f77b4"),
        )
        st.plotly_chart(fig_forecast, use_container_width=True)

        # Monthly Detail Interaction
        col_month_select, col_month_detail = st.columns([1, 3])

        with col_month_select:
            st.subheader("Monthly Breakdown")
            selected_month_2026 = st.selectbox("Select Month", forecast_df["Month"].unique())

        with col_month_detail:
            month_data = forecast_df[forecast_df["Month"] == selected_month_2026]

            # Pie or Bar for that month
            fig_month = px.bar(
                month_data,
                x="Category",
                y="Amount",
                color="Category",
                title=f"Projected Budget for {selected_month_2026}",
                text_auto=".2s",
            )
            st.plotly_chart(fig_month, use_container_width=True)

            st.dataframe(
                month_data[["Category", "Amount"]].style.format({"Amount": "${:,.2f}"}), use_container_width=True
            )

    else:
        st.info("Not enough data to generate a forecast.")

    # AI Analysis Section
    st.divider()
    st.subheader("🤖 AI Forecast Analysis")

    user_prompt = st.text_area(
        "Custom Instructions for AI:",
        value="Analyze this 2026 budget projection. Be extremely concise. Use bullet points. Focus on high-value categories only.",
        help="Tell the AI what to focus on (e.g., 'How can I save on Dining?', 'Review my Travel budget').",
    )

    if st.button("Analyze Forecast with Mistral"):
        with st.spinner("Analyzing with Mistral..."):
            if not forecast_df.empty:
                # Construct Prompt
                summary_text = f"User Instructions: {user_prompt}\n\n"
                summary_text += "Budget Data:\n"

                monthly_totals = forecast_df.groupby("Month")["Amount"].sum()
                summary_text += f"Total 2026: ${forecast_df['Amount'].sum():,.2f}\n"
                summary_text += f"Avg Monthly: ${monthly_totals.mean():,.2f}\n"

                top_cats = forecast_df.groupby("Category")["Amount"].sum().sort_values(ascending=False).head(5)
                summary_text += "\nTop 5 Categories:\n" + top_cats.to_string()

                advisor = BudgetAdvisor()
                if advisor.check_connection():
                    advice = advisor.analyze_spending(summary_text)
                    st.info(advice)
                else:
                    st.error("Could not connect to Ollama.")

with tab2:
    st.header("Historical Spending Analysis")
    st.caption("Review past transaction data.")

    with st.expander("Filter Options", expanded=True):
        if "Date" in df.columns:
            all_months = sorted(df["Date"].dt.to_period("M").astype(str).unique(), reverse=True)
            selected_month = st.selectbox("Select Historical Month", ["All Time"] + list(all_months))
        else:
            selected_month = "All Time"

    # Filter logic
    if selected_month == "All Time":
        filtered_df = df
    else:
        filtered_df = df[df["Date"].dt.to_period("M").astype(str) == selected_month]

    # Top Metrics
    total_spend = filtered_df["Amount"].sum()
    st.metric("Total Historical Spending", f"${total_spend:,.2f}")

    # Viz
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Category Breakdown")
        cat_spend = get_monthly_category_spend(filtered_df)
        if not cat_spend.empty:
            if selected_month == "All Time":
                fig_trend = px.bar(cat_spend, x="Month", y="Amount", color="Category")
                st.plotly_chart(fig_trend, use_container_width=True)
            else:
                fig_pie = px.pie(cat_spend, values="Amount", names="Category")
                st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No data for category breakdown.")

    with col2:
        st.subheader("Transactions")
        cols_to_show = ["Date", "Description", "Amount", "Category", "Source"]
        st.dataframe(filtered_df[cols_to_show].sort_values("Date", ascending=False), use_container_width=True)


# Admin Sidebar
ADMIN_EMAIL = "houseofbedmutha@gmail.com"
current_email = st.session_state.get("user_email")

if current_email == ADMIN_EMAIL:
    role = st.sidebar.radio("Role", ["Viewer", "Admin"])
else:
    role = "Viewer"
    st.sidebar.markdown(f"**Role:** {role}")

if role == "Admin":
    st.sidebar.divider()
    st.sidebar.subheader("📂 Data Management")
    uploaded_file = st.sidebar.file_uploader("Upload Bank Statement (PDF)", type="pdf")

    if uploaded_file:
        save_path = f"data/{uploaded_file.name}"
        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.sidebar.success(f"Saved: {uploaded_file.name}")

    if st.sidebar.button("Process & Update Model"):
        st.cache_data.clear()
        st.rerun()

    st.sidebar.divider()
    st.sidebar.subheader("👥 User Management")
    requests = user_manager.load_requests()

    if requests:
        st.sidebar.warning(f"{len(requests)} Pending Request(s)")
        for req_email in requests:
            with st.sidebar.expander(f"Request: {req_email}", expanded=True):
                col_a, col_d = st.columns(2)
                if col_a.button("Approve", key=f"approve_{req_email}"):
                    user_manager.approve_user(req_email)
                    st.sidebar.success(f"Approved {req_email}")
                    st.rerun()
                if col_d.button("Deny", key=f"deny_{req_email}"):
                    user_manager.deny_user(req_email)
                    st.sidebar.info(f"Denied {req_email}")
                    st.rerun()
    else:
        st.sidebar.info("No pending requests.")


# --- Export Section (Main Sidebar - available to all) ---
st.sidebar.divider()
st.sidebar.subheader("📊 Export Forecast")

# Generate fresh forecast for export options
# Note: df is the main dataframe loaded at start
if not df.empty:
    # Use the same forecast logic as the main tab
    # We re-generate it here to be sure we have the latest
    with st.spinner("Preparing export options..."):
        forecast_df_export = generate_2026_forecast(df)

    if not forecast_df_export.empty:
        # Get unique months from forecast (2026-01 onwards)
        forecast_months = sorted(forecast_df_export["Month"].unique())

        export_month = st.sidebar.selectbox("Select Forecast Month", forecast_months)

        if st.sidebar.button("Generate/Update Excel"):
            from export import export_month_to_excel

            # Filter forecast data for that month
            # IMPORTANT: This DF has ['Month', 'Category', 'Amount'] but NO 'Date' or 'Description'
            # The updated export_month_to_excel handles this by skipping
            # details.
            month_data = forecast_df_export[forecast_df_export["Month"] == export_month]

            with st.spinner("Updating Excel file..."):
                result_msg = export_month_to_excel(month_data, export_month)

            if "Successfully" in result_msg:
                st.sidebar.success(result_msg)
            else:
                st.sidebar.error(result_msg)

        # Allow Download if file exists
        excel_path = "Bedmutha Household monthly Budget.xlsx"
        if os.path.exists(excel_path):
            with open(excel_path, "rb") as f:
                st.sidebar.download_button(
                    label="📥 Download Excel File",
                    data=f,
                    file_name="Bedmutha_Household_Budget.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
    else:
        st.sidebar.warning("Forecast not available.")
else:
    st.sidebar.warning("No data loaded.")
