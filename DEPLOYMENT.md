# Deploying to Google Cloud (Cloud Run + Cloud SQL)

Follow these steps **in order**. Each section tells you what to do and gives the exact command to run.

---

## Step 1 — Create a GCP Account

1. Go to https://cloud.google.com/free
2. Sign in with your Google account
3. Follow the prompts — you get **$300 free credit**
4. Billing is required but you won't be charged until credit runs out

---

## Step 2 — Install the `gcloud` CLI

On **macOS**, run this in your terminal:

```bash
brew install --cask google-cloud-sdk
```

If you don't have Homebrew:
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Then verify:
```bash
gcloud --version
```

---

## Step 3 — Log in and Create a Project

```bash
# Log in to your Google account
gcloud auth login

# Create a new project (pick any unique ID, e.g. cs348-movie-tracker-abc123)
gcloud projects create cs348-movie-tracker --name="CS348 Movie Tracker"

# Set it as your active project
gcloud config set project cs348-movie-tracker

# Link billing account (required for Cloud SQL)
# Find your billing account ID:
gcloud billing accounts list

# Then link it (replace BILLING_ACCOUNT_ID with the ID from above):
gcloud billing projects link cs348-movie-tracker --billing-account=BILLING_ACCOUNT_ID
```

---

## Step 4 — Enable Required APIs

```bash
gcloud services enable \
  run.googleapis.com \
  sqladmin.googleapis.com \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com
```

This takes ~1–2 minutes.

---

## Step 5 — Create a Cloud SQL PostgreSQL Instance

```bash
gcloud sql instances create movie-tracker-db \
  --database-version=POSTGRES_15 \
  --tier=db-f1-micro \
  --region=us-central1 \
  --storage-size=10GB \
  --storage-type=SSD
```

> **Note**: This takes 3–5 minutes. `db-f1-micro` is the smallest (cheapest) tier.

---

## Step 6 — Create the Database and User

```bash
# Create the database
gcloud sql databases create movie_tracker --instance=movie-tracker-db

# Create a user (choose a strong password)
gcloud sql users create appuser \
  --instance=movie-tracker-db \
  --password=YOUR_STRONG_PASSWORD_HERE
```

---

## Step 7 — Load Schema and Seed Data

```bash
# Connect to the Cloud SQL instance
gcloud sql connect movie-tracker-db --user=appuser --database=movie_tracker

# Once connected, run these SQL commands (paste each block):
# (Copy the contents of schema.sql, paste, press Enter)
# (Copy the contents of seed.sql, paste, press Enter)
# Type \q to exit
```

Or, run files directly (if you have the Cloud SQL Auth Proxy, which gcloud installs):
```bash
# Get your instance connection name
gcloud sql instances describe movie-tracker-db --format="value(connectionName)"
# Output looks like: cs348-movie-tracker:us-central1:movie-tracker-db
```

---

## Step 8 — Create Artifact Registry for Docker Images

```bash
gcloud artifacts repositories create movie-tracker-repo \
  --repository-format=docker \
  --location=us-central1 \
  --description="Movie Tracker Docker images"

# Authenticate Docker with GCP
gcloud auth configure-docker us-central1-docker.pkg.dev
```

---

## Step 9 — Build and Push the Docker Image

From the `cs348-project-stage2/` directory:

```bash
cd /Users/shripadakumalla/Downloads/project_stage_2/cs348-project-stage2

gcloud builds submit \
  --tag us-central1-docker.pkg.dev/cs348-movie-tracker/movie-tracker-repo/movie-tracker:latest
```

This uploads your code to GCP and builds the Docker image in the cloud (~2–3 minutes).

---

## Step 10 — Deploy to Cloud Run

```bash
# Get your instance connection name first (from Step 7)
INSTANCE_CONNECTION_NAME=$(gcloud sql instances describe movie-tracker-db --format="value(connectionName)")

gcloud run deploy movie-tracker \
  --image=us-central1-docker.pkg.dev/cs348-movie-tracker/movie-tracker-repo/movie-tracker:latest \
  --region=us-central1 \
  --platform=managed \
  --allow-unauthenticated \
  --add-cloudsql-instances=$INSTANCE_CONNECTION_NAME \
  --set-env-vars="CLOUD_SQL_INSTANCE=$INSTANCE_CONNECTION_NAME,DB_NAME=movie_tracker,DB_USER=appuser,DB_PASSWORD=YOUR_STRONG_PASSWORD_HERE"
```

After ~1 minute, you'll get a URL like:
```
https://movie-tracker-XXXXXXX-uc.a.run.app
```

**That's your live app!** Open it in a browser to verify everything works.

---

## Step 11 — Update Your README

Add this to the top of `README.md`:
```
## Live Demo
URL: https://movie-tracker-XXXXXXX-uc.a.run.app
```

---

## Teardown (after your demo — to avoid charges)

```bash
# Delete Cloud SQL instance (this is what costs money)
gcloud sql instances delete movie-tracker-db

# Cloud Run is free when idle, but you can delete it too:
gcloud run services delete movie-tracker --region=us-central1
```

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `permission denied` on Cloud SQL | Make sure Cloud Run service account has `Cloud SQL Client` role |
| App crashes on startup | Check logs: `gcloud run services logs read movie-tracker --region=us-central1` |
| `connection refused` to DB | Verify `CLOUD_SQL_INSTANCE` env var matches output of `gcloud sql instances describe` |
| Billing not enabled | Go to console.cloud.google.com → Billing |
