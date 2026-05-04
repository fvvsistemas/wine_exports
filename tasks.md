# Tasks: Empty State Handling

## Task 1: Add Empty State Guard

### 1.1: Check for Empty DataFrame
- [x] Add empty check after filtering (after line 38)
- [x] Code: `if df.empty:`
- Location: app.py, after line 38

### 1.2: Show Warning Message
- [x] Add st.warning() with filter context
- [x] Message: "No data matches current filters. Try different year or country."
- Location: app.py, same block as 1.1

### 1.3: Return Early
- [x] Add return or st.stop() to prevent rendering empty charts/tables
- [x] Ensures no error on empty DataFrame
- Location: app.py, same block as 1.1

## Task 2: Handle Empty Metrics Display

### 2.1: Update Metrics for Empty State
- [x] Change metric display to show "N/A" when empty
- [x] Modify lines 48, 51, 55 to use placeholder
- Location: app.py, lines 48-55