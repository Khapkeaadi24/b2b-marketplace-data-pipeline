# B2B Marketplace Data Engineering Challenge

Complete solution for Slooze take-home challenge - Data collection and EDA for B2B marketplaces.

## Quick Start

### Install Dependencies
```bash
pip install -r requirements_txt.txt
```

### Run Complete Pipeline
```bash
python3 main_pipeline.py --products 500
```

### Run Individual Components
```bash
# Data collection only
python3 b2b_scraper.py

# EDA analysis only  
python3 eda_analysis.py

# Quick demo
python3 demo.py
```

## Files Generated
- `b2b_marketplace_sample_*.json` - Raw data
- `b2b_marketplace_sample_*.csv` - Processed data  
- `b2b_marketplace_eda_analysis.png` - Visualizations
- `wordcloud_analysis.png` - Keyword analysis

## Features
- Web scraper with anti-detection measures
- 5 product categories (Industrial, Electronics, Textiles, Chemicals, Agriculture)
- Comprehensive EDA with 9 visualizations
- Geographic and price analysis
- Business insights and recommendations
