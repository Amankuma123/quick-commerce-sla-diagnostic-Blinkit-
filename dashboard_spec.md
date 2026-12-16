# Tableau Dashboard Specification

**Canvas:** 1200 × 768. **Target:** 90% SLA compliance in each city. All values are from the verified synthetic dataset.

## C1. Five worksheets

| Worksheet | Question answered | Chart type | Columns shelf | Rows shelf | Marks (colour) | Filters | Values shown |
|---|---|---|---|---|---|---|---|
| 1. SLA KPI | Are we meeting the target? | Big-number KPI with target reference | — | — | Compliance number: red below 90%, green at/above 90% | City, date range | Overall 84.26%; Bengaluru 84.92%; Mumbai 83.60%; target 90% |
| 2. Weekly trend | Is compliance improving? | Line chart | Project week | Compliance % | City; target reference line at 90% | City, date range | W1 86.51%, W2 85.52%, W3 83.73%, W4 81.26% |
| 3. Day-part | Which time window misses? | Horizontal bar chart | Compliance % | Day-part | Red below 90%, green at/above 90% | City, date range | Morning 92.19%; Midday 92.62%; Afternoon 92.83%; Evening 70.26%; Night 92.89% |
| 4. Cluster | Which clusters need attention? | Horizontal ranked bar chart | Compliance % | Cluster | Red below 90%, green at/above 90% | City, date range, Top-N parameter | Bengaluru Whitefield 74.46%; Koramangala 88.31%; Indiranagar 88.50%; HSR Layout 88.53%; Mumbai Lower Parel 83.43%; Andheri West 83.62%; Powai 83.66%; Bandra 83.72% |
| 5. Category | Which products are associated with misses? | Horizontal bar chart | Compliance % | Category | Red below 90%, green at/above 90% | City, date range | Fruits & Vegetables 80.07%; Ice Cream & Frozen 83.07%; Personal Care & Household 84.82%; Grocery & Staples 85.56%; Dairy & Bakery 85.95%; Snacks & Beverages 86.06% |

## C2. Interactivity and annotations

- **City filter:** single-select or multi-select City filter, applied to all five worksheets (all worksheets use the same cleaned city field).
- **Top-N parameter:** integer parameter, current value **5**, minimum **3**, maximum **8**. Cluster chart ranks clusters by **excess late orders** descending and displays the first N. Recompute excess late orders after the City filter is applied; show the selected N in the chart title.
- **Mark annotation (KPI):** “Overall compliance is 84.26%, 5.74 percentage points below the 90% target.” Refers to 84.26% overall compliance and 90% target.
- **Point annotation (line chart, Week 4):** “Week 4 closed at 81.26%, down 5.25 percentage points from Week 1 (86.51%).” Refers to Week 4 and Week 1 weekly compliance.
- **Area annotation (day-part chart, Evening):** “Evening (19:00–21:59) compliance is 70.26%; the other day-parts range from 92.19% to 92.89%.” Refers to Evening and the other four day-part bars.

## C3. Layout and refresh

Placement order on the 1200 × 768 canvas:

1. **Header and date range (1200 × 56):** title, synthetic-data notice, selected period and city filter; establishes context first.
2. **KPI strip (1200 × 112):** overall compliance, target, gap, delivered orders; gives the decision headline immediately.
3. **Weekly trend (760 × 250) and day-part (420 × 250):** show whether performance is worsening and when misses concentrate.
4. **Cluster ranking (760 × 280) and category ranking (420 × 280):** expose the actionable operational segments.
5. **Footer (1200 × 40):** definition, refresh timestamp and data limitations.

**Refresh recommendation:** Daily, after order records are finalized and quality checks pass. Real-time refresh is not justified for this diagnostic: it increases infrastructure/query cost and risks showing incomplete, unreconciled order cohorts; daily data is sufficient for the regional review cadence.

## Calculation and ranking notes

- SLA Compliance (%) = 100 * on-time delivered orders / total delivered orders.
- On-time means delivery_minutes <= 10.
- Cancelled orders are excluded from all SLA calculations.
- Excess late orders = segment late orders - (segment delivered orders * overall late rate).
- Overall late-rate benchmark = 3113 / 19772.
- Cluster Top-N ranking uses excess late orders in descending order.
- The weekly trend shows overall compliance when all cities are selected, with city-level lines available for comparison.
- The 90% target reference line remains fixed.
