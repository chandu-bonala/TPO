# Google Cloud Deployment Guide for TNP System

## Prerequisites

1. **Google Cloud Account**: Make sure you have a Google Cloud account
2. **Google Cloud SDK**: Install the gcloud CLI tool
3. **Firebase Project**: Your project "plant-ec218" should be ready

## Step 1: Install Google Cloud SDK

Download and install from: https://cloud.google.com/sdk/docs/install

## Step 2: Authentication

```bash
# Login to Google Cloud
gcloud auth login

# Set your project
gcloud config set project plant-ec218

# Enable required APIs
gcloud services enable appengine.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable firestore.googleapis.com
```

## Step 3: Initialize App Engine

```bash
# Initialize App Engine (if not already done)
gcloud app create --region=us-central1

# Note: Choose the region closest to your users
# Available regions: us-central1, us-east1, europe-west1, asia-northeast1, etc.
```

## Step 4: Deploy the Application

```bash
# Navigate to your project directory
cd "C:\Users\HP\OneDrive\Desktop\Result-Analysis"

# Deploy to Google Cloud
gcloud app deploy app.yaml --quiet

# Deploy will take 2-5 minutes
```

## Step 5: Access Your Application

After successful deployment:

```bash
# Open your app in browser
gcloud app browse

# Your app will be available at:
# https://plant-ec218.uc.r.appspot.com
```

## Configuration Files Created

1. **app.yaml** - App Engine configuration
2. **main.py** - Production entry point
3. **requirements_production.txt** - Production dependencies

## Environment Variables (Optional)

If you need to set environment variables:

```bash
# Set environment variables
gcloud app deploy --set-env-vars KEY1=value1,KEY2=value2
```

## Monitoring and Logs

```bash
# View logs
gcloud app logs tail -s default

# View in Cloud Console
# Go to: https://console.cloud.google.com/appengine
```

## Custom Domain (Optional)

To use your own domain:

1. Go to App Engine > Settings > Custom Domains
2. Add your domain and verify ownership
3. Update DNS records as instructed

## Security Notes

- HTTPS is enforced automatically
- Firebase authentication is already configured
- Security headers are added in production

## Troubleshooting

1. **Deployment fails**: Check `gcloud app logs tail`
2. **Firebase issues**: Ensure serviceAccount.json is included
3. **Memory issues**: Increase instance class in app.yaml

## Cost Optimization

- App Engine automatically scales
- No traffic = no charges (beyond free tier)
- Monitor usage in Cloud Console

## Updates

To update your app:

```bash
# Make changes to your code
# Then redeploy
gcloud app deploy
```

Your TNP system will be live at: **https://plant-ec218.uc.r.appspot.com**
