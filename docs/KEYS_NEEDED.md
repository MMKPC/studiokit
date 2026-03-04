# Keys You Need

There are 4 keys required. Here is exactly where to get each one.

---

## 1. Gemini API Key (for Nano-Banana 2 image generation)

**Variable:** `GEMINI_API_KEY`

1. Go to [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click **Create API Key**
4. Copy the key into your `.env` file

Free tier available. No billing required to start.

---

## 2. GCP Project ID (for Stitch MCP)

**Variable:** `GCP_PROJECT_ID`

1. Go to [https://console.cloud.google.com](https://console.cloud.google.com)
2. Select or create a project
3. Copy the **Project ID** (not the project name) from the top dropdown
4. Enable the Stitch API: run `gcloud beta services enable stitch.googleapis.com --project=YOUR_PROJECT_ID`

**Requirements:**
- Billing must be enabled on the project
- You must have Owner or Editor role

---

## 3. Stitch API Key (optional — alternative to gcloud OAuth)

**Variable:** `STITCH_API_KEY`

If you already have gcloud configured and authenticated, you can skip this.

For API key auth:
1. Go to [https://stitch.withgoogle.com](https://stitch.withgoogle.com)
2. Navigate to API settings
3. Generate a key

Or use gcloud OAuth (recommended): run `npx @_davideast/stitch-mcp init`

---

## 4. 21st.dev Magic API Key (for production component generation)

**Variable:** `TWENTY_FIRST_API_KEY`

1. Go to [https://21st.dev/magic/console](https://21st.dev/magic/console)
2. Sign up or log in
3. Generate a new API key
4. Copy it into your `.env` file

Free tier available for testing.
