# Telecom Customer Churn Analysis

**Why do customers leave a telecom company, and who is most at risk?**

An end-to-end data analysis project: data cleaning, exploratory analysis, statistical tests, and an interactive dashboard.

**Live dashboard:** https://telecom-churn-dashboard-rosana-hossam.streamlit.app/

**Full analysis notebook:** [TelecomChurnAnalysisProject.ipynb](TelecomChurnAnalysisProject.ipynb)

**Author:** Rosana Hossam | [LinkedIn](https://www.linkedin.com/in/rosana-hossam)

![Dashboard overview](Images/dashboard_overview.png)

---

## 1. Business problem

A telecom company wants to know why it is losing customers. In this project I answer:

- Who is leaving, and when?
- Why do they say they are leaving?
- Is the company losing its most valuable customers?
- Which groups should a retention team focus on first?

## 2. Data

- **Source:** Telecom Customer Churn dataset from Maven Analytics (public domain). It describes a fictional telecom company in California in Q2 2022.
- **Size:** 7043 customers and 38 columns, plus a table with the population of each zip code.
- **Content:** demographics, location, services, contract and payment, charges and revenue, customer status (Stayed, Churned, Joined), and the reason for leaving.

## 3. Tools

Python, pandas, NumPy, SciPy, Matplotlib, Seaborn, Streamlit, Google Colab, VS Code, GitHub.

## 4. What I did

1. **Data understanding:** read the data dictionary, checked column types and categories.
2. **Data auditing:** looked for problems without changing anything: duplicates, missing values, inconsistent categories, negative values, outliers, and join problems.
3. **Data cleaning:** fixed what the audit found (details below).
4. **Exploratory analysis:** 7 parts covering KPIs, who leaves, why they leave, customer value, services, offers and referrals, demographics, and geography.
5. **Statistical tests:** chi-square tests and Cramer's V to check that the differences are real and not luck, plus 95% ranges for the key rates.
6. **Visualization and dashboard:** 10 charts, then a 6-tab Streamlit dashboard with filters.

### Cleaning decisions

- **No duplicates** were found (rows or customer IDs).
- **Empty cells were not errors.** Phone columns are empty for customers without phone service (682), internet columns for customers without internet (1526), and churn reasons for customers who did not leave (5174). I filled them with meaningful labels ("No Internet", "Not Churned") instead of averages. In the Offer column, the text "None" had been read as missing by pandas (3877 customers).
- **120 customers had a negative monthly charge.** I kept the customers, set the value to empty, and added a flag column. I tested the effect: the churn rate barely changed (28.37% vs 28.40%), but the average monthly charge moved by about 1.24, so I treat this as an assumption.
- **Most "outliers" were not real.** Dependents, refunds, and extra data charges are mostly zeros, so the IQR rule marks every non-zero value as an outlier. The real extreme values (heavy downloaders, customers with 8+ referrals) are valuable customers, so I kept them.
- **454 customers joined in this quarter.** They are kept in the data but excluded from the churn rate, because they have not had a chance to leave yet.
- **Total Revenue** matches the formula in the data dictionary for every row, and every zip code has population data.

## 5. Key findings

**Overall:** 28.4% of customers who had the chance to leave actually left (1869 of 6589). Churned customers were about 32% of the monthly billing.

**Who is leaving**
- **Contract type is the strongest pattern.** Month-to-Month customers churn at 51.7%, versus 10.9% for One Year and 2.6% for Two Year contracts. They are 49% of customers but 89% of all churn.
- **Most customers leave early.** Customers in their first year churn at 59.9%, falling to 28.7%, 20.4%, and 9.5% in later tenure groups. 55% of all churned customers left within their first year.
- **Fiber Optic customers churn the most:** 42.1%, versus 27.5% for Cable, 20.0% for DSL, and 8.4% for customers with no internet. Fiber is 45% of customers but 66% of churn.
- **The highest-risk group is Fiber + Month-to-Month:** 1796 customers (27% of all customers), 61.6% of them left, and they hold 59.2% of all churn.
- **Customers aged 60+** churn at 70.1% on Month-to-Month contracts, versus 42% to 47% for younger customers. On longer contracts there is no age difference.
- **Dependents matter:** customers with dependents churn at 6.9% versus 35.0% without. Married customers with dependents almost never leave (4.4%).
- **Gender makes no difference** (28.7% vs 28.1%, not statistically significant).

**What keeps customers**
- **Online Security and Premium Tech Support:** customers with them churn at about 15%, versus about 45% without.
- **More paid add-ons, less churn:** from about 61% with 0 or 1 add-on down to 5.1% with all 5. The pattern holds inside Month-to-Month customers, though it is weaker there.
- **Referrals:** customers with 4 or more referrals almost never leave (5.6% for 4 to 7 and 0.9% for 8 to 11, versus 36.1% for none). The pattern holds at every tenure level.

**Why they say they leave**
- **Competitors account for 45% of churn.** The top two reasons are better devices (16.7%) and a better offer (16.6%).
- **Price is smaller than expected:** "Price too high" is only 4.2%.
- **Attitude of support staff** accounts for 16.8% and is the clearest problem the company can fix internally.
- About **10%** of churn (moved, deceased, unknown) cannot be prevented.

**Geography**
- **San Diego is a clear exception:** 66.5% churn (185 of 278 customers), 9.9% of all churn from 4.2% of customers. 79% of its churned customers said a competitor made a better offer, versus about 10% elsewhere. Without San Diego, the company's churn rate would be 26.7%.

**A conclusion I corrected**
At first, churned customers looked like they pay more (74.62 vs 62.96 per month). When I compared customers inside each internet type, the difference disappeared: they pay the same or less. The gap came from the mix, because two thirds of churned customers are on the more expensive Fiber plan. I corrected my conclusion and the dashboard shows both views.

## 6. Selected charts

![Churn by contract](charts/01_churn_by_contract.png)

![Contract by internet type](charts/03_contract_by_internet_heatmap.png)

![Top churn reasons](charts/04_top_churn_reasons.png)

![San Diego](charts/09_san_diego.png)

## 7. Recommendations

These are ideas supported by the patterns above. They should be tested (for example with a controlled experiment) before being rolled out.

1. **Focus retention on Fiber customers on Month-to-Month contracts, especially in their first year,** for example with an incentive to move to a longer contract.
2. **Bundle Online Security and Premium Tech Support** for Month-to-Month internet customers, since customers with these services churn far less.
3. **Build a referral program.** Customers who refer 4 or more people almost never leave.
4. **Investigate the competitor offer in San Diego** and decide whether the company can match it.
5. **Review support staff attitude,** the most fixable reason customers gave.
6. **Watch older customers on Month-to-Month contracts,** a high-risk group on its own.

## 8. Limitations

- The data is **fictional and from California.** It should not be read as the behavior of any real market. In markets where prepaid plans dominate, churn is defined and measured differently, so the method would need adjusting.
- All findings are **associations, not proven causes.** Loyal customers may buy more services and refer more people, rather than the other way around.
- **Churn reasons come from exit surveys,** so they show what customers said.
- Offers are tied to how long a customer has been with the company, so offers cannot be judged by their churn rates alone.
- The data is **one quarter (a snapshot).** It has no time series, and no network quality, customer acquisition cost, or competitor information.
- 120 negative monthly charges were handled with an assumption (see cleaning decisions).

## 9. Dashboard

The dashboard has 6 tabs: Overview, Churn Drivers, Reasons, Customer Segments, Geography, and Data & Notes. It has filters for contract, internet type, and age group, and every number and chart updates with them. Small groups (under 30 customers) are hidden in the charts.

![Churn drivers](Images/dashboard_drivers.png)

## 10. Repository structure

```
telecom-churn-dashboard/
    app.py                            Streamlit dashboard
    requirements.txt                  Python libraries
