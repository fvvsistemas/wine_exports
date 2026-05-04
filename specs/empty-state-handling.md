# Spec: Empty State Handling

## Capability: empty-state-handling

### Scenario: Empty Filter Results
**Given** the user has applied a filter combination that returns no data
**When** the filtered DataFrame has zero rows
**Then** the dashboard shows a clear warning message
**And** the metrics section shows "N/A" for all values
**And** charts and tables are not rendered

### Scenario: Normal Data
**Given** the user has applied filters that return data
**When** the filtered DataFrame has at least one row
**Then** the dashboard displays all metrics normally
**And** charts render with the data
**And** tables display the data

## Capability: warning-message

### Scenario: Warning Message Display
**Given** empty filter results
**When** the empty state is detected
**Then** a warning message appears at the top of the dashboard
**And** the message says "No data matches current filters"
**And** the message includes the active filter values for context