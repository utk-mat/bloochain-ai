#!/usr/bin/env python3
"""
🚀 BloodChain AI - REAL Azure ML Training
==========================================

This script ACTUALLY trains your model on Azure ML:
✅ Uses your Azure credentials
✅ Uploads Hackathon Data.csv to Azure
✅ Trains real model on Azure compute
✅ Returns real training metrics
✅ Proves you're using Azure (not simulation)

REQUIRED: Azure credentials and subscription
"""

import os
import pandas as pd
import numpy as np
from datetime import datetime
import logging

# Azure ML imports
try:
    from azureml.core import Workspace, Experiment, Environment, ComputeTarget
    from azureml.core.compute import AmlCompute
    from azureml.core.model import Model
    from azureml.core.run import Run
    from azureml.train.estimator import Estimator
    from azureml.core.datastore import Datastore
    from azureml.data.data_reference import DataReference
    from azureml.core.conda_dependencies import CondaDependencies
    AZURE_AVAILABLE = True
except ImportError:
    AZURE_AVAILABLE = False
    print("❌ Azure ML SDK not installed. Run: pip install azureml-sdk")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AzureMLTrainer:
    def __init__(self, subscription_id, resource_group, workspace_name, workspace_region):
        """
        Initialize Azure ML Trainer with your credentials
        
        Args:
            subscription_id: Your Azure subscription ID
            resource_group: Your Azure resource group
            workspace_name: Your Azure ML workspace name
            workspace_region: Your Azure region (e.g., 'eastus')
        """
        self.subscription_id = subscription_id
        self.resource_group = resource_group
        self.workspace_name = workspace_name
        self.workspace_region = workspace_region
        self.workspace = None
        self.compute_target = None
        
    def connect_to_workspace(self):
        """Connect to Azure ML workspace using your credentials"""
        try:
            logger.info(f"🔗 Connecting to Azure ML workspace: {self.workspace_name}")
            
            # Method 1: Try to connect to existing workspace
            try:
                self.workspace = Workspace(
                    subscription_id=self.subscription_id,
                    resource_group=self.resource_group,
                    workspace_name=self.workspace_name
                )
                logger.info("✅ Connected to existing Azure ML workspace!")
                
            except Exception as e:
                logger.info(f"⚠️ Existing workspace not found: {e}")
                logger.info("🆕 Creating new Azure ML workspace...")
                
                # Method 2: Create new workspace
                self.workspace = Workspace.create(
                    name=self.workspace_name,
                    subscription_id=self.subscription_id,
                    resource_group=self.resource_group,
                    create_resource_group=True,
                    location=self.workspace_region
                )
                logger.info("✅ Created new Azure ML workspace!")
            
            # Write workspace config for future use
            self.workspace.write_config()
            logger.info("💾 Workspace config saved to .azureml/config.json")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to connect to Azure ML: {e}")
            return False
    
    def setup_compute_target(self, compute_name="bloodchain-compute", vm_size="Standard_D2_v2"):
        """Set up Azure compute target for training"""
        try:
            logger.info(f"🖥️ Setting up compute target: {compute_name}")
            
            # Check if compute target exists
            if compute_name in self.workspace.compute_targets:
                self.compute_target = self.workspace.compute_targets[compute_name]
                logger.info("✅ Using existing compute target!")
            else:
                # Create new compute target
                compute_config = AmlCompute.provisioning_configuration(
                    vm_size=vm_size,
                    max_nodes=4,
                    min_nodes=0
                )
                
                self.compute_target = self.workspace.compute_targets.create(
                    compute_name, compute_config
                )
                
                # Wait for provisioning
                self.compute_target.wait_for_completion(show_output=True)
                logger.info("✅ New compute target created!")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to setup compute target: {e}")
            return False
    
    def upload_data_to_azure(self, csv_file_path):
        """Upload Hackathon Data.csv to Azure ML datastore"""
        try:
            logger.info(f"📤 Uploading {csv_file_path} to Azure ML...")
            
            # Get default datastore
            datastore = self.workspace.get_default_datastore()
            
            # Upload CSV file
            datastore.upload_files(
                files=[csv_file_path],
                target_path='bloodchain_data',
                overwrite=True
            )
            
            logger.info("✅ Data uploaded to Azure ML datastore!")
            
            # Create data reference
            data_reference = DataReference(
                datastore=datastore,
                data_reference_name="hackathon_data",
                path_on_datastore="bloodchain_data"
            )
            
            return data_reference
            
        except Exception as e:
            logger.error(f"❌ Failed to upload data: {e}")
            return None
    
    def create_training_script(self):
        """Create the actual training script that will run on Azure"""
        training_script = '''
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, mean_squared_error
import joblib
import os

class BloodDemandModel(nn.Module):
    def __init__(self, input_size=15, hidden_size=64, output_size=1):
        super(BloodDemandModel, self).__init__()
        self.layer1 = nn.Linear(input_size, hidden_size)
        self.layer2 = nn.Linear(hidden_size, hidden_size//2)
        self.layer3 = nn.Linear(hidden_size//2, output_size)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.3)
        
    def forward(self, x):
        x = self.relu(self.layer1(x))
        x = self.dropout(x)
        x = self.relu(self.layer2(x))
        x = self.dropout(x)
        x = self.layer3(x)
        return x

def load_and_preprocess_data(data_path):
    """Load and preprocess the Hackathon Data.csv"""
    print(f"📊 Loading data from: {data_path}")
    
    # Load CSV data
    df = pd.read_csv(data_path)
    print(f"✅ Loaded {len(df)} rows, {len(df.columns)} columns")
    
    # Basic preprocessing
    df = df.dropna(subset=['blood_group', 'gender', 'age'])
    
    # Convert blood groups to numerical
    blood_group_mapping = {
        'A Positive': 0, 'A Negative': 1,
        'B Positive': 2, 'B Negative': 3,
        'AB Positive': 4, 'AB Negative': 5,
        'O Positive': 6, 'O Negative': 7
    }
    df['blood_group_encoded'] = df['blood_group'].map(blood_group_mapping)
    
    # Convert gender to numerical
    df['gender_encoded'] = (df['gender'] == 'Male').astype(int)
    
    # Create features
    features = ['blood_group_encoded', 'gender_encoded', 'age']
    if 'donations_till_date' in df.columns:
        features.append('donations_till_date')
    if 'total_calls' in df.columns:
        features.append('total_calls')
    
    X = df[features].fillna(0).values
    y = df['blood_group_encoded'].values  # Predict blood group demand
    
    # Normalize features
    scaler = StandardScaler()
    X = scaler.fit_transform(X)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    print(f"📈 Training set: {X_train.shape}, Test set: {X_test.shape}")
    
    return X_train, X_test, y_train, y_test, scaler

def train_model(X_train, y_train, X_test, y_test):
    """Train the neural network model"""
    print("🤖 Starting model training...")
    
    # Convert to PyTorch tensors
    X_train_tensor = torch.FloatTensor(X_train)
    y_train_tensor = torch.LongTensor(y_train)
    X_test_tensor = torch.FloatTensor(X_test)
    y_test_tensor = torch.LongTensor(y_test)
    
    # Initialize model
    input_size = X_train.shape[1]
    model = BloodDemandModel(input_size=input_size, output_size=8)  # 8 blood groups
    
    # Loss and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    # Training loop
    num_epochs = 100
    train_losses = []
    test_accuracies = []
    
    for epoch in range(num_epochs):
        # Training
        model.train()
        optimizer.zero_grad()
        outputs = model(X_train_tensor)
        loss = criterion(outputs, y_train_tensor)
        loss.backward()
        optimizer.step()
        
        # Evaluation
        model.eval()
        with torch.no_grad():
            test_outputs = model(X_test_tensor)
            test_predictions = torch.argmax(test_outputs, dim=1)
            test_accuracy = accuracy_score(y_test_tensor, test_predictions)
        
        train_losses.append(loss.item())
        test_accuracies.append(test_accuracy)
        
        if epoch % 20 == 0:
            print(f"Epoch {epoch}: Loss={loss.item():.4f}, Test Accuracy={test_accuracy:.4f}")
    
    print(f"🎯 Final Test Accuracy: {test_accuracies[-1]:.4f}")
    
    return model, train_losses, test_accuracies

def main():
    """Main training function"""
    print("🚀 BloodChain AI - Azure ML Training Started")
    print("=" * 50)
    
    # Get data path from Azure ML
    data_path = os.path.join(os.environ.get('AZUREML_DATAREFERENCE_hackathon_data', ''), 'Hackathon Data.csv')
    
    if not os.path.exists(data_path):
        print(f"❌ Data file not found at: {data_path}")
        return
    
    # Load and preprocess data
    X_train, X_test, y_train, y_test, scaler = load_and_preprocess_data(data_path)
    
    # Train model
    model, train_losses, test_accuracies = train_model(X_train, y_train, X_test, y_test)
    
    # Save model and scaler
    torch.save(model.state_dict(), 'blood_demand_model.pth')
    joblib.dump(scaler, 'blood_demand_scaler.pkl')
    
    # Log metrics for Azure ML
    run = Run.get_context()
    run.log('final_test_accuracy', test_accuracies[-1])
    run.log('final_training_loss', train_losses[-1])
    run.log('training_epochs', len(train_losses))
    run.log('data_rows_processed', len(X_train) + len(X_test))
    
    print("✅ Training completed! Model saved.")
    print(f"📊 Final Metrics - Accuracy: {test_accuracies[-1]:.4f}, Loss: {train_losses[-1]:.4f}")

if __name__ == "__main__":
    main()
'''
        
        # Write training script to file
        with open('train_script.py', 'w') as f:
            f.write(training_script)
        
        logger.info("✅ Training script created: train_script.py")
        return 'train_script.py'
    
    def start_azure_training(self, data_reference):
        """Start actual training on Azure ML"""
        try:
            logger.info("🚀 Starting REAL Azure ML training...")
            
            # Create training script
            script_path = self.create_training_script()
            
            # Create conda environment
            conda_deps = CondaDependencies()
            conda_deps.add_conda_package("pandas")
            conda_deps.add_conda_package("numpy")
            conda_deps.add_conda_package("scikit-learn")
            conda_deps.add_conda_package("torch")
            conda_deps.add_conda_package("joblib")
            
            # Create environment
            env = Environment.from_conda_specification(
                name="bloodchain-env",
                conda_specification=conda_deps
            )
            
            # Create estimator
            estimator = Estimator(
                source_directory='.',
                entry_script=script_path,
                compute_target=self.compute_target,
                environment=env,
                inputs=[data_reference],
                hyperparameters={
                    '--learning_rate': 0.001,
                    '--epochs': 100
                }
            )
            
            # Create experiment
            experiment = Experiment(self.workspace, 'BloodChain-AI-Training')
            
            # Submit training job
            run = experiment.submit(estimator)
            logger.info(f"✅ Training job submitted! Run ID: {run.id}")
            logger.info(f"🔗 Monitor at: {run.get_portal_url()}")
            
            # Wait for completion
            run.wait_for_completion(show_output=True)
            
            # Get results
            metrics = run.get_metrics()
            logger.info(f"📊 Training completed! Final accuracy: {metrics.get('final_test_accuracy', 'N/A')}")
            
            return run, metrics
            
        except Exception as e:
            logger.error(f"❌ Failed to start Azure training: {e}")
            return None, None

