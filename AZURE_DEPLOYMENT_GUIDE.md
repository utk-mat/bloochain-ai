# 🚀 Azure Deployment Guide for BloodChain AI

## 📋 Prerequisites

1. **Azure Account** - Free tier or paid subscription
2. **Azure CLI** - Install from https://docs.microsoft.com/en-us/cli/azure/install-azure-cli
3. **Git** - For version control
4. **Python 3.8+** - For local testing

## 🏗️ Azure Services We'll Use

1. **Azure App Service** - Web application hosting
2. **Azure Container Registry** - Docker image storage
3. **Azure Database for PostgreSQL** - Database (optional)
4. **Azure Key Vault** - Secrets management
5. **Azure Application Insights** - Monitoring

## 📁 Project Structure for Deployment

```
BloodChain-AI/
├── app/
│   ├── app.py                 # Main Flask application
│   ├── blockchain/
│   │   └── blood_chain.py     # Blockchain implementation
│   ├── templates/
│   │   └── index.html         # Frontend
│   ├── static/
│   │   └── css/               # Stylesheets
│   └── data/
│       └── Hackathon Data.csv # Your dataset
├── requirements.txt           # Python dependencies
├── Dockerfile                # Container configuration
├── .dockerignore             # Docker ignore file
├── azure-deploy.sh           # Deployment script
├── azure-config.json         # Azure configuration
└── README.md                 # Project documentation
```

## 🔧 Step 1: Prepare Your Application

### 1.1 Create requirements.txt
```bash
# In your project root
pip freeze > requirements.txt
```

### 1.2 Create Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Run the application
CMD ["python", "app.py"]
```

### 1.3 Create .dockerignore
```
__pycache__
*.pyc
*.pyo
*.pyd
.Python
env
pip-log.txt
pip-delete-this-directory.txt
.tox
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
*.log
.git
.mypy_cache
.pytest_cache
.hypothesis
.DS_Store
```

## 🚀 Step 2: Azure CLI Setup

### 2.1 Login to Azure
```bash
az login
```

### 2.2 Set Subscription (if you have multiple)
```bash
az account set --subscription "Your-Subscription-Name"
```

### 2.3 Create Resource Group
```bash
az group create --name BloodChainAI-RG --location "East US"
```

## 🏗️ Step 3: Create Azure Resources

### 3.1 Create App Service Plan
```bash
az appservice plan create \
    --name BloodChainAI-Plan \
    --resource-group BloodChainAI-RG \
    --sku B1 \
    --is-linux
```

### 3.2 Create Web App
```bash
az webapp create \
    --name bloodchain-ai-app \
    --resource-group BloodChainAI-RG \
    --plan BloodChainAI-Plan \
    --runtime "PYTHON|3.9"
```

### 3.3 Configure App Settings
```bash
az webapp config appsettings set \
    --resource-group BloodChainAI-RG \
    --name bloodchain-ai-app \
    --settings \
    WEBSITES_PORT=5000 \
    FLASK_ENV=production \
    FLASK_DEBUG=0
```

## 📦 Step 4: Deploy Your Application

### 4.1 Method 1: Direct Deploy (Recommended)
```bash
# Navigate to your project directory
cd BloodChain-AI

# Deploy using Azure CLI
az webapp up \
    --name bloodchain-ai-app \
    --resource-group BloodChainAI-RG \
    --runtime "PYTHON|3.9" \
    --sku B1
```

### 4.2 Method 2: Using Git Deployment
```bash
# Initialize git repository
git init
git add .
git commit -m "Initial deployment"

# Add Azure remote
az webapp deployment source config-local-git \
    --name bloodchain-ai-app \
    --resource-group BloodChainAI-RG

# Deploy
git remote add azure <git-url-from-previous-command>
git push azure master
```

### 4.3 Method 3: Using Docker (Advanced)
```bash
# Create Container Registry
az acr create \
    --name bloodchainregistry \
    --resource-group BloodChainAI-RG \
    --sku Basic

# Build and push Docker image
az acr build --registry bloodchainregistry --image bloodchain-ai .

# Deploy to App Service
az webapp config container set \
    --name bloodchain-ai-app \
    --resource-group BloodChainAI-RG \
    --docker-custom-image-name bloodchainregistry.azurecr.io/bloodchain-ai:latest
```

## 🔐 Step 5: Security & Configuration

### 5.1 Add Environment Variables
```bash
az webapp config appsettings set \
    --resource-group BloodChainAI-RG \
    --name bloodchain-ai-app \
    --settings \
    SECRET_KEY="your-secret-key-here" \
    DATABASE_URL="your-database-url" \
    AZURE_STORAGE_CONNECTION_STRING="your-storage-connection-string"
```

### 5.2 Enable HTTPS
```bash
az webapp update \
    --name bloodchain-ai-app \
    --resource-group BloodChainAI-RG \
    --https-only true
```

## 📊 Step 6: Monitoring & Logs

### 6.1 Enable Application Insights
```bash
az monitor app-insights component create \
    --app bloodchain-ai-insights \
    --location "East US" \
    --resource-group BloodChainAI-RG \
    --application-type web

# Connect to your web app
az webapp config appsettings set \
    --resource-group BloodChainAI-RG \
    --name bloodchain-ai-app \
    --settings \
    APPINSIGHTS_INSTRUMENTATIONKEY="your-instrumentation-key"
```

### 6.2 View Logs
```bash
# View real-time logs
az webapp log tail \
    --name bloodchain-ai-app \
    --resource-group BloodChainAI-RG

