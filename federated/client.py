"""
Federated Learning Client for BloodChain AI
Represents individual hospitals participating in federated training
"""

import flwr as fl
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
import logging
from models.blood_demand_model import BloodDemandModel
from utils.data_utils import load_hospital_data, preprocess_data
from encryption.homomorphic import encrypt_data, decrypt_data
from collections import OrderedDict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HospitalClient(fl.client.NumPyClient):
    """Federated Learning Client representing a hospital"""
    
    def __init__(self, hospital_id: str, data_path: str = None):
        self.hospital_id = hospital_id
        self.model = BloodDemandModel()
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        self.criterion = nn.MSELoss()
        
        # Load hospital-specific data
        if data_path:
            self.train_data, self.test_data = load_hospital_data(data_path)
        else:
            # Generate synthetic data for demo
            self.train_data, self.test_data = self._generate_synthetic_data()
        
        logger.info(f"Hospital {hospital_id} initialized with {len(self.train_data)} training samples")
    
    def _generate_synthetic_data(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Generate synthetic blood demand data for demonstration"""
        np.random.seed(hash(self.hospital_id) % 2**32)
        
        # Generate synthetic features
        n_samples = 1000
        features = {
            'month': np.random.randint(1, 13, n_samples),
            'day_of_week': np.random.randint(0, 7, n_samples),
            'temperature': np.random.normal(20, 10, n_samples),
            'holiday': np.random.choice([0, 1], n_samples, p=[0.9, 0.1]),
            'blood_type_a': np.random.choice([0, 1], n_samples, p=[0.4, 0.6]),
            'blood_type_b': np.random.choice([0, 1], n_samples, p=[0.3, 0.7]),
            'blood_type_o': np.random.choice([0, 1], n_samples, p=[0.5, 0.5]),
            'blood_type_ab': np.random.choice([0, 1], n_samples, p=[0.1, 0.9]),
            'previous_demand': np.random.poisson(50, n_samples),
            'emergency_cases': np.random.poisson(5, n_samples)
        }
        
        # Generate target (blood units needed)
        base_demand = 50
        seasonal_factor = 1 + 0.3 * np.sin(2 * np.pi * features['month'] / 12)
        emergency_factor = 1 + 0.2 * features['emergency_cases']
        blood_type_factor = (
            features['blood_type_a'] * 1.1 +
            features['blood_type_b'] * 1.0 +
            features['blood_type_o'] * 1.2 +
            features['blood_type_ab'] * 0.8
        )
        
        target = (base_demand * seasonal_factor * emergency_factor * blood_type_factor + 
                 np.random.normal(0, 5, n_samples)).astype(int)
        target = np.maximum(target, 0)  # Ensure non-negative
        
        # Create DataFrame
        df = pd.DataFrame(features)
        df['blood_demand'] = target
        
        # Split into train/test
        train_size = int(0.8 * n_samples)
        train_data = df[:train_size]
        test_data = df[train_size:]
        
        return train_data, test_data
    
    def get_parameters(self, config: Dict[str, str]) -> List[np.ndarray]:
        """Get model parameters for federated averaging"""
        return [val.cpu().numpy() for _, val in self.model.state_dict().items()]
    
    def set_parameters(self, parameters: List[np.ndarray]) -> None:
        """Set model parameters from federated averaging"""
        params_dict = zip(self.model.state_dict().keys(), parameters)
        state_dict = OrderedDict({k: torch.tensor(v) for k, v in params_dict})
        self.model.load_state_dict(state_dict)
    
    def fit(self, parameters: List[np.ndarray], config: Dict[str, str]) -> Tuple[List[np.ndarray], int, Dict]:
        """Train the model on local hospital data"""
        # Set parameters from server
        self.set_parameters(parameters)
        
        # Prepare data
        X_train, y_train = self._prepare_data(self.train_data)
        
        # Train model
        self.model.train()
        for epoch in range(5):  # Local epochs
            self.optimizer.zero_grad()
            outputs = self.model(X_train)
            loss = self.criterion(outputs, y_train)
            loss.backward()
            self.optimizer.step()
        
        # Return updated parameters
        return self.get_parameters(config), len(self.train_data), {"loss": loss.item()}
    
    def evaluate(self, parameters: List[np.ndarray], config: Dict[str, str]) -> Tuple[float, int, Dict]:
        """Evaluate the model on local test data"""
        # Set parameters from server
        self.set_parameters(parameters)
        
        # Prepare test data
        X_test, y_test = self._prepare_data(self.test_data)
        
        # Evaluate model
        self.model.eval()
        with torch.no_grad():
            outputs = self.model(X_test)
            loss = self.criterion(outputs, y_test)
            
            # Calculate accuracy (within 5 units)
            predictions = outputs.squeeze().numpy()
            actual = y_test.squeeze().numpy()
            accuracy = np.mean(np.abs(predictions - actual) <= 5)
        
        return loss.item(), len(self.test_data), {"accuracy": accuracy}
    
    def _prepare_data(self, data: pd.DataFrame) -> Tuple[torch.Tensor, torch.Tensor]:
        """Prepare data for model training/evaluation"""
        # Select features and target
        feature_cols = [col for col in data.columns if col != 'blood_demand']
        X = data[feature_cols].values.astype(np.float32)
        y = data['blood_demand'].values.astype(np.float32).reshape(-1, 1)
        
        # Normalize features
        X = (X - X.mean(axis=0)) / (X.std(axis=0) + 1e-8)
        
        return torch.tensor(X), torch.tensor(y)
    
    def predict_demand(self, features: Dict) -> float:
        """Predict blood demand for given features"""
        self.model.eval()
        
        # Prepare input features
        feature_vector = self._prepare_features(features)
        
        with torch.no_grad():
            prediction = self.model(feature_vector)
            return prediction.item()
    
    def _prepare_features(self, features: Dict) -> torch.Tensor:
        """Prepare single feature vector for prediction"""
        # Convert features to tensor
        feature_values = []
        expected_features = ['month', 'day_of_week', 'temperature', 'holiday', 
                           'blood_type_a', 'blood_type_b', 'blood_type_o', 'blood_type_ab',
                           'previous_demand', 'emergency_cases']
        
        for feature in expected_features:
            feature_values.append(features.get(feature, 0))
        
        X = torch.tensor([feature_values], dtype=torch.float32)
        
        # Normalize (using training data statistics)
        if hasattr(self, 'train_data'):
            feature_cols = [col for col in self.train_data.columns if col != 'blood_demand']
            X_train = self.train_data[feature_cols].values.astype(np.float32)
            X = (X - X_train.mean(axis=0)) / (X_train.std(axis=0) + 1e-8)
        
        return X

def start_hospital_client(hospital_id: str, server_address: str = "localhost:8080"):
    """Start a hospital client for federated learning"""
    client = HospitalClient(hospital_id)
    
    # Start client
    fl.client.start_numpy_client(
        server_address=server_address,
        client=client
    )

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        hospital_id = sys.argv[1]
    else:
        hospital_id = "Hospital_001"
    
    logger.info(f"Starting Hospital Client: {hospital_id}")
    start_hospital_client(hospital_id)

