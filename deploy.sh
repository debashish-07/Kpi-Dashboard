#!/bin/bash
# One-Click Deployment Script - ERP KPI Dashboard v2.0
# Choose your deployment platform below

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║       ERP KPI Dashboard v2.0 - One-Click Deployment           ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "Choose your deployment platform:"
echo ""
echo "1. Vercel (Recommended - 2 minutes)"
echo "2. Netlify (3 minutes)"
echo "3. AWS S3 + CloudFront (10 minutes)"
echo "4. Traditional Server (5 minutes)"
echo "5. Exit"
echo ""
read -p "Enter your choice (1-5): " choice

case $choice in
  1)
    echo ""
    echo "Deploying to Vercel..."
    echo "Step 1: Installing Vercel CLI..."
    npm install -g vercel
    
    echo ""
    echo "Step 2: Deploying to production..."
    echo "This will open a browser for authentication."
    vercel --prod
    
    echo ""
    echo "✅ Deployment to Vercel complete!"
    echo "Your app will be available at: https://your-project.vercel.app"
    ;;
  
  2)
    echo ""
    echo "Deploying to Netlify..."
    echo "Step 1: Installing Netlify CLI..."
    npm install -g netlify-cli
    
    echo ""
    echo "Step 2: Deploying to production..."
    netlify deploy --prod --dir=dist
    
    echo ""
    echo "✅ Deployment to Netlify complete!"
    echo "Your app will be available at: https://your-site.netlify.app"
    ;;
  
  3)
    echo ""
    echo "Deploying to AWS S3 + CloudFront..."
    echo ""
    echo "Prerequisites:"
    echo "  • AWS CLI installed and configured"
    echo "  • S3 bucket created"
    echo "  • CloudFront distribution configured"
    echo ""
    read -p "Enter your S3 bucket name: " bucket_name
    
    echo ""
    echo "Step 1: Uploading build files to S3..."
    aws s3 sync dist/ s3://$bucket_name/ \
      --delete \
      --cache-control "max-age=31536000,public" \
      --exclude "index.html"
    
    echo ""
    echo "Step 2: Uploading index.html with no-cache headers..."
    aws s3 cp dist/index.html s3://$bucket_name/index.html \
      --cache-control "no-cache,no-store,must-revalidate" \
      --content-type "text/html"
    
    echo ""
    echo "✅ Deployment to AWS S3 complete!"
    echo "CloudFront will update in ~60 seconds"
    echo "Check your CloudFront distribution for the URL"
    ;;
  
  4)
    echo ""
    echo "Deploying to Traditional Server..."
    echo ""
    read -p "Enter server address (user@server.com): " server_addr
    read -p "Enter remote path (/var/www/kpi-dashboard): " remote_path
    
    echo ""
    echo "Step 1: Uploading files to server..."
    scp -r dist/* $server_addr:$remote_path/
    
    echo ""
    echo "Step 2: Server-side configuration"
    echo ""
    echo "SSH into your server and run:"
    echo "  ssh $server_addr"
    echo ""
    echo "Then configure Nginx/Apache and start Flask API:"
    echo "  cd $remote_path"
    echo "  python backend_api.py  # or"
    echo "  gunicorn -w 4 -b 0.0.0.0:5000 backend_api:app"
    
    echo ""
    echo "✅ Files uploaded to server!"
    echo "Complete server configuration as shown above"
    ;;
  
  5)
    echo "Exiting..."
    exit 0
    ;;
  
  *)
    echo "Invalid choice. Please enter 1-5."
    exit 1
    ;;
esac

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                Deployment Instructions Sent                    ║"
echo "║                                                                ║"
echo "║  For more information, see: DEPLOYMENT_INSTRUCTIONS.txt        ║"
echo "║  Check status at: DEPLOYMENT_CHECKLIST.md                      ║"
echo "╚════════════════════════════════════════════════════════════════╝"
