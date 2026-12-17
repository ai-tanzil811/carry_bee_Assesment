# Assumptions and Gaps

- Use the repository assessment brief as the source of truth for dates, operating days, attempt semantics, and capacity rules.
- No salary workbook/tab or standalone rules dataset was present during repository discovery. Do not estimate missing salary, allowance, or policy rates without clearly marking the estimate and obtaining approval.
- Only `costs.csv` from the described cost sheet is currently available. Confirm whether the missing salary and rules data can be supplied before calculating complete unit economics, staffing cost, or budget ROI.
- The user selected proceeding with non-cost analysis while leaving cost-dependent conclusions blocked. Q6 and the cost-dependent parts of Q8/Q9 remain blocked until complete source inputs or explicit approved rates are provided.
- The supplied CSVs are retained as raw source files; any future cleaning or transformations must be reproducible and stored outside `data/raw/`.
- The assessment dashboard must open without login, so only hub/day/week aggregates are granted anonymous read access through views in `public`. The source tables remain private, and the browser/API never receives a service-role key.
- The dashboard aggregates are not final results until the six source datasets are imported and the views are checked against independent SQL/Python outputs.
