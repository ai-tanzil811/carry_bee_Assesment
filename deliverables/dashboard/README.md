# Vercel dashboard deployment

The dashboard is a static HTML page served by Vercel with a same-origin serverless API route. The route can read only the six allowlisted aggregate views in `public`; it does not expose a service-role key or raw table access.

## Configure Vercel

1. Import the repository into Vercel and use the repository root as the project root.
2. Set these server-side environment variables for the deployment:
   - `SUPABASE_URL`: `https://idzvwyffmfngnuqohbkb.supabase.co`
   - `SUPABASE_PUBLISHABLE_KEY`: the project's publishable API key from Supabase.
3. Deploy. The root `vercel.json` serves `deliverables/dashboard/` as static output. The API endpoint is `/api/dashboard?view=<allowlisted-view>`.

The publishable key is intended for public applications. Never place a `service_role` or secret key in this project or Vercel client-side environment variables.

## Data requirements

The Supabase views are read-only and contain hub/day/week aggregates only. The `assessment_raw` tables remain private. Until source CSVs have been imported, the dashboard displays an empty-data state. Cost per delivered order remains unavailable until the missing salary and rules inputs are provided and validated.

## Allowed API views

- `dashboard_data_status`
- `dashboard_hub_weekly`
- `dashboard_daily_hub_productivity`
- `dashboard_week2_hold_reasons`
- `dashboard_held_order_outcomes`
- `dashboard_forecast_staffing`
