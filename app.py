import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set the page title and wide layout, and this must be the first Streamlit command.
st.set_page_config(page_title="Telecom Churn Dashboard", layout="wide")


# Load the data once and cache it, so Streamlit does not reread the file on every click.
@st.cache_data
def load_data():
    return pd.read_csv("data/telecom_dashboard_data.csv", dtype={"zip_code": str})


df = load_data()

st.title("Telecom Customer Churn Dashboard")
st.caption("Customer data of a telecom company in California, Q2 2022. "
           "The churn rate excludes the customers who joined this quarter.")

# Build the sidebar filters to let the user look at one group of customers at a time.
st.sidebar.header("Filters")

contracts = ["Month-to-Month", "One Year", "Two Year"]
internet_types = ["Fiber Optic", "Cable", "DSL", "No Internet"]
age_groups = ["Under 30", "30-44", "45-59", "60+"]

contract = st.sidebar.multiselect("Contract", contracts, default=contracts)
internet = st.sidebar.multiselect("Internet type", internet_types, default=internet_types)
age = st.sidebar.multiselect("Age group", age_groups, default=age_groups)

# Keep only the customers that match the filters, as every number and chart uses this table.
filtered = df[
    df["contract"].isin(contract)
    & df["internet_type"].isin(internet)
    & df["age_group"].isin(age)
]

if filtered.empty:
    st.warning("No customers match these filters.")
    st.stop()

# Remove the customers who joined this quarter, because they have not had a chance to leave yet.
base = filtered[filtered["customer_status"] != "Joined"]

# Show the main KPIs at the top, as they are the headline numbers of the project.
col1, col2, col3, col4 = st.columns(4)

col1.metric("Customers", f"{len(filtered):,}")

if base.empty:
    col2.metric("Churn rate", "N/A")
else:
    col2.metric("Churn rate", f"{base['churn_flag'].mean() * 100:.1f}%")

col3.metric("Avg monthly charge", f"{filtered['monthly_charge'].mean():.2f}")
col4.metric("Avg tenure (months)", f"{filtered['tenure_in_months'].mean():.1f}")

# Define colors and category orders once to keep the charts consistent and logically ordered.
RED = "#d62728"
GREY = "#7f7f7f"
tenure_order = ["0-12 months", "13-24 months", "25-48 months", "49-72 months"]
referral_order = ["0", "1-3", "4-7", "8-11"]


# Draw a churn-rate bar chart for any column, and hide groups under 30 customers because their rates are unreliable.
def churn_bar(data, column, order, title, xlabel, min_n=30):
    g = data.groupby(column)["churn_flag"].agg(["mean", "count"]).reindex(order).dropna()
    g = g[g["count"] >= min_n]
    if g.empty:
        st.info("Not enough customers for this chart with the current filters.")
        return
    avg = data["churn_flag"].mean() * 100
    rate = g["mean"] * 100
    labels = [f"{k}\n(n={int(n)})" for k, n in zip(g.index, g["count"])]

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(labels, rate.values, color=[RED if r > avg else GREY for r in rate.values])
    ax.bar_label(ax.containers[0], fmt="%.1f%%", padding=3)
    ax.axhline(avg, color="black", linestyle="--", linewidth=1)
    ax.set_ylim(0, max(rate.max(), avg) + 12)
    ax.set_title(title, fontsize=11)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Churn rate (%)")
    st.pyplot(fig)
    plt.close(fig)


# Split the dashboard into tabs instead of one long page.
tab_overview, tab_drivers, tab_reasons, tab_segments, tab_geo, tab_data = st.tabs(["Overview", "Churn Drivers", "Reasons", "Customer Segments", "Geography", "Data & Notes"])

#overview tab:
with tab_overview:
    st.caption("Red bars are above the average of the customers shown (dashed line). "
               "Groups with fewer than 30 customers are hidden.")
    c1, c2 = st.columns(2)

    with c1:
        # Count customers in each status to give the big picture before looking at churn.
        status = filtered["customer_status"].value_counts().reindex(["Stayed", "Churned", "Joined"]).fillna(0)
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.bar(status.index, status.values, color=[GREY, RED, "#1f77b4"])
        ax.bar_label(ax.containers[0], fmt="%d", padding=3)
        ax.set_title("Customers by status", fontsize=11)
        ax.set_ylabel("Customers")
        st.pyplot(fig)
        plt.close(fig)

    with c2:
        churn_bar(base, "contract", contracts, "Churn rate by contract type", "Contract")

    c3, c4 = st.columns(2)
    with c3:
        churn_bar(base, "tenure_group", tenure_order, "Churn rate by tenure", "Tenure")
    with c4:
        churn_bar(base, "internet_type", internet_types, "Churn rate by internet type", "Internet type")

