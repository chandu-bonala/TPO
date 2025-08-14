# Manual Google Cloud Deployment Instructions

Since we're having issues with the gcloud CLI installation, here are two alternative approaches:

## Option 1: Install Google Cloud SDK Manually

1. **Download Google Cloud SDK:**
   - Go to: https://cloud.google.com/sdk/docs/install-sdk#windows
   - Download the installer for Windows
   - Run the installer and follow the setup wizard

2. **After installation, restart PowerShell and run:**
   ```powershell
   gcloud auth login
   gcloud config set project plant-ec218
   gcloud app deploy app.yaml --quiet
   ```

## Option 2: Use Google Cloud Console (Web Interface)

1. **Go to Google Cloud Console:**
   - Open: https://console.cloud.google.com
   - Select project: plant-ec218

2. **Enable App Engine:**
   - Go to App Engine > Dashboard
   - Click "Create Application"
   - Choose region: us-central1

3. **Deploy using Cloud Shell:**
   - Click the Cloud Shell icon (terminal icon) in the top right
   - Upload your files to Cloud Shell
   - Run deployment commands in Cloud Shell

## Option 3: Using Cloud Shell (Recommended)

1. **Open Cloud Shell:**
   - Go to: https://shell.cloud.google.com
   - Or click the terminal icon in Google Cloud Console

2. **Upload files to Cloud Shell:**
   ```bash
   # Create project directory
   mkdir tnp-system
   cd tnp-system
   
   # Upload files (use the upload button in Cloud Shell)
   # Upload: app.yaml, main.py, requirements_production.txt, serviceAccount.json
   # Upload: app_tnp_only.py, cgpa_calculator.py, templates/, static/
   ```

3. **Deploy from Cloud Shell:**
   ```bash
   gcloud config set project plant-ec218
   gcloud app deploy app.yaml --quiet
   ```

## Files Ready for Deployment:

✅ app.yaml - App Engine configuration
✅ main.py - Production entry point  
✅ requirements_production.txt - Dependencies
✅ app_tnp_only.py - Main TNP application
✅ serviceAccount.json - Firebase credentials
✅ templates/ - HTML templates
✅ static/ - CSS/JS files

## Your Live URL will be:
https://plant-ec218.uc.r.appspot.com

Choose the option that works best for you!
