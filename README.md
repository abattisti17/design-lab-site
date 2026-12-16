# design-lab-site

Source for designlab.fyi (Design Strategy Lab LLC).

- Site files live in `designlab_html/`.
- Every push to `main` that touches `designlab_html/` uploads it to Electric Embers (`/home/<user>/designlab_html`) via GitHub Actions.
- To redeploy without a change: Actions tab > "Deploy to Electric Embers" > Run workflow.
- Deploys only upload. Deleting a file here does not delete it on the server.

Required repo secrets: `SFTP_HOST`, `SFTP_USERNAME`, `SFTP_PASSWORD`, `SFTP_PATH`.

## Go links
Tracking links for campaigns and experiments (`designlab.fyi/go/<slug>/`). Registry in `golinks.csv`, built by `tools/build_golinks.py`. How to add and read them: `GOLINKS.md`.

## Search report
`.github/workflows/search-report.yml` runs `tools/search_report.py` every Monday (or from the Actions tab) and saves Google Search Console and Bing Webmaster numbers to `reports/latest.md` on the `search-reports` branch. Optional repo secrets: `GSC_SERVICE_ACCOUNT_JSON` (whole service account key file) and `BING_WEBMASTER_API_KEY`. Missing secrets are reported, not fatal.