#Churn Drivers tab:
with tab_drivers:
    st.caption("Red bars are above the average of the customers shown (dashed line). "
               "Groups with fewer than 30 customers are hidden.")

    # Heatmap of churn by contract and internet type, to show the riskiest combination.
    table = base.pivot_table(index="contract", columns="internet_type", values="churn_flag", aggfunc="mean") * 100
    table = table.reindex(index=contracts, columns=internet_types).dropna(how="all").dropna(axis=1, how="all")
    if table.empty:
        st.info("Not enough customers for the heatmap with the current filters.")
    else:
        fig, ax = plt.subplots(figsize=(8, 3.5))
        sns.heatmap(table, annot=True, fmt=".1f", cmap="Reds", cbar_kws={"label": "Churn rate (%)"}, ax=ax)
        ax.set_title("Churn rate (%) by contract and internet type", fontsize=11)
        ax.set_xlabel("")
        ax.set_ylabel("")
        st.pyplot(fig)
        plt.close(fig)

    d1, d2 = st.columns(2)
    with d1:
        # Use internet customers only, because customers without internet have "No" for every add-on by definition.
        internet_only = base[base["internet_service"] == "Yes"]
        churn_bar(internet_only, "paid_addons_count", [0, 1, 2, 3, 4, 5],
                  "Churn rate by paid add-ons (internet customers)", "Number of paid add-ons")
    with d2:
        churn_bar(base, "referral_group", referral_order, "Churn rate by number of referrals", "Referrals")

    # Show marital status and dependents side by side, since each one has its own effect on churn.
    rate = base.pivot_table(index="married", columns="has_dependents", values="churn_flag", aggfunc="mean") * 100
    n = base.pivot_table(index="married", columns="has_dependents", values="churn_flag", aggfunc="count")
    if rate.empty:
        st.info("Not enough customers for this chart with the current filters.")
    else:
        fig, ax = plt.subplots(figsize=(6, 4))
        rate.plot(kind="bar", ax=ax, color=[GREY, "#1f77b4"][:rate.shape[1]], rot=0)
        for container, col in zip(ax.containers, rate.columns):
            labels = [f"{r:.1f}%\n(n={int(c)})" if pd.notna(r) else "" for r, c in zip(rate[col], n[col])]
            ax.bar_label(container, labels=labels, padding=3, fontsize=8)
        ax.set_xticklabels(["Unmarried" if i == "No" else "Married" for i in rate.index], rotation=0)
        ax.set_ylim(0, rate.max().max() + 15)
        ax.legend(title="Has dependents")
        ax.set_title("Churn rate by marital status and dependents", fontsize=11)
        ax.set_xlabel("")
        ax.set_ylabel("Churn rate (%)")
        st.pyplot(fig)
        plt.close(fig)

        #Reasons tab:
with tab_reasons:
    st.caption("These are the reasons customers gave when they left. They show what customers said, not necessarily the real cause.")

    # Keep only churned customers, because only they were asked why they left.
    churned = filtered[filtered["customer_status"] == "Churned"]

    if churned.empty:
        st.info("No churned customers with the current filters.")
    else:
        r1, r2 = st.columns(2)

        with r1:
            # Show the top 10 specific reasons, with competitor reasons in red, to see what customers complained about.
            reasons = churned["churn_reason"].value_counts().head(10)
            share = (reasons / len(churned) * 100).sort_values()
            colors = [RED if "Competitor" in r else GREY for r in share.index]
            fig, ax = plt.subplots(figsize=(7, 5))
            ax.barh(share.index, share.values, color=colors)
            ax.bar_label(ax.containers[0], fmt="%.1f%%", padding=3)
            ax.set_xlim(0, share.max() + 4)
            ax.set_title("Top 10 reasons for leaving (competitor reasons in red)", fontsize=11)
            ax.set_xlabel("Share of churned customers (%)")
            st.pyplot(fig)
            plt.close(fig)

        with r2:
            # Group the reasons into categories to see the big picture.
            cat = churned["churn_category"].value_counts(normalize=True) * 100
            fig, ax = plt.subplots(figsize=(7, 5))
            ax.bar(cat.index, cat.values, color=[RED if c == "Competitor" else GREY for c in cat.index])
            ax.bar_label(ax.containers[0], fmt="%.1f%%", padding=3)
            ax.set_ylim(0, cat.max() + 8)
            ax.set_title("Churned customers by reason category", fontsize=11)
            ax.set_ylabel("Share of churned customers (%)")
            plt.setp(ax.get_xticklabels(), rotation=20)
            st.pyplot(fig)
            plt.close(fig)

        # Show the money behind each category, because a smaller category can still cost more if its customers paid more.
        st.subheader("Monthly billing of churned customers by reason category")
        money = churned.groupby("churn_category")["monthly_charge"].agg(["count", "mean", "sum"]).round(1)
        money.columns = ["Customers with a valid charge", "Avg monthly charge", "Total monthly charge"]
        st.dataframe(money.sort_values("Total monthly charge", ascending=False), use_container_width=True)
        st.caption("Churned customers with an empty monthly charge (the negative values we removed) are not counted in this table.")