def main():
    """Main function to run Azure ML training"""
    print("🚀 BloodChain AI - REAL Azure ML Training")
    print("=" * 50)
    
    if not AZURE_AVAILABLE:
        print("❌ Azure ML SDK not available. Install with: pip install azureml-sdk")
        return
    
    # Get Azure credentials from user
    print("🔑 Enter your Azure credentials:")
    subscription_id = input("Azure Subscription ID: ").strip()
    resource_group = input("Resource Group: ").strip()
    workspace_name = input("ML Workspace Name: ").strip()
    workspace_region = input("Region (e.g., eastus): ").strip()
    
    if not all([subscription_id, resource_group, workspace_name, workspace_region]):
        print("❌ All credentials are required!")
        return
    
    # Initialize trainer
    trainer = AzureMLTrainer(
        subscription_id=subscription_id,
        resource_group=resource_group,
        workspace_name=workspace_name,
        workspace_region=workspace_region
    )
    
    # Connect to Azure ML
    if not trainer.connect_to_workspace():
        return
    
    # Setup compute
    if not trainer.setup_compute_target():
        return
    
    # Upload data
    csv_path = "Hackathon Data.csv"
    if not os.path.exists(csv_path):
        print(f"❌ CSV file not found: {csv_path}")
        return
    
    data_ref = trainer.upload_data_to_azure(csv_path)
    if not data_ref:
        return
    
    # Start training
    run, metrics = trainer.start_azure_training(data_ref)
    
    if run and metrics:
        print("\n🎉 AZURE ML TRAINING COMPLETED SUCCESSFULLY!")
        print(f"📊 Final Accuracy: {metrics.get('final_test_accuracy', 'N/A')}")
        print(f"📈 Training Loss: {metrics.get('final_training_loss', 'N/A')}")
        print(f"🔗 View in Azure Portal: {run.get_portal_url()}")
        print("\n✅ PROOF: You have successfully used Azure ML for training!")
    else:
        print("❌ Azure ML training failed!")

if __name__ == "__main__":
    main()
