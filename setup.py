from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="content-recommendation-system",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A Netflix-like content recommendation engine using PySpark and TF-IDF",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ContentRecommendationSystem",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=[
        "pyspark>=3.4.0",
        "scikit-learn>=1.2.0",
        "numpy>=1.23.0",
        "pandas>=1.5.0",
        "flask>=2.3.0",
        "flask-cors>=4.0.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "recommendation-engine=src.recommendation_engine:main",
        ],
    },
)