#Customer Segments tab:
with tab_segments:
    st.caption("Red bars are above the average of the customers shown (dashed line). "
               "Groups with fewer than 30 customers are hidden.")

    # Show the key numbers of the highest-risk group, to see how big it is.
    risk = base[(base["contract"] == "Month-to-Month") & (base["internet_type"] == "Fiber Optic")]
    st.subheader("Highest-risk group: Fiber Optic + Month-to-Month")
    if risk.empty:
        st.info("This group is not in the current filters.")
    else:
        total_churned = base["churn_flag"].sum()
        m1, m2, m3 = st.columns(3)
        m1.metric("Customers", f"{len(risk):,}")
        m2.metric("Churn rate", f"{risk['churn_flag'].mean() * 100:.1f}%")
        if total_churned > 0:
            m3.metric("Share of all churn", f"{risk['churn_flag'].sum() / total_churned * 100:.1f}%")

    s1, s2 = st.columns(2)
    value_order = ["Low", "Medium", "High", "Top"]
    with s1:
        churn_bar(base, "value_group", value_order, "Churn rate by monthly bill group (all customers)", "Bill group")
    with s2:
        # Repeat the bill chart for Fiber only, because the pattern reverses inside Fiber.
        fiber_only = base[base["internet_type"] == "Fiber Optic"]
        churn_bar(fiber_only, "value_group", value_order, "Churn rate by monthly bill group (Fiber only)", "Bill group")

    s3, s4 = st.columns(2)
    with s3:
        churn_bar(base, "payment_method", ["Bank Withdrawal", "Credit Card", "Mailed Check"],
                  "Churn rate by payment method", "Payment method")
    with s4:
        churn_bar(base, "age_group", age_groups, "Churn rate by age group", "Age group")

    # Show age inside each contract type, and hide small cells, to show that 60+ stands out only on Month-to-Month.
    rate = base.pivot_table(index="age_group", columns="contract", values="churn_flag", aggfunc="mean") * 100
    cnt = base.pivot_table(index="age_group", columns="contract", values="churn_flag", aggfunc="count")
    rate = rate.where(cnt >= 30).reindex(index=age_groups, columns=contracts).dropna(how="all").dropna(axis=1, how="all")
    if rate.empty:
        st.info("Not enough customers for the age by contract chart with the current filters.")
    else:
        fig, ax = plt.subplots(figsize=(9, 4.5))
        rate.plot(kind="bar", ax=ax, color=[RED, GREY, "#bdbdbd"][:rate.shape[1]], rot=0)
        for container, col in zip(ax.containers, rate.columns):
            ax.bar_label(container, labels=[f"{v:.1f}%" if pd.notna(v) else "" for v in rate[col]], padding=2, fontsize=8)
        ax.set_title("Churn rate by age group inside each contract type", fontsize=11)
        ax.set_xlabel("Age group")
        ax.set_ylabel("Churn rate (%)")
        ax.legend(title="Contract")
        st.pyplot(fig)
        plt.close(fig)

