"""
Flask REST API for Content Recommendation System
Provides REST endpoints to get recommendations
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import os
import sys
from datetime import datetime
import time

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.recommendation_engine import ContentRecommendationEngine
from src.utils import DataValidator, PerformanceMonitor, RecommendationFormatter

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/api.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Global engine instance
engine = None
monitor = PerformanceMonitor()


def initialize_engine():
    """Initialize the recommendation engine"""
    global engine
    try:
        logger.info("Initializing recommendation engine...")
        engine = ContentRecommendationEngine(master="local[*]")
        
        # Load data
        data_path = "data/raw/content_data.csv"
        if not os.path.exists(data_path):
            logger.warning(f"Data file not found. Creating sample data...")
            from src.recommendation_engine import create_sample_data
            create_sample_data(data_path)
        
        engine.load_content_data(data_path)
        tokenized_df = engine.preprocess_text()
        tfidf_df = engine.extract_tfidf_features(tokenized_df)
        engine.compute_similarity_matrix(tfidf_df)
        
        logger.info("Engine initialized successfully!")
    except Exception as e:
        logger.error(f"Failed to initialize engine: {str(e)}")
        raise


@app.before_request
def startup():
    """Startup hook"""
    global engine
    if engine is None:
        initialize_engine()


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "engine_initialized": engine is not None
    }), 200


@app.route('/api/recommendations/<content_id>', methods=['GET'])
def get_recommendations(content_id):
    """
    Get recommendations for a specific content item
    
    Query parameters:
        - num_recommendations (int, default=5): Number of recommendations to return
        - threshold (float, default=0.3): Minimum similarity threshold
    
    Returns:
        JSON with recommendations
    """
    start_time = time.time()
    
    try:
        # Parse parameters
        num_recommendations = request.args.get('num_recommendations', 5, type=int)
        threshold = request.args.get('threshold', 0.3, type=float)
        
        # Validate parameters
        is_valid, message = DataValidator.validate_recommendation_request(content_id, num_recommendations)
        if not is_valid:
            logger.warning(f"Invalid request parameters: {message}")
            return jsonify({"error": message}), 400
        
        if not (0 <= threshold <= 1):
            return jsonify({"error": "Threshold must be between 0 and 1"}), 400
        
        # Get recommendations
        logger.info(f"Fetching {num_recommendations} recommendations for content_id: {content_id}")
        recommendations = engine.get_recommendations(
            content_id=int(content_id),
            num_recommendations=num_recommendations,
            similarity_threshold=threshold
        )
        
        # Log performance
        duration = time.time() - start_time
        monitor.log_operation("get_recommendations", duration)
        
        return jsonify({
            "success": True,
            "data": recommendations,
            "processing_time_seconds": round(duration, 3)
        }), 200
    
    except Exception as e:
        duration = time.time() - start_time
        monitor.log_operation("get_recommendations", duration, status="error")
        logger.error(f"Error getting recommendations: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/api/batch-recommendations', methods=['POST'])
def batch_recommendations():
    """
    Get recommendations for multiple content items
    
    Request body:
    {
        "content_ids": [0, 1, 2],
        "num_recommendations": 5
    }
    
    Returns:
        JSON with recommendations for each item
    """
    start_time = time.time()
    
    try:
        data = request.get_json()
        if not data or 'content_ids' not in data:
            return jsonify({"error": "Missing required parameter: content_ids"}), 400
        
        content_ids = data.get('content_ids', [])
        num_recommendations = data.get('num_recommendations', 5)
        
        if not isinstance(content_ids, list) or len(content_ids) == 0:
            return jsonify({"error": "content_ids must be a non-empty list"}), 400
        
        logger.info(f"Processing batch recommendations for {len(content_ids)} items")
        
        recommendations = engine.batch_recommendations(content_ids, num_recommendations)
        
        duration = time.time() - start_time
        monitor.log_operation("batch_recommendations", duration)
        
        return jsonify({
            "success": True,
            "count": len(recommendations),
            "data": recommendations,
            "processing_time_seconds": round(duration, 3)
        }), 200
    
    except Exception as e:
        duration = time.time() - start_time
        monitor.log_operation("batch_recommendations", duration, status="error")
        logger.error(f"Error in batch recommendations: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/api/content/<content_id>', methods=['GET'])
def get_content_details(content_id):
    """Get details of a specific content item"""
    try:
        if engine.content_df is None:
            return jsonify({"error": "Content data not loaded"}), 400
        
        content_list = engine.content_df.collect()
        content_index = int(content_id)
        
        if content_index >= len(content_list) or content_index < 0:
            return jsonify({"error": f"Content ID {content_id} not found"}), 404
        
        content = content_list[content_index]
        return jsonify({
            "success": True,
            "data": {
                "id": content.id,
                "title": content.title,
                "genre": content.genre,
                "description": content.description
            }
        }), 200
    
    except Exception as e:
        logger.error(f"Error getting content details: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/content/list', methods=['GET'])
def list_content():
    """List all available content items"""
    try:
        if engine.content_df is None:
            return jsonify({"error": "Content data not loaded"}), 400
        
        limit = request.args.get('limit', 10, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        content_list = engine.content_df.collect()
        total = len(content_list)
        
        items = []
        for i in range(offset, min(offset + limit, total)):
            content = content_list[i]
            items.append({
                "id": content.id,
                "title": content.title,
                "genre": content.genre
            })
        
        return jsonify({
            "success": True,
            "total": total,
            "offset": offset,
            "limit": limit,
            "count": len(items),
            "data": items
        }), 200
    
    except Exception as e:
        logger.error(f"Error listing content: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    """Get performance metrics"""
    try:
        return jsonify({
            "success": True,
            "metrics": monitor.metrics,
            "averages": {
                op: monitor.get_average_duration(op)
                for op in monitor.metrics.keys()
            }
        }), 200
    except Exception as e:
        logger.error(f"Error getting metrics: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/about', methods=['GET'])
def about():
    """Get information about the API"""
    return jsonify({
        "name": "Content Recommendation System",
        "version": "1.0.0",
        "description": "A recommendation engine using PySpark and TF-IDF",
        "features": [
            "Netflix-like content recommendations",
            "Distributed processing with PySpark",
            "TF-IDF vectorization",
            "Cosine similarity matching",
            "Batch processing support"
        ],
        "endpoints": {
            "GET /api/health": "Health check",
            "GET /api/recommendations/<content_id>": "Get recommendations for a content item",
            "POST /api/batch-recommendations": "Get recommendations for multiple items",
            "GET /api/content/<content_id>": "Get content details",
            "GET /api/content/list": "List all content",
            "GET /api/metrics": "Get performance metrics",
            "GET /api/about": "About this API"
        }
    }), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    logger.info("Starting Content Recommendation API Server...")
    logger.info("Server running on http://localhost:5000")
    logger.info("API Documentation: http://localhost:5000/api/about")
    app.run(debug=True, host="0.0.0.0", port=5000)
