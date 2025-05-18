# Quick Start Guide

## ⚡ 30-Second Setup

### Windows
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create directories
mkdir data\raw data\processed logs

# 3. Run the system
python src/recommendation_engine.py
```

### macOS/Linux
```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create directories
mkdir -p data/raw data/processed logs

# 4. Run the system
python src/recommendation_engine.py
```

---

## 🚀 Running the API Server

```bash
# Activate environment (if not already active)
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows

# Start the server
python src/api.py

# Server will be running at http://localhost:5000
```

---

## 📋 Basic Operations

### 1. Get Recommendations
```bash
curl "http://localhost:5000/api/recommendations/0"
```

### 2. Get Multiple Recommendations
```bash
curl -X POST "http://localhost:5000/api/batch-recommendations" \
  -H "Content-Type: application/json" \
  -d '{"content_ids": [0, 1, 2], "num_recommendations": 5}'
```

### 3. Check Health
```bash
curl "http://localhost:5000/api/health"
```

### 4. List All Content
```bash
curl "http://localhost:5000/api/content/list"
```

---

## 📊 Expected Output

When running the recommendation engine, you should see:
```
2024-01-15 10:30:45 - INFO - Content Recommendation System Started
2024-01-15 10:30:46 - INFO - Spark session initialized
2024-01-15 10:30:47 - INFO - Loaded 10 content items
2024-01-15 10:30:48 - INFO - Text preprocessing completed
2024-01-15 10:30:49 - INFO - TF-IDF features extracted
...
============================================================
RECOMMENDATIONS
============================================================
{
  "query_content_id": 0,
  "query_title": "Stranger Things",
  "recommendations": [
    {
      "id": 6,
      "title": "Dark",
      "similarity_score": 0.87
    }
  ]
}
```

---

## 🔧 Common Commands

| Command | Purpose |
|---------|---------|
| `python src/recommendation_engine.py` | Run main engine |
| `python src/api.py` | Start REST API server |
| `python -m pytest tests/` | Run tests |
| `pip freeze > requirements.txt` | Update dependencies |

---

## 📝 Folder Structure

```
ContentRecommendationSystem/
├── src/                    # Source code
├── data/                   # Data folder
│   ├── raw/               # Input data
│   └── processed/         # Output data
├── logs/                  # Log files
├── tests/                 # Test files
├── config/                # Configuration
├── requirements.txt       # Dependencies
└── README.md             # Full documentation
```

---

## ⚠️ Troubleshooting

| Error | Solution |
|-------|----------|
| Module not found | Activate virtual environment: `source venv/bin/activate` |
| Port 5000 in use | Change port in `src/api.py` or kill process on port 5000 |
| Java not found | Install JDK 8+ and set JAVA_HOME |
| Out of memory | Increase memory in `config/config.json` |

---

## 📚 Full Documentation

See `README.md` for:
- ✅ Complete installation guide for Windows/macOS/Linux
- ✅ Full API documentation
- ✅ Configuration options
- ✅ Usage examples
- ✅ Troubleshooting guide
- ✅ Performance metrics

---

## 💡 Next Steps

1. Run the system with sample data
2. Check the logs in `logs/` directory
3. Access the API at http://localhost:5000/api/about
4. Read the full README.md for advanced usage
5. Add your own content data to `data/raw/content_data.csv`

---

**Happy recommending!** 🎬
