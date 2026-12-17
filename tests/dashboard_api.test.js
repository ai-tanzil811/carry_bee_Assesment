const assert = require("node:assert/strict");
const handler = require("../api/dashboard.js");

async function callHandler(request) {
    const result = {
        headers: {},
        statusCode: 200,
        body: undefined,
        setHeader(name, value) {
            this.headers[name] = value;
        },
        status(code) {
            this.statusCode = code;
            return this;
        },
        json(body) {
            this.body = body;
            return this;
        },
    };
    await handler(request, result);
    return result;
}

async function main() {
    const originalUrl = process.env.SUPABASE_URL;
    const originalKey = process.env.SUPABASE_PUBLISHABLE_KEY;
    const originalFetch = global.fetch;

    try {
        delete process.env.SUPABASE_URL;
        delete process.env.SUPABASE_PUBLISHABLE_KEY;
        let response = await callHandler({ method: "POST", query: {} });
        assert.equal(response.statusCode, 405);

        response = await callHandler({ method: "GET", query: { view: "orders" } });
        assert.equal(response.statusCode, 400);

        response = await callHandler({
            method: "GET",
            query: { view: "dashboard_hub_weekly" },
        });
        assert.equal(response.statusCode, 503);

        process.env.SUPABASE_URL = "https://example.supabase.co";
        process.env.SUPABASE_PUBLISHABLE_KEY = "test-publishable-key";
        let requestedUrl;
        global.fetch = async (url, options) => {
            requestedUrl = String(url);
            assert.equal(options.headers.apikey, "test-publishable-key");
            assert.equal(options.headers["Accept-Profile"], "public");
            return {
                ok: true,
                status: 200,
                json: async () => [{ is_loaded: false }],
            };
        };

        response = await callHandler({
            method: "GET",
            query: { view: "dashboard_data_status" },
        });
        assert.equal(response.statusCode, 200);
        assert.deepEqual(response.body, [{ is_loaded: false }]);
        assert.equal(
            requestedUrl,
            "https://example.supabase.co/rest/v1/dashboard_data_status?select=*"
        );
        assert.match(response.headers["Cache-Control"], /s-maxage=60/);
    } finally {
        global.fetch = originalFetch;
        if (originalUrl === undefined) delete process.env.SUPABASE_URL;
        else process.env.SUPABASE_URL = originalUrl;
        if (originalKey === undefined) delete process.env.SUPABASE_PUBLISHABLE_KEY;
        else process.env.SUPABASE_PUBLISHABLE_KEY = originalKey;
    }

    console.log("Dashboard API tests passed.");
}

main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
});
