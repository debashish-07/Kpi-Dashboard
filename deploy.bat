@echo off
REM ERP KPI Dashboard v2.0 - One-Click Deployment Script (Windows)
REM Choose your deployment platform

cls
echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║     ERP KPI Dashboard v2.0 - One-Click Deployment (Windows)    ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.
echo Choose your deployment platform:
echo.
echo 1. Vercel (Recommended - 2 minutes)
echo 2. Netlify (3 minutes)
echo 3. AWS S3 + CloudFront (10 minutes)
echo 4. Traditional Server (5 minutes)
echo 5. View Deployment Instructions
echo 6. Exit
echo.
set /p choice="Enter your choice (1-6): "

if "%choice%"=="1" goto vercel
if "%choice%"=="2" goto netlify
if "%choice%"=="3" goto aws
if "%choice%"=="4" goto traditional
if "%choice%"=="5" goto instructions
if "%choice%"=="6" goto end
echo Invalid choice. Please try again.
goto start

:vercel
cls
echo.
echo Deploying to Vercel...
echo.
echo Step 1: Installing Vercel CLI...
call npm install -g vercel
echo.
echo Step 2: Deploying to production...
echo This will open a browser for authentication.
call vercel --prod
echo.
echo ✓ Deployment to Vercel complete!
echo Your app will be available at: https://your-project.vercel.app
pause
goto end

:netlify
cls
echo.
echo Deploying to Netlify...
echo.
echo Step 1: Installing Netlify CLI...
call npm install -g netlify-cli
echo.
echo Step 2: Deploying to production...
call netlify deploy --prod --dir=dist
echo.
echo ✓ Deployment to Netlify complete!
echo Your app will be available at: https://your-site.netlify.app
pause
goto end

:aws
cls
echo.
echo Deploying to AWS S3 + CloudFront...
echo.
echo Prerequisites:
echo   - AWS CLI installed and configured
echo   - S3 bucket created
echo   - CloudFront distribution configured
echo.
set /p bucket_name="Enter your S3 bucket name: "
echo.
echo Step 1: Uploading build files to S3...
call aws s3 sync dist/ s3://%bucket_name%/ ^
  --delete ^
  --cache-control "max-age=31536000,public" ^
  --exclude "index.html"
echo.
echo Step 2: Uploading index.html with no-cache headers...
call aws s3 cp dist/index.html s3://%bucket_name%/index.html ^
  --cache-control "no-cache,no-store,must-revalidate" ^
  --content-type "text/html"
echo.
echo ✓ Deployment to AWS S3 complete!
echo CloudFront will update in ~60 seconds
echo Check your CloudFront distribution for the URL
pause
goto end

:traditional
cls
echo.
echo Deploying to Traditional Server...
echo.
set /p server_addr="Enter server address (user@server.com): "
set /p remote_path="Enter remote path (/var/www/kpi-dashboard): "
echo.
echo Step 1: Uploading files to server...
call scp -r dist/* %server_addr%:%remote_path%/
echo.
echo Step 2: Server-side configuration
echo.
echo SSH into your server and run:
echo   ssh %server_addr%
echo.
echo Then configure Nginx/Apache and start Flask API:
echo   cd %remote_path%
echo   python backend_api.py  # or
echo   gunicorn -w 4 -b 0.0.0.0:5000 backend_api:app
echo.
echo ✓ Files uploaded to server!
echo Complete server configuration as shown above
pause
goto end

:instructions
cls
type DEPLOYMENT_INSTRUCTIONS.txt
pause
goto start

:start
cls
goto vercel

:end
cls
echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║                Deployment Complete                             ║
echo ║                                                                ║
echo ║  For more information, see: DEPLOYMENT_INSTRUCTIONS.txt        ║
echo ║  Check status at: DEPLOYMENT_CHECKLIST.md                      ║
echo ║                                                                ║
echo ║  System Version:  2.0                                          ║
echo ║  Status:          ✓ Ready for Production                       ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.
pause
