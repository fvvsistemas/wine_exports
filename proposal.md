# Proposal: Empty State Handling for Wine Exports Dashboard

## Intent
Add graceful handling for empty filter results so the dashboard shows helpful messages instead of errors or confusing empty states.

## Problem
The current dashboard allows filtering by year and country, but when filters return no data:
- Metrics show 0 or empty (not user-friendly)
- Tab 2 pivot table fails or shows errors
- Charts break or render emptily
- No user feedback explaining what happened

## Scope
- **In**: Guard clause after filtering, before rendering metrics/charts/tables
- **Out**: Data source changes, new charts, database connections

## Approach
1. Check if filtered DataFrame is empty after applying filters
2. Show informative message with st.warning() instead of broken UI
3. Use early return to prevent chart/table rendering

## Capabilities
- Empty state handling → spec: empty-state-handling
- Warning message UI → spec: warning-message

## Success Criteria
- Dashboard displays "No data matches current filters" when empty
- No Python errors in logs
- Metrics show dashes or "N/A" gracefully
- Charts and tables render only with valid data

## Risk Assessment
- **Risk**: Low — no data changes, just adds guards
- **Impact**: User experience improvement
- **Rollback**: Simple — remove the guard code

## Stakeholders
- Business users viewing export data
- Analysts filtering by year/country