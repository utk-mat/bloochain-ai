"""
Data utility functions for BloodChain AI
Handles data loading, preprocessing, and federated learning utilities
"""

import pandas as pd
import numpy as np
import torch
from typing import List, Tuple, Dict, Optional
import logging
from pathlib import Path
import json

logger = logging.getLogger(__name__)

def load_hospital_data(data_path: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Load hospital-specific blood demand data
    
    Args:
        data_path: Path to the CSV file containing hospital data
        
    Returns:
        Tuple of (train_data, test_data) DataFrames
    """
    try:
        # Load data
        data = pd.read_csv(data_path)
        
        # Basic data validation
        required_columns = [
            'month', 'day_of_week', 'temperature', 'holiday',
            'blood_type_a', 'blood_type_b', 'blood_type_o', 'blood_type_ab',
            'previous_demand', 'emergency_cases', 'blood_demand'
        ]
        
        missing_columns = [col for col in required_columns if col not in data.columns]
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        # Split into train/test (80/20)
        train_size = int(0.8 * len(data))
        train_data = data[:train_size].copy()
        test_data = data[train_size:].copy()
        
        logger.info(f"Loaded data: {len(data)} total samples, {len(train_data)} train, {len(test_data)} test")
        
        return train_data, test_data
        
    except Exception as e:
        logger.error(f"Error loading data from {data_path}: {e}")
        raise

def preprocess_data(data: pd.DataFrame, normalize: bool = True) -> Tuple[np.ndarray, np.ndarray]:
    """
    Preprocess data for model training
    
    Args:
        data: Input DataFrame
        normalize: Whether to normalize features
        
    Returns:
        Tuple of (features, target) arrays
    """
    # Select features and target
    feature_cols = [col for col in data.columns if col != 'blood_demand']
    X = data[feature_cols].values.astype(np.float32)
    y = data['blood_demand'].values.astype(np.float32).reshape(-1, 1)
    
    if normalize:
        # Normalize features
        X = (X - X.mean(axis=0)) / (X.std(axis=0) + 1e-8)
    
    return X, y

def aggregate_weights(weights_list: List[List[np.ndarray]]) -> List[np.ndarray]:
    """
    Aggregate model weights using federated averaging
    
    Args:
        weights_list: List of weight lists from different clients
        
    Returns:
        Aggregated weights
    """
    if not weights_list:
        return []
    
    # Get number of clients
    num_clients = len(weights_list)
    
    # Initialize aggregated weights with zeros
    aggregated_weights = []
    for weights in weights_list[0]:
        aggregated_weights.append(np.zeros_like(weights))
    
    # Sum weights from all clients
    for weights in weights_list:
        for i, weight in enumerate(weights):
            aggregated_weights[i] += weight
    
    # Average the weights
    for i in range(len(aggregated_weights)):
        aggregated_weights[i] /= num_clients
    
    return aggregated_weights

def create_sample_dataset(n_samples: int = 1000, seed: int = 42) -> pd.DataFrame:
    """
    Create a sample dataset for demonstration purposes
    
    Args:
        n_samples: Number of samples to generate
        seed: Random seed for reproducibility
        
    Returns:
        DataFrame with synthetic blood demand data
    """
    np.random.seed(seed)
    
    # Generate synthetic features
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
    
    return df

def save_federated_metrics(metrics: List[Dict], filepath: str):
    """
    Save federated learning metrics to JSON file
    
    Args:
        metrics: List of metric dictionaries
        filepath: Path to save the metrics
    """
    try:
        with open(filepath, 'w') as f:
            json.dump(metrics, f, indent=2)
        logger.info(f"Saved federated metrics to {filepath}")
    except Exception as e:
        logger.error(f"Error saving metrics to {filepath}: {e}")

def load_federated_metrics(filepath: str) -> List[Dict]:
    """
    Load federated learning metrics from JSON file
    
    Args:
        filepath: Path to the metrics file
        
    Returns:
        List of metric dictionaries
    """
    try:
        with open(filepath, 'r') as f:
            metrics = json.load(f)
        logger.info(f"Loaded federated metrics from {filepath}")
        return metrics
    except Exception as e:
        logger.error(f"Error loading metrics from {filepath}: {e}")
        return []

def validate_data_quality(data: pd.DataFrame) -> Dict[str, any]:
    """
    Validate data quality and return statistics
    
    Args:
        data: Input DataFrame
        
    Returns:
        Dictionary with data quality metrics
    """
    quality_metrics = {
        'total_samples': len(data),
        'missing_values': data.isnull().sum().to_dict(),
        'duplicate_rows': data.duplicated().sum(),
        'data_types': data.dtypes.to_dict(),
        'numeric_columns': data.select_dtypes(include=[np.number]).columns.tolist(),
        'categorical_columns': data.select_dtypes(include=['object']).columns.tolist()
    }
    
    # Add statistical summaries for numeric columns
    if quality_metrics['numeric_columns']:
        quality_metrics['numeric_summary'] = data[quality_metrics['numeric_columns']].describe().to_dict()
    
    return quality_metrics

def split_data_by_hospital(data: pd.DataFrame, hospital_column: str = 'hospital_id') -> Dict[str, pd.DataFrame]:
    """
    Split data by hospital for federated learning
    
    Args:
        data: Input DataFrame
        hospital_column: Name of the column containing hospital IDs
        
    Returns:
        Dictionary mapping hospital IDs to their respective data
    """
    if hospital_column not in data.columns:
        raise ValueError(f"Hospital column '{hospital_column}' not found in data")
    
    hospital_data = {}
    for hospital_id in data[hospital_column].unique():
        hospital_data[hospital_id] = data[data[hospital_column] == hospital_id].copy()
    
    return hospital_data

def create_federated_dataset_splits(data: pd.DataFrame, num_clients: int = 3, 
                                   hospital_column: str = 'hospital_id') -> List[pd.DataFrame]:
    """
    Create dataset splits for federated learning clients
    
    Args:
        data: Input DataFrame
        num_clients: Number of federated learning clients
        hospital_column: Name of the column containing hospital IDs
        
    Returns:
        List of DataFrames, one for each client
    """
    if hospital_column in data.columns:
        # Split by existing hospital IDs
        hospital_data = split_data_by_hospital(data, hospital_column)
        return list(hospital_data.values())
    else:
        # Create artificial splits
        splits = []
        data_size = len(data)
        split_size = data_size // num_clients
        
        for i in range(num_clients):
            start_idx = i * split_size
            end_idx = start_idx + split_size if i < num_clients - 1 else data_size
            splits.append(data.iloc[start_idx:end_idx].copy())
        
        return splits

