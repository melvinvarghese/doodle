# Deployment & Analytics Setup Guide — Doodle

## 1. GitHub Pages Deployment
Your repository is already configured with `CNAME` (`doodle.melvinvarghese.in`).

When you are ready to publish:
1. Review your local changes in `D:\doodle`.
2. Commit and push to `main` (only when you decide you are ready to publish).
3. In GitHub **Settings → Pages**:
   - **Source:** Deploy from a branch (`main` / `/ (root)`).
   - **Custom domain:** `doodle.melvinvarghese.in`
   - **Enforce HTTPS:** Checked.

## 2. DNS Configuration (if not already set)
At your domain registrar for `melvinvarghese.in`, ensure a `CNAME` record exists:
- **Host / Name:** `doodle`
- **Target:** `melvinvarghese.github.io`

## 3. Google Analytics 4 (GA4) Setup
1. Create a free GA4 property at [analytics.google.com](https://analytics.google.com).
2. Copy your Measurement ID (format: `G-XXXXXXXXXX`).
3. Open `data/catalog.json` and paste it into `"ga4_id": "G-XXXXXXXXXX"`.
4. Run `python scripts\build.py` to add the GA4 snippet across all pages.
5. `assets/js/app.js` automatically fires a `file_download` event with `file_name`, `paper_size` (`A4` or `US Letter`), and `collection_name` whenever a visitor clicks any PDF download button.
