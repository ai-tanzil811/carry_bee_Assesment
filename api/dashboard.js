const ALLOWED_VIEWS = new Set([
    "dashboard_data_status",
    "dashboard_hub_weekly",
    "dashboard_daily_hub_productivity",
    "dashboard_week2_hold_reasons",
    "dashboard_held_order_outcomes",
    "dashboard_forecast_staffing",
]);

module.exports = async function handler(request, response) {
    if (request.method !== "GET") {
        response.setHeader("Allow", "GET");
        return response.status(405).json({ error: "Method not allowed." });
    }

    const view = request.query.view;
    if (typeof view !== "string" || !ALLOWED_VIEWS.has(view)) {
        return response.status(400).json({ error: "Unknown dashboard dataset." });
    }

    const supabaseUrl = process.env.SUPABASE_URL;
    const publishableKey = process.env.SUPABASE_PUBLISHABLE_KEY;
    if (!supabaseUrl || !publishableKey) {
        return response.status(503).json({
            error: "Dashboard data connection is not configured.",
        });
    }

    let endpoint;
    try {
        endpoint = new URL(
            "/rest/v1/" + encodeURIComponent(view) + "?select=*",
            supabaseUrl
        );
    } catch {
        return response.status(503).json({
            error: "Dashboard data connection is not configured.",
        });
    }

    try {
        const upstream = await fetch(endpoint, {
            headers: {
                apikey: publishableKey,
                Authorization: "Bearer " + publishableKey,
                "Accept-Profile": "public",
            },
        });

        if (!upstream.ok) {
            console.error("Supabase dashboard request failed:", upstream.status);
            return response.status(502).json({
                error: "Dashboard data could not be retrieved.",
            });
        }

        const data = await upstream.json();
        response.setHeader(
            "Cache-Control",
            "public, s-maxage=60, stale-while-revalidate=300"
        );
        return response.status(200).json(data);
    } catch (error) {
        console.error(
            "Supabase dashboard request failed:",
            error instanceof Error ? error.name : "UnknownError"
        );
        return response.status(502).json({
            error: "Dashboard data could not be retrieved.",
        });
    }
};