#Geography tab:
with tab_geo:
    st.caption("Most cities have very few customers, so city rates are only shown for cities with enough customers.")

    # Plot every customer by latitude and longitude with churned customers in red on top, to see where churn is concentrated.
    g1, g2 = st.columns([3, 2])

    with g1:
        fig, ax = plt.subplots(figsize=(6, 7))
        stayed_pts = base[base["churn_flag"] == 0]
        churned_pts = base[base["churn_flag"] == 1]
        ax.scatter(stayed_pts["longitude"], stayed_pts["latitude"], s=6, alpha=0.35, color="#bdbdbd", label="Stayed")
        ax.scatter(churned_pts["longitude"], churned_pts["latitude"], s=6, alpha=0.6, color=RED, label="Churned")
        ax.set_aspect(1.25)
        ax.set_title("Customers by location (California)", fontsize=11)
        ax.set_xlabel("Longitude")
        ax.set_ylabel("Latitude")
        ax.legend(markerscale=3)
        st.pyplot(fig)
        plt.close(fig)

    with g2:
        # Show the San Diego numbers as metrics, because it is the clearest geographic exception.
        st.subheader("San Diego")
        sd = base[base["city"] == "San Diego"]
        if sd.empty:
            st.info("San Diego is not in the current filters.")
        else:
            total_churned = base["churn_flag"].sum()
            st.metric("Customers", f"{len(sd):,}")
            st.metric("Churn rate", f"{sd['churn_flag'].mean() * 100:.1f}%")
            if total_churned > 0:
                st.metric("Share of all churn", f"{sd['churn_flag'].sum() / total_churned * 100:.1f}%")

            # Count how many San Diego churners named a better competitor offer, to show the reason is concentrated.
            sd_churned = filtered[(filtered["customer_status"] == "Churned") & (filtered["city"] == "San Diego")]
            if len(sd_churned) > 0:
                offer_share = (sd_churned["churn_reason"] == "Competitor made better offer").mean() * 100
                st.metric("Churned: 'competitor made better offer'", f"{offer_share:.1f}%")

    # Compare cities that have enough customers, and let the user choose the minimum, because small cities give unreliable rates.
    st.subheader("Churn rate by city")
    min_customers = st.number_input("Minimum customers per city", min_value=10, max_value=300, value=50, step=10)
    cities = base.groupby("city")["churn_flag"].agg(["count", "sum", "mean"])
    cities.columns = ["Customers", "Churned", "Churn rate (%)"]
    cities["Churn rate (%)"] = (cities["Churn rate (%)"] * 100).round(1)
    cities = cities[cities["Customers"] >= min_customers].sort_values("Churn rate (%)", ascending=False)

    if cities.empty:
        st.info("No city has enough customers with the current filters. Lower the minimum.")
    else:
        st.dataframe(cities, use_container_width=True)
        st.caption("Rates for cities with few customers are not reliable, so read them with care.")

 # Data & Notes tab
with tab_data:
    # Show the filtered table with a column picker, because the full table has 49 columns and is hard to read.
    st.subheader("Customer data")
    st.write(f"{len(filtered):,} customers match the current filters.")

    default_cols = ["customer_id", "city", "age", "contract", "internet_type", "tenure_in_months",
                    "monthly_charge", "paid_addons_count", "number_of_referrals", "customer_status", "churn_reason"]
    chosen = st.multiselect("Columns to show", list(filtered.columns), default=default_cols)

    if chosen:
        st.dataframe(filtered[chosen], use_container_width=True, height=400)

    # Let the user download the filtered table with all columns, so they can continue the analysis elsewhere.
    st.download_button("Download filtered data (CSV)",
                       data=filtered.to_csv(index=False).encode("utf-8"),
                       file_name="telecom_filtered.csv",
                       mime="text/csv")

    # Document the assumptions and limits inside the dashboard, because anyone using the numbers needs to know them.
    st.subheader("About the data and my assumptions")
    with st.expander("Read before using the numbers", expanded=False):
        st.markdown("""
- **Data source:** Telecom Customer Churn dataset from Maven Analytics. It describes a fictional telecom company in California (7,043 customers, Q2 2022).
- **Churn rate:** calculated without the 454 customers who joined this quarter, because they have not had a chance to leave yet.
- **Missing values:** empty cells in the phone, internet, and add-on columns mean the customer does not have that service. They were filled with labels such as "No Internet", not with averages.
- **Negative monthly charges:** 120 customers had a negative monthly charge. I kept them, set the value to empty, and flagged them. This is my assumption, since the data does not explain it. The churn rate did not change (28.37% vs 28.40%), but the average monthly charge moved by about 1.24.
- **Churn reasons:** these come from exit surveys, so they show what customers said, not necessarily the real cause.
- **Associations, not causes:** the charts show patterns in the data. They do not prove that a factor causes churn.
- **Small groups:** groups with fewer than 30 customers are hidden in the charts. Small groups that are shown have wider uncertainty.
- **Not in the data:** network quality, customer acquisition cost, and competitor information.
        """)