# Download logs
az webapp log download \
    --name bloodchain-ai-app \
    --resource-group BloodChainAI-RG
```

## 🌐 Step 7: Custom Domain (Optional)

### 7.1 Add Custom Domain
```bash
az webapp config hostname add \
    --webapp-name bloodchain-ai-app \
    --resource-group BloodChainAI-RG \
    --hostname "your-domain.com"
```

### 7.2 Configure SSL Certificate
```bash
# Upload your SSL certificate
az webapp config ssl upload \
    --certificate-file "path/to/certificate.pfx" \
    --certificate-password "your-password" \
    --name bloodchain-ai-app \
    --resource-group BloodChainAI-RG
```

## 🔄 Step 8: Continuous Deployment

### 8.1 GitHub Actions (Recommended)
Create `.github/workflows/azure-deploy.yml`:

```yaml
name: Deploy to Azure
on:
  push:
    branches: [ main ]

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    
    - name: Deploy to Azure
      uses: azure/webapps-deploy@v2
      with:
        app-name: 'bloodchain-ai-app'
        publish-profile: ${{ secrets.AZURE_WEBAPP_PUBLISH_PROFILE }}
        package: .
```

## 📈 Step 9: Scaling (Optional)

### 9.1 Auto-scaling
```bash
az monitor autoscale create \
    --resource-group BloodChainAI-RG \
    --resource bloodchain-ai-app \
    --resource-type Microsoft.Web/sites \
    --name BloodChainAI-AutoScale \
    --min-count 1 \
    --max-count 10 \
    --count 1
```

### 9.2 Scale Rules
```bash
az monitor autoscale rule create \
    --autoscale-name BloodChainAI-AutoScale \
    --resource-group BloodChainAI-RG \
    --scale out 2 \
    --condition "Percentage CPU > 70 avg 5m"
```

## 🧪 Step 10: Testing Your Deployment

### 10.1 Health Check
```bash
curl https://bloodchain-ai-app.azurewebsites.net/health
```

### 10.2 Load Testing
```bash
# Install Apache Bench
sudo apt-get install apache2-utils

# Run load test
ab -n 1000 -c 10 https://bloodchain-ai-app.azurewebsites.net/
```

## 💰 Cost Optimization

### 11.1 Free Tier Usage
- Use F1 (Free) tier for development
- B1 (Basic) tier for production (~$13/month)
- Consider reserved instances for long-term use

### 11.2 Resource Cleanup
```bash
# Delete resource group (removes all resources)
az group delete --name BloodChainAI-RG --yes
```

## 🚨 Troubleshooting

### Common Issues:

1. **Port Configuration**
   - Ensure `WEBSITES_PORT=5000` is set
   - Check if Flask app listens on `0.0.0.0:5000`

2. **Dependencies**
   - Verify all packages in `requirements.txt`
   - Check for system dependencies in Dockerfile

3. **File Paths**
   - Use relative paths in your application
   - Ensure CSV file is included in deployment

4. **Environment Variables**
   - Set all required environment variables
   - Use Azure Key Vault for sensitive data

### Debug Commands:
```bash
# Check app status
az webapp show --name bloodchain-ai-app --resource-group BloodChainAI-RG

# View configuration
az webapp config show --name bloodchain-ai-app --resource-group BloodChainAI-RG

# Restart app
az webapp restart --name bloodchain-ai-app --resource-group BloodChainAI-RG
```

## 🎯 Quick Deployment Script

Create `deploy.sh`:
```bash
#!/bin/bash

# Azure Deployment Script for BloodChain AI

echo "🚀 Starting BloodChain AI Azure Deployment..."

# Login to Azure
az login

# Set variables
RESOURCE_GROUP="BloodChainAI-RG"
LOCATION="East US"
APP_NAME="bloodchain-ai-app"
PLAN_NAME="BloodChainAI-Plan"

# Create resource group
echo "📦 Creating resource group..."
az group create --name $RESOURCE_GROUP --location $LOCATION

# Create app service plan
echo "🏗️ Creating app service plan..."
az appservice plan create \
    --name $PLAN_NAME \
    --resource-group $RESOURCE_GROUP \
    --sku B1 \
    --is-linux

# Create web app
echo "🌐 Creating web app..."
az webapp create \
    --name $APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --plan $PLAN_NAME \
    --runtime "PYTHON|3.9"

# Configure app settings
echo "⚙️ Configuring app settings..."
az webapp config appsettings set \
    --resource-group $RESOURCE_GROUP \
    --name $APP_NAME \
    --settings \
    WEBSITES_PORT=5000 \
    FLASK_ENV=production \
    FLASK_DEBUG=0

# Deploy application
echo "📤 Deploying application..."
az webapp up \
    --name $APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --runtime "PYTHON|3.9" \
    --sku B1

echo "✅ Deployment complete!"
echo "🌐 Your app is available at: https://$APP_NAME.azurewebsites.net"
```

Make it executable and run:
```bash
chmod +x deploy.sh
./deploy.sh
```

## 🎉 Success!

Your BloodChain AI system is now deployed on Azure! 

**Your app URL:** `https://bloodchain-ai-app.azurewebsites.net`

**Next Steps:**
1. Test all features
2. Set up monitoring
3. Configure custom domain
4. Set up CI/CD pipeline
5. Optimize performance

**Support:**
- Azure Documentation: https://docs.microsoft.com/azure/
- Azure Support: https://azure.microsoft.com/support/
- GitHub Issues: For code-related problems
