# 🚀 BloodChain AI - Azure ML Training Guide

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

## 🏗️ **Step 2: Create Resource Group**
1. In Azure Portal, click **Create a resource**
2. Search for "Resource group" → Create
3. Choose your region (e.g., East US, West Europe)
4. Give it a name like `bloodchain-rg`
5. Copy the **Resource Group name**

## 🤖 **Step 3: Create Azure ML Workspace**
1. In Azure Portal, click **Create a resource**
2. Search for "Machine Learning" → Create
3. Choose your subscription and resource group
4. Give it a name like `bloodchain-ml-workspace`
5. Choose region (same as resource group)
6. Click **Review + create** → **Create**
7. Wait for deployment to complete

## 📝 **Step 4: Manual Azure ML Training**

Since the Azure ML SDK has compatibility issues, here's how to train manually:

### **Option A: Use Azure ML Studio (Recommended)**
1. Go to your ML workspace in Azure Portal
2. Click **Launch studio**
3. Go to **Notebooks** → **Upload files**
4. Upload `train_script.py` and `Hackathon Data.csv`
5. Create a new notebook and run the training script
6. Monitor training progress in real-time

### **Option B: Use Azure ML CLI**
```bash
# Install Azure CLI
az extension add -n azure-cli-ml

# Login to Azure
az login

# Set workspace
az ml workspace set -w bloodchain-ml-workspace -g bloodchain-rg

# Submit training job
az ml run submit-script -c bloodchain-compute -e bloodchain-experiment -t train_script.py
```

### **Option C: Use Azure ML Python SDK (if fixed)**
```python
from azureml.core import Workspace, Experiment, Environment, ComputeTarget
from azureml.train.estimator import Estimator

# Connect to workspace
ws = Workspace.from_config()

# Create experiment
experiment = Experiment(ws, 'BloodChain-AI-Training')

# Submit training
estimator = Estimator(
    source_directory='.',
    entry_script='train_script.py',
    compute_target='bloodchain-compute'
)

run = experiment.submit(estimator)
run.wait_for_completion(show_output=True)
```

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

Choose your preferred method and show the judges:
- Real Azure ML workspace
- Actual training on Azure compute
- Live metrics from Azure
- Integration with Azure portal

**This proves you're using Azure, not just simulating!**
