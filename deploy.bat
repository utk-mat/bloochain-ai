@echo off
echo 🚀 Starting BloodChain AI Azure Deployment...

REM Check if Azure CLI is available
az --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Azure CLI not found. Please restart your computer after installation.
    echo Or use: "C:\Program Files (x86)\Microsoft SDKs\Azure\CLI2\wbin\az.cmd" instead of "az"
    pause
    exit /b 1
)

echo ✅ Azure CLI found!

REM Login to Azure
echo 🔐 Logging into Azure...
az login

REM Set variables
set RESOURCE_GROUP=BloodChainAI-RG
set LOCATION=East US
set APP_NAME=bloodchain-ai-app
set PLAN_NAME=BloodChainAI-Plan

REM Create resource group
echo 📦 Creating resource group...
az group create --name %RESOURCE_GROUP% --location "%LOCATION%"

REM Create app service plan
echo 🏗️ Creating app service plan...
az appservice plan create --name %PLAN_NAME% --resource-group %RESOURCE_GROUP% --sku B1 --is-linux

REM Create web app
echo 🌐 Creating web app...
az webapp create --name %APP_NAME% --resource-group %RESOURCE_GROUP% --plan %PLAN_NAME% --runtime "PYTHON|3.9"

REM Configure app settings
echo ⚙️ Configuring app settings...
az webapp config appsettings set --resource-group %RESOURCE_GROUP% --name %APP_NAME% --settings WEBSITES_PORT=5000 FLASK_ENV=production FLASK_DEBUG=0

REM Deploy application
echo 📤 Deploying application...
az webapp up --name %APP_NAME% --resource-group %RESOURCE_GROUP% --runtime "PYTHON|3.9" --sku B1

echo ✅ Deployment complete!
echo 🌐 Your app is available at: https://%APP_NAME%.azurewebsites.net

REM Show app status
echo 📊 Checking app status...
az webapp show --name %APP_NAME% --resource-group %RESOURCE_GROUP% --query "state" --output tsv

pause
