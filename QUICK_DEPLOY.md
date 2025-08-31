# 🚀 Quick Azure Deployment Guide

## ⚡ Fast Deployment (5 minutes)

### Prerequisites
1. Azure Account (Free tier works)
2. Azure CLI installed
3. Git installed

### Step 1: Install Azure CLI
```bash
# Windows (PowerShell as Administrator)
winget install Microsoft.AzureCLI

# macOS
brew install azure-cli

# Linux
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
```

### Step 2: Login to Azure
```bash
az login
```

### Step 3: Run Deployment Script
```bash
# Make script executable
chmod +x deploy.sh

# Run deployment
./deploy.sh
```

## 🎯 Manual Deployment (Step by Step)

### 1. Create Resource Group
```bash
az group create --name BloodChainAI-RG --location "East US"
```

### 2. Create App Service Plan
```bash
az appservice plan create \
    --name BloodChainAI-Plan \
    --resource-group BloodChainAI-RG \
    --sku B1 \
    --is-linux
```

### 3. Create Web App
```bash
az webapp create \
    --name bloodchain-ai-app \
    --resource-group BloodChainAI-RG \
    --plan BloodChainAI-Plan \
    --runtime "PYTHON|3.9"
```

### 4. Configure Settings
```bash
az webapp config appsettings set \
    --resource-group BloodChainAI-RG \
    --name bloodchain-ai-app \
    --settings \
    WEBSITES_PORT=5000 \
    FLASK_ENV=production \
    FLASK_DEBUG=0
```

### 5. Deploy Application
```bash
az webapp up \
    --name bloodchain-ai-app \
    --resource-group BloodChainAI-RG \
    --runtime "PYTHON|3.9" \
    --sku B1
```

## 🌐 Access Your App

Your BloodChain AI will be available at:
**https://bloodchain-ai-app.azurewebsites.net**

## 🔧 Troubleshooting

### If deployment fails:
1. Check Azure CLI is installed: `az --version`
2. Verify login: `az account show`
3. Check resource group exists: `az group list`
4. View logs: `az webapp log tail --name bloodchain-ai-app --resource-group BloodChainAI-RG`

### Common Issues:
- **Port 5000**: Ensure Flask app listens on `0.0.0.0:5000`
- **Dependencies**: Check `requirements.txt` is complete
- **File paths**: Use relative paths in your app

## 💰 Cost Information

- **B1 Basic Plan**: ~$13/month
- **F1 Free Plan**: Free (limited features)
- **Resource Group**: Free (just organizes resources)

## 🎉 Success!

Once deployed, your BloodChain AI system will have:
- ✅ Web interface accessible worldwide
- ✅ Real-time blockchain operations
- ✅ AI-powered chatbot
- ✅ Federated learning capabilities
- ✅ Secure data processing
- ✅ Scalable infrastructure

## 📞 Support

- **Azure Issues**: Azure Portal → Support
- **Code Issues**: GitHub Issues
- **Deployment Help**: Check logs with `az webapp log tail`
