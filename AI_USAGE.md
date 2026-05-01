# AI Usage (CS348 Stage 3 disclosure)

## Tools used

- I used claude and gemini.

## Tasks the AI assisted with

- Debugging a psycopg2 connection error when the app was first run locally (wrong default username in `database.py`).
- Helped figure out the correct `set_session` syntax for setting the isolation level in psycopg2 when implementing the Stage 3 transaction.
- Assisted with deploying the app to Google Cloud — specifically setting up Cloud Run, Cloud SQL, and configuring the Unix socket connection between them. I had not done GCP deployment before and used AI to walk through the `gcloud` CLI commands and troubleshoot a Cloud SQL Auth Proxy issue.
- Minor help formatting the report page HTML table layout.
- Help writing code snippets.
- I was not familiar with Flask, so I used AI to generate code snippets for the routes and HTML templates.
- AI also assisted with writing the README.
- Commented my code to make it readable.

## How outputs were verified or changed

- All SQL queries were typed by me even if I used claude or gemini for help with code snippers so that I can verify what the code is. I also tested manually against the local PostgreSQL database to make sure it works as expected.
- For the GCP deployment, I ran each command myself, checked the Cloud Run logs when the first deploy failed, and verified the live app manually by clicking through all pages.
- I experimented with the code the AI gave for Flask routes and HTML templates and modified them to fit my needs, as well as understood them so that I can explain it in the demo, and for my own sake as well.
