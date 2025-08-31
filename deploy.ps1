# Azure Deployment Script for BloodChain AI (Windows PowerShell)

Write-Host "🚀 Starting BloodChain AI Azure Deployment..." -ForegroundColor Green

# Check if Azure CLI is available
try {
    $azVersion = az --version
    Write-Host "✅ Azure CLI found: $($azVersion[0])" -ForegroundColor Green
} catch {
    Write-Host "❌ Azure CLI not found. Please restart your computer after installation." -ForegroundColor Red
    Write-Host "Or use: 'C:\Program Files (x86)\Microsoft SDKs\Azure\CLI2\wbin\az.cmd' instead of 'az'" -ForegroundColor Yellow
    exit 1
}

# Login to Azure
Write-Host "🔐 Logging into Azure..." -ForegroundColor Yellow
az login

# Set variables
$RESOURCE_GROUP = "BloodChainAI-RG"
$LOCATION = "East US"
$APP_NAME = "bloodchain-ai-app"
$PLAN_NAME = "BloodChainAI-Plan"

# Create resource group
Write-Host "📦 Creating resource group..." -ForegroundColor Yellow
az group create --name $RESOURCE_GROUP --location $LOCATION

# Create app service plan
Write-Host "🏗️ Creating app service plan..." -ForegroundColor Yellow
az appservice plan create `
    --name $PLAN_NAME `
    --resource-group $RESOURCE_GROUP `
    --sku B1 `
    --is-linux

# Create web app
Write-Host "🌐 Creating web app..." -ForegroundColor Yellow
az webapp create `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --plan $PLAN_NAME `
    --runtime "PYTHON|3.9"

# Configure app settings
Write-Host "⚙️ Configuring app settings..." -ForegroundColor Yellow
az webapp config appsettings set `
    --resource-group $RESOURCE_GROUP `
    --name $APP_NAME `
    --settings `
    WEBSITES_PORT=5000 `
    FLASK_ENV=production `
    FLASK_DEBUG=0

# Deploy application
Write-Host "📤 Deploying application..." -ForegroundColor Yellow
az webapp up `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --runtime "PYTHON|3.9" `
    --sku B1

Write-Host "✅ Deployment complete!" -ForegroundColor Green
Write-Host "🌐 Your app is available at: https://$APP_NAME.azurewebsites.net" -ForegroundColor Cyan

# Show app status
Write-Host "📊 Checking app status..." -ForegroundColor Yellow
az webapp show --name $APP_NAME --resource-group $RESOURCE_GROUP --query "state" --output tsv
