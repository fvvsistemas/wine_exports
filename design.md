# Design: Empty State Handling for Wine Exports Dashboard

## Files Changed
- `app.py` — Add empty state guard after filtering

## Approach

### Decision 1: Guard Location
**Option**: Check for empty DataFrame immediately after applying both filters
**Chosen**: After line 38 (after both filters applied)
**Rationale**: Single check covers all edge cases — metrics, charts, tables all use the same filtered df

### Decision 2: Empty State Display
**Option A**: Show error with st.error()
**Option B**: Show warning with st.warning()
**Option C**: Show info with st.info()
**Chosen**: Option B — st.warning() is友好但不 scary; user can still interact with filters
**Rationale**: Warning is appropriate level — data isn't "wrong", just filtered to zero results

### Decision 3: Metrics Display
**Option A**: Show dashes "—"
**Option B**: Show "N/A"
**Option C**: Show 0
**Chosen**: Option B — "N/A" clearly communicates "not applicable" vs 0 which might look like real data

## Implementation Note
- Add check: `if df.empty:`
- Show warning with active filter context
- Use st.warning(f"No data matches filters: year={year_filter}, country={country_filter}")
- Return early to skip all rendering
- For metrics with data: keep existing logic (pandas handles empty gracefully for sum())

## Rationale
This is a defensive UX improvement — we're catching an edge case, not adding a feature. Simpler is better.