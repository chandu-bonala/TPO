@echo off
echo ===============================================
echo  Google Cloud Deployment for TNP System
echo ===============================================

echo Checking Google Cloud SDK...
gcloud --version
if %errorlevel% neq 0 (
    echo ERROR: Google Cloud SDK not found!
    echo Please install from: https://cloud.google.com/sdk/docs/install-sdk#windows
    pause
    exit /b 1
)

echo.
echo ===============================================
echo  IMPORTANT: Account Verification
echo ===============================================
echo Your Firebase project is: plant-ec218
echo Service Account: firebase-adminsdk-fbsvc@plant-ec218.iam.gserviceaccount.com
echo.
echo Please make sure you login with the Google account
echo that owns the Firebase project 'plant-ec218'
echo.
pause

echo.
echo Authenticating with Google Cloud...
gcloud auth login

echo.
echo Setting project to plant-ec218...
gcloud config set project plant-ec218

echo.
echo Enabling required APIs...
gcloud services enable appengine.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable firestore.googleapis.com

echo.
echo Checking App Engine status...
gcloud app describe >nul 2>&1
if %errorlevel% neq 0 (
    echo Creating App Engine application...
    gcloud app create --region=us-central1
)

echo.
echo Deploying application...
echo This may take 2-5 minutes...
gcloud app deploy app.yaml --quiet

if %errorlevel% equ 0 (
    echo.
    echo ===============================================
    echo  DEPLOYMENT SUCCESSFUL!
    echo ===============================================
    echo Your TNP system is live at:
    echo https://plant-ec218.uc.r.appspot.com
    echo.
    echo Opening in browser...
    gcloud app browse
) else (
    echo.
    echo ===============================================
    echo  DEPLOYMENT FAILED!
    echo ===============================================
    echo Please check the error messages above.
)

pause
