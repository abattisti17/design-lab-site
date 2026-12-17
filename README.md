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
`.github/workflows/search-report.yml` runs `tools/search_report.py` every Monday (or from the Actions tab) and saves Google Search Console and Bing Webmaster numbers to `reports/latest.md` in a separate private repo (default `<owner>/design-lab-search-reports`, or repo variable `REPORTS_REPO`). Nothing with numbers is written here or to this repo's public Actions logs. Repo secrets: `REPORTS_TOKEN` (fine-grained token, Contents read and write on the private repo only), `GSC_SERVICE_ACCOUNT_JSON` (whole service account key file) or, to sign in as your own Google account, `GSC_OAUTH_CLIENT_ID`, `GSC_OAUTH_CLIENT_SECRET` and `GSC_OAUTH_REFRESH_TOKEN`, `BING_WEBMASTER_API_KEY`. Without `REPORTS_TOKEN` the job saves nothing; a missing Google or Bing key is noted in the report.
