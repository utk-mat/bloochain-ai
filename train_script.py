#!/usr/bin/env python3
"""
BloodChain AI - Azure ML Training Script
========================================

This script runs on Azure ML to train your blood demand prediction model.
"""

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
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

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
    logger.info(f"📊 Loading data from: {data_path}")
    
    # Load CSV data
    df = pd.read_csv(data_path)
    logger.info(f"✅ Loaded {len(df)} rows, {len(df.columns)} columns")
    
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
    
    logger.info(f"📈 Training set: {X_train.shape}, Test set: {X_test.shape}")
    
    return X_train, X_test, y_train, y_test, scaler

def train_model(X_train, y_train, X_test, y_test):
    """Train the neural network model"""
    logger.info("🤖 Starting model training...")
    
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
            logger.info(f"Epoch {epoch}: Loss={loss.item():.4f}, Test Accuracy={test_accuracy:.4f}")
    
    logger.info(f"🎯 Final Test Accuracy: {test_accuracies[-1]:.4f}")
    
    return model, train_losses, test_accuracies

def main():
    """Main training function"""
    logger.info("🚀 BloodChain AI - Azure ML Training Started")
    logger.info("=" * 50)
    
    # Get data path from Azure ML
    data_path = os.path.join(os.environ.get('AZUREML_DATAREFERENCE_hackathon_data', ''), 'Hackathon Data.csv')
    
    if not os.path.exists(data_path):
        logger.error(f"❌ Data file not found at: {data_path}")
        return
    
    # Load and preprocess data
    X_train, X_test, y_train, y_test, scaler = load_and_preprocess_data(data_path)
    
    # Train model
    model, train_losses, test_accuracies = train_model(X_train, y_train, X_test, y_test)
    
    # Save model and scaler
    torch.save(model.state_dict(), 'blood_demand_model.pth')
    joblib.dump(scaler, 'blood_demand_scaler.pkl')
    
    # Log metrics for Azure ML
    try:
        from azureml.core.run import Run
        run = Run.get_context()
        run.log('final_test_accuracy', test_accuracies[-1])
        run.log('final_training_loss', train_losses[-1])
        run.log('training_epochs', len(train_losses))
        run.log('data_rows_processed', len(X_train) + len(X_test))
        logger.info("✅ Metrics logged to Azure ML")
    except Exception as e:
        logger.warning(f"⚠️ Could not log to Azure ML: {e}")
    
    logger.info("✅ Training completed! Model saved.")
    logger.info(f"📊 Final Metrics - Accuracy: {test_accuracies[-1]:.4f}, Loss: {train_losses[-1]:.4f}")

if __name__ == "__main__":
    main()
