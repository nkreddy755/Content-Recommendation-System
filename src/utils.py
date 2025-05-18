"""
Utility functions for Content Recommendation System
"""

import os
import json
import logging
from datetime import datetime
import pandas as pd

logger = logging.getLogger(__name__)


class DataValidator:
    """Validates input data format and integrity"""
    
    @staticmethod
    def validate_content_data(df):
        """
        Validate content dataframe structure
        
        Args:
            df: pandas DataFrame
            
        Returns:
            tuple: (is_valid, error_message)
        """
        required_columns = ['id', 'title', 'genre', 'description']
        
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return False, f"Missing required columns: {missing_columns}"
        
        if df.empty:
            return False, "Dataset is empty"
        
        if df[['id', 'title', 'description']].isnull().any().any():
            return False, "Contains null values in required fields"
        
        return True, "Validation passed"
    
    @staticmethod
    def validate_recommendation_request(content_id, num_recommendations):
        """Validate recommendation request parameters"""
        if not isinstance(content_id, (int, str)):
            return False, "content_id must be an integer or string"
        
        if not isinstance(num_recommendations, int) or num_recommendations <= 0:
            return False, "num_recommendations must be a positive integer"
        
        if num_recommendations > 100:
            return False, "num_recommendations cannot exceed 100"
        
        return True, "Valid parameters"


class PerformanceMonitor:
    """Monitor and log system performance"""
    
    def __init__(self):
        self.metrics = {}
    
    def log_operation(self, operation_name, duration_seconds, status="success"):
        """Log operation performance"""
        metric = {
            "operation": operation_name,
            "duration_seconds": duration_seconds,
            "status": status,
            "timestamp": datetime.now().isoformat()
        }
        
        if operation_name not in self.metrics:
            self.metrics[operation_name] = []
        
        self.metrics[operation_name].append(metric)
        logger.info(f"Operation '{operation_name}' completed in {duration_seconds:.2f}s - Status: {status}")
    
    def get_average_duration(self, operation_name):
        """Get average duration for an operation"""
        if operation_name not in self.metrics:
            return None
        
        durations = [m['duration_seconds'] for m in self.metrics[operation_name]]
        return sum(durations) / len(durations) if durations else None
    
    def export_metrics(self, output_path):
        """Export metrics to JSON file"""
        with open(output_path, 'w') as f:
            json.dump(self.metrics, f, indent=2)
        logger.info(f"Metrics exported to {output_path}")


class ConfigLoader:
    """Load and manage configuration"""
    
    @staticmethod
    def load_config(config_path):
        """Load configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            logger.info(f"Configuration loaded from {config_path}")
            return config
        except FileNotFoundError:
            logger.warning(f"Config file not found at {config_path}. Using defaults.")
            return ConfigLoader.get_default_config()
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON in config file: {config_path}")
            return ConfigLoader.get_default_config()
    
    @staticmethod
    def get_default_config():
        """Return default configuration"""
        return {
            "spark": {
                "master": "local[*]",
                "driver_memory": "2g",
                "executor_memory": "2g",
                "shuffle_partitions": 4
            },
            "model": {
                "num_features": 1000,
                "similarity_threshold": 0.3,
                "default_recommendations": 5
            },
            "data": {
                "raw_data_path": "data/raw/",
                "processed_data_path": "data/processed/",
                "batch_size": 32
            },
            "logging": {
                "level": "INFO",
                "log_file": "logs/recommendation_system.log"
            }
        }


class DataProcessor:
    """Process and transform data"""
    
    @staticmethod
    def prepare_csv_data(csv_path):
        """
        Prepare CSV data for processing
        
        Args:
            csv_path (str): Path to CSV file
            
        Returns:
            pandas.DataFrame: Processed dataframe
        """
        try:
            df = pd.read_csv(csv_path)
            
            # Clean data
            df = df.dropna(subset=['id', 'title', 'description'])
            df['description'] = df['description'].fillna('')
            df['genre'] = df['genre'].fillna('Unknown')
            
            # Convert id to int if possible
            try:
                df['id'] = df['id'].astype(int)
            except ValueError:
                pass
            
            logger.info(f"Prepared {len(df)} records from {csv_path}")
            return df
        except Exception as e:
            logger.error(f"Error preparing CSV data: {str(e)}")
            raise
    
    @staticmethod
    def save_recommendations_csv(recommendations, output_path):
        """Save recommendations in CSV format"""
        try:
            data = []
            for rec in recommendations:
                for item in rec.get('recommendations', []):
                    data.append({
                        'query_id': rec['query_content_id'],
                        'query_title': rec['query_title'],
                        'recommended_id': item['id'],
                        'recommended_title': item['title'],
                        'genre': item['genre'],
                        'similarity_score': item['similarity_score']
                    })
            
            df = pd.DataFrame(data)
            df.to_csv(output_path, index=False)
            logger.info(f"Recommendations saved to CSV: {output_path}")
        except Exception as e:
            logger.error(f"Error saving recommendations to CSV: {str(e)}")
            raise


class RecommendationFormatter:
    """Format recommendation output"""
    
    @staticmethod
    def format_for_display(recommendations):
        """Format recommendations for user display"""
        formatted = f"\n{'='*70}\n"
        formatted += f"RECOMMENDATIONS FOR: {recommendations['query_title']}\n"
        formatted += f"Accuracy: {recommendations['accuracy_percentage']}%\n"
        formatted += f"{'='*70}\n\n"
        
        for i, rec in enumerate(recommendations['recommendations'], 1):
            formatted += f"{i}. {rec['title']}\n"
            formatted += f"   Genre: {rec['genre']}\n"
            formatted += f"   Similarity Score: {rec['similarity_score']:.2%}\n"
            formatted += f"   Description: {rec['description_preview']}\n\n"
        
        return formatted
    
    @staticmethod
    def format_for_json(recommendations):
        """Format recommendations as JSON"""
        return json.dumps(recommendations, indent=2)
