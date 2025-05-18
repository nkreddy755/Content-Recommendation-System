"""
Unit tests for Content Recommendation System
"""

import unittest
import os
import sys
import tempfile
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.recommendation_engine import ContentRecommendationEngine
from src.utils import DataValidator, DataProcessor, ConfigLoader


class TestContentRecommendationEngine(unittest.TestCase):
    """Test cases for ContentRecommendationEngine"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures"""
        cls.engine = ContentRecommendationEngine(master="local[1]")
        cls.test_data_path = "data/raw/content_data.csv"
    
    def test_engine_initialization(self):
        """Test if engine initializes correctly"""
        self.assertIsNotNone(self.engine.spark)
        self.assertEqual(self.engine.similarity_matrix, None)
    
    def test_load_content_data(self):
        """Test loading content data"""
        if os.path.exists(self.test_data_path):
            df = self.engine.load_content_data(self.test_data_path)
            self.assertIsNotNone(df)
            self.assertGreater(df.count(), 0)
    
    def test_preprocess_text(self):
        """Test text preprocessing"""
        if self.engine.content_df is not None:
            tokenized_df = self.engine.preprocess_text()
            self.assertIsNotNone(tokenized_df)
            columns = tokenized_df.columns
            self.assertIn("tokens", columns)
            self.assertIn("combined_text", columns)
    
    def test_extract_tfidf_features(self):
        """Test TF-IDF feature extraction"""
        if self.engine.content_df is not None:
            tokenized_df = self.engine.preprocess_text()
            tfidf_df = self.engine.extract_tfidf_features(tokenized_df)
            self.assertIsNotNone(tfidf_df)
            columns = tfidf_df.columns
            self.assertIn("tfidf_features", columns)
    
    @classmethod
    def tearDownClass(cls):
        """Clean up after tests"""
        if cls.engine:
            cls.engine.stop()


class TestDataValidator(unittest.TestCase):
    """Test cases for DataValidator"""
    
    def test_validate_recommendation_request_valid(self):
        """Test validation of valid recommendation request"""
        is_valid, message = DataValidator.validate_recommendation_request(0, 5)
        self.assertTrue(is_valid)
    
    def test_validate_recommendation_request_invalid_id(self):
        """Test validation with invalid ID"""
        is_valid, message = DataValidator.validate_recommendation_request(None, 5)
        self.assertFalse(is_valid)
    
    def test_validate_recommendation_request_invalid_num(self):
        """Test validation with invalid num_recommendations"""
        is_valid, message = DataValidator.validate_recommendation_request(0, -1)
        self.assertFalse(is_valid)
    
    def test_validate_recommendation_request_too_high(self):
        """Test validation with too high num_recommendations"""
        is_valid, message = DataValidator.validate_recommendation_request(0, 200)
        self.assertFalse(is_valid)


class TestConfigLoader(unittest.TestCase):
    """Test cases for ConfigLoader"""
    
    def test_get_default_config(self):
        """Test getting default configuration"""
        config = ConfigLoader.get_default_config()
        self.assertIn("spark", config)
        self.assertIn("model", config)
        self.assertIn("data", config)
    
    def test_load_config_file(self):
        """Test loading configuration from file"""
        if os.path.exists("config/config.json"):
            config = ConfigLoader.load_config("config/config.json")
            self.assertIsNotNone(config)


class TestDataProcessor(unittest.TestCase):
    """Test cases for DataProcessor"""
    
    def test_prepare_csv_data(self):
        """Test CSV data preparation"""
        if os.path.exists("data/raw/content_data.csv"):
            df = DataProcessor.prepare_csv_data("data/raw/content_data.csv")
            self.assertIsNotNone(df)
            self.assertGreater(len(df), 0)
            required_cols = ['id', 'title', 'description']
            for col in required_cols:
                self.assertIn(col, df.columns)


class TestPerformance(unittest.TestCase):
    """Performance and integration tests"""
    
    def test_end_to_end_workflow(self):
        """Test complete workflow"""
        try:
            # Initialize
            engine = ContentRecommendationEngine(master="local[1]")
            
            # Check if we can create sample data
            from src.recommendation_engine import create_sample_data
            
            with tempfile.TemporaryDirectory() as tmpdir:
                test_file = os.path.join(tmpdir, "test_data.csv")
                create_sample_data(test_file)
                
                # Load and process
                engine.load_content_data(test_file)
                self.assertIsNotNone(engine.content_df)
                
                engine.stop()
        except Exception as e:
            self.fail(f"End-to-end workflow failed: {str(e)}")


def run_tests(verbosity=2):
    """Run all tests"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestContentRecommendationEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestDataValidator))
    suite.addTests(loader.loadTestsFromTestCase(TestConfigLoader))
    suite.addTests(loader.loadTestsFromTestCase(TestDataProcessor))
    suite.addTests(loader.loadTestsFromTestCase(TestPerformance))
    
    runner = unittest.TextTestRunner(verbosity=verbosity)
    result = runner.run(suite)
    
    return result


if __name__ == "__main__":
    result = run_tests()
    sys.exit(0 if result.wasSuccessful() else 1)
