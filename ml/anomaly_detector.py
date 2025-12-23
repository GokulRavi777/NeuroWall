"""
Anomaly Detection Engine using Rolling Z-Score
Implements the statistical model from the NeuroWall specification
"""
import numpy as np
from typing import List, Dict, Tuple, Optional
from collections import deque
import os
from dotenv import load_dotenv

load_dotenv()


class AnomalyDetector:
    """
    Rolling Z-Score Anomaly Detection
    
    Mathematical Model:
    - Rolling Mean: μ_t = (1/n) * Σ(x_i) for window of size n
    - Rolling Variance: σ²_t = (1/n) * Σ(x_i - μ_t)²
    - Rolling Std Dev: σ_t = √σ²_t
    - Z-Score: z = (x - μ_t) / σ_t
    
    Adaptive Thresholds:
    - Low: |z| >= 2.0
    - Medium: |z| >= 2.5
    - High: |z| >= 3.0
    """
    
    def __init__(self, window_size: int = None, threshold: float = None):
        """
        Initialize anomaly detector
        
        Args:
            window_size: Size of rolling window for baseline calculation
            threshold: Z-score threshold for anomaly detection
        """
        self.window_size = window_size or int(os.getenv("ML_WINDOW_SIZE", "1000"))
        self.threshold = threshold or float(os.getenv("ML_Z_SCORE_THRESHOLD", "2.5"))
        
        # Per-device baselines (in-memory cache)
        self.baselines: Dict[int, Dict[str, deque]] = {}
    
    def extract_features(self, log) -> Dict[str, float]:
        """
        Extract features from telemetry log for anomaly detection
        
        Features:
        - bytes_sent
        - bytes_received
        - total_bytes
        - connections_per_minute (derived from recent logs)
        """
        return {
            "bytes_sent": float(log.bytes_sent),
            "bytes_received": float(log.bytes_received),
            "total_bytes": float(log.bytes_sent + log.bytes_received),
            "destination_port": float(log.destination_port or 0),
        }
    
    def update_baseline(
        self,
        device_id: int,
        feature_name: str,
        value: float
    ):
        """
        Update rolling baseline for a device and feature
        
        Maintains a rolling window of values for statistical calculation
        """
        if device_id not in self.baselines:
            self.baselines[device_id] = {}
        
        if feature_name not in self.baselines[device_id]:
            self.baselines[device_id][feature_name] = deque(maxlen=self.window_size)
        
        self.baselines[device_id][feature_name].append(value)
    
    def calculate_statistics(
        self,
        device_id: int,
        feature_name: str
    ) -> Tuple[float, float, float]:
        """
        Calculate rolling statistics for a feature
        
        Returns:
            (mean, variance, std_dev)
        """
        if device_id not in self.baselines:
            return 0.0, 0.0, 0.0
        
        if feature_name not in self.baselines[device_id]:
            return 0.0, 0.0, 0.0
        
        values = list(self.baselines[device_id][feature_name])
        
        if len(values) < 2:
            return 0.0, 0.0, 0.0
        
        mean = np.mean(values)
        variance = np.var(values, ddof=1)  # Sample variance
        std_dev = np.sqrt(variance) if variance > 0 else 0.0
        
        return mean, variance, std_dev
    
    def calculate_z_score(
        self,
        features: Dict[str, float],
        recent_logs: List,
        device_id: int
    ) -> Tuple[float, float, float]:
        """
        Calculate Z-score for current features against baseline
        
        Args:
            features: Current feature values
            recent_logs: Recent telemetry logs for baseline calculation
            device_id: Device identifier
        
        Returns:
            (z_score, baseline_mean, baseline_std)
        """
        for log in recent_logs:
            log_features = self.extract_features(log)
            for feature_name, value in log_features.items():
                self.update_baseline(device_id, feature_name, value)
        
        # Calculate Z-score for total_bytes (primary feature)
        primary_feature = "total_bytes"
        value = features.get(primary_feature, 0.0)
        
        # Calculate statistics BEFORE updating baseline (detect against history)
        mean, variance, std_dev = self.calculate_statistics(device_id, primary_feature)
        
      
        min_std = 20 * 1024.0 
        effective_std = max(std_dev, min_std)
        
        
        z_score = (value - mean) / effective_std

        self.update_baseline(device_id, primary_feature, value)
        
        return z_score, mean, std_dev
    
    def is_anomaly(self, z_score: float) -> bool:
        """
        Determine if Z-score indicates an anomaly
        
        Args:
            z_score: Calculated Z-score
        
        Returns:
            True if anomaly detected
        """
        return abs(z_score) >= self.threshold
    
    def get_severity(self, z_score: float) -> str:
        """
        Get alert severity based on Z-score
        
        Returns:
            Severity level: low, medium, high, critical
        """
        abs_z = abs(z_score)
        if abs_z >= 3.0:
            return "critical"
        elif abs_z >= 2.5:
            return "high"
        elif abs_z >= 2.0:
            return "medium"
        else:
            return "low"

