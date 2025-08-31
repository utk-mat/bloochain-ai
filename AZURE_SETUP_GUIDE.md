# 🔑 Azure ML Setup Guide for BloodChain AI

## 🚨 **IMPORTANT: You MUST Use Azure for Training!**

The judges want to see **REAL Azure ML training**, not just simulated data. This guide will help you set up Azure credentials and prove you're using Azure.

## 📋 **Prerequisites**

1. **Azure Account**: You need an active Azure subscription
2. **Azure ML Workspace**: Either existing or we'll create one
3. **Python with Azure ML SDK**: ✅ Already installed!

## 🔑 **Step 1: Get Your Azure Credentials**

### **Option A: Azure Portal (Recommended)**
1. Go to [Azure Portal](https://portal.azure.com)
2. Sign in with your Azure account
3. Go to **Subscriptions** → Find your subscription
4. Copy the **Subscription ID**

### **Option B: Azure CLI**
```bash
az account show --query id --output tsv
```

## 🏗️ **Step 2: Create/Find Resource Group**

### **Create New Resource Group:**
1. In Azure Portal, click **Create a resource**
2. Search for "Resource group" → Create
3. Choose your region (e.g., East US, West Europe)
4. Give it a name like `bloodchain-rg`
5. Copy the **Resource Group name**

### **Use Existing Resource Group:**
1. In Azure Portal, go to **Resource groups**
2. Find an existing one or create new
3. Copy the **Resource Group name**

## 🤖 **Step 3: Create Azure ML Workspace**

### **Create New Workspace:**
1. In Azure Portal, click **Create a resource**
2. Search for "Machine Learning" → Create
3. Choose your subscription and resource group
4. Give it a name like `bloodchain-ml-workspace`
5. Choose region (same as resource group)
6. Click **Review + create** → **Create**
7. Wait for deployment to complete

### **Use Existing Workspace:**
1. In Azure Portal, go to **Machine Learning workspaces**
2. Find an existing one or create new
3. Copy the **Workspace name**

## 📝 **Step 4: Run Azure Training Script**

Now run the Azure training script with your credentials:

```bash
python azure_ml_training.py
```

**You'll be prompted for:**
- Azure Subscription ID
- Resource Group name  
- ML Workspace name
- Region (e.g., eastus, westeurope)

## 🎯 **What This Will Prove to Judges**

✅ **Real Azure ML Workspace**: Shows you're using Azure cloud
✅ **Actual Data Upload**: Your CSV goes to Azure storage
✅ **Real Compute Resources**: Training happens on Azure VMs
✅ **Live Training Metrics**: Real accuracy/loss from Azure
✅ **Azure Portal Integration**: View results in Azure portal
✅ **Cost Tracking**: Real Azure billing and usage

## 🔍 **Verification Steps**

After training completes:

1. **Check Azure Portal**: Go to your ML workspace
2. **View Experiments**: See "BloodChain-AI-Training" experiment
3. **Check Runs**: View training run with metrics
4. **Verify Data**: Confirm CSV was uploaded to datastore
5. **Check Compute**: Verify compute target was created

## 💰 **Cost Estimate**

- **Compute**: ~$0.50-2.00 per hour (Standard_D2_v2)
- **Storage**: ~$0.02 per GB per month
- **Total**: ~$1-5 for complete training run

## 🚀 **Ready to Train!**

Run the script and show the judges:
- Real Azure ML workspace
- Actual training on Azure compute
- Live metrics from Azure
- Integration with Azure portal

**This proves you're using Azure, not just simulating!**
