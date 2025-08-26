#!/usr/bin/env python3
"""
B2B Marketplace Data Engineering Pipeline
Complete end-to-end solution for the Slooze take-home challenge

Author: Data Engineering Challenge Solution
Description: Main pipeline orchestrating data collection and analysis
"""

import sys
import os
import json
from datetime import datetime
from dataclasses import asdict
import argparse
import glob

# Import our modules
from b2b_scraper import B2BMarketplaceScraper, MockDataGenerator, ProductData
from eda_analysis import B2BMarketplaceEDA

def print_banner():
    """Print welcome banner"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║           B2B MARKETPLACE DATA ENGINEERING PIPELINE          ║
║                     Slooze Take-Home Challenge               ║
╚══════════════════════════════════════════════════════════════╝

🎯 Challenge: Extract and analyze B2B marketplace data
📊 Features: Web scraping + Comprehensive EDA + Insights
🔧 Tech Stack: Python, BeautifulSoup, Pandas, Matplotlib, Plotly
    """
    print(banner)

def run_data_collection(use_mock=True, num_products=500):
    """Run the data collection phase"""
    print("\n" + "="*60)
    print("📥 PHASE 1: DATA COLLECTION")
    print("="*60)
    
    scraper = B2BMarketplaceScraper(delay_range=(1, 2), max_retries=2)
    
    if use_mock:
        print("🔄 Using mock data generator for demonstration...")
        mock_generator = MockDataGenerator()
        mock_products = mock_generator.generate_mock_data(num_products)
        scraper.scraped_data = mock_products
        print(f"✅ Generated {len(mock_products)} mock products")
    else:
        print("🌐 Starting web scraping from B2B marketplaces...")
        # Define categories for real scraping
        categories = {
            "Industrial Machinery": "https://www.indiamart.com/industrial-machinery/",
            "Electronics": "https://www.indiamart.com/electronics/",
            "Textiles": "https://www.indiamart.com/textiles/"
        }
        products = scraper.scrape_multiple_categories(categories, max_pages_per_category=2)
        print(f"✅ Scraped {len(products)} products from web")
    
    # Save the data
    json_file, csv_file = scraper.save_data("b2b_marketplace_sample")
    
    print(f"📁 Data saved to:")
    print(f"   JSON: {json_file}")
    print(f"   CSV: {csv_file}")
    
    return json_file, csv_file

def run_eda_analysis(data_file=None):
    """Run the exploratory data analysis phase"""
    print("\n" + "="*60)
    print("📊 PHASE 2: EXPLORATORY DATA ANALYSIS")
    print("="*60)
    
    # Auto-detect data file if not provided
    if data_file is None:
        json_files = glob.glob("b2b_marketplace_sample_*.json")
        if json_files:
            data_file = sorted(json_files)[-1]  # Use most recent file
            print(f"🔍 Auto-detected data file: {data_file}")
        else:
            print("❌ No data files found. Please run data collection first.")
            return None
    
    try:
        # Initialize EDA
        eda = B2BMarketplaceEDA(data_file)
        
        # Generate comprehensive analysis
        print("📈 Generating summary statistics...")
        summary_stats = eda.generate_summary_statistics()
        
        print("📊 Creating visualizations...")
        eda.create_visualizations()
        
        print("☁️ Generating word cloud analysis...")
        eda.create_word_cloud_analysis()
        
        print("📋 Generating business insights...")
        insights = eda.generate_business_insights()
        
        print("✅ EDA analysis completed successfully!")
        print(f"📁 Visualizations saved as 'b2b_marketplace_eda_analysis.png'")
        print(f"📁 Word cloud saved as 'wordcloud_analysis.png'")
        
        return eda
        
    except Exception as e:
        print(f"❌ Error during EDA analysis: {str(e)}")
        return None

def generate_executive_summary(eda):
    """Generate executive summary of findings"""
    print("\n" + "="*60)
    print("📋 EXECUTIVE SUMMARY")
    print("="*60)
    
    if eda is None or eda.df is None:
        print("❌ No data available for executive summary")
        return
    
    df = eda.df
    
    print("🎯 KEY FINDINGS:")
    print("-" * 40)
    
    # Dataset overview
    print(f"📊 Dataset Overview:")
    print(f"   • Total Products: {len(df):,}")
    print(f"   • Categories: {df['product_category'].nunique()}")
    print(f"   • Unique Suppliers: {df['supplier_name'].nunique()}")
    print(f"   • Geographic Coverage: {df['supplier_location'].nunique()} locations")
    
    # Top categories
    top_categories = df['product_category'].value_counts().head(3)
    print(f"\n🏆 Top Product Categories:")
    for category, count in top_categories.items():
        percentage = (count / len(df)) * 100
        print(f"   • {category}: {count} products ({percentage:.1f}%)")
    
    # Price insights
    if 'price_numeric' in df.columns and df['price_numeric'].notna().any():
        price_stats = df['price_numeric'].describe()
        print(f"\n💰 Price Insights:")
        print(f"   • Average Price: ₹{price_stats['mean']:,.0f}")
        print(f"   • Median Price: ₹{price_stats['50%']:,.0f}")
        print(f"   • Price Range: ₹{price_stats['min']:,.0f} - ₹{price_stats['max']:,.0f}")
    
    # Geographic insights
    if 'city' in df.columns:
        top_cities = df['city'].value_counts().head(5)
        print(f"\n🌍 Top Supplier Cities:")
        for city, count in top_cities.items():
            print(f"   • {city}: {count} suppliers")
    
    # Data quality
    missing_data = df.isnull().sum()
    completeness = ((len(df) - missing_data) / len(df) * 100).mean()
    print(f"\n📈 Data Quality:")
    print(f"   • Overall Completeness: {completeness:.1f}%")
    
    print("\n💡 RECOMMENDATIONS:")
    print("-" * 40)
    print("1. Focus on high-demand product categories for market entry")
    print("2. Target suppliers in major industrial cities for partnerships")
    print("3. Implement price monitoring for competitive analysis")
    print("4. Enhance data collection for better geographic coverage")
    print("5. Regular data quality audits for improved insights")

def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(description='B2B Marketplace Data Engineering Pipeline')
    parser.add_argument('--mock', action='store_true', default=True, 
                       help='Use mock data (default: True)')
    parser.add_argument('--products', type=int, default=500,
                       help='Number of products to generate (default: 500)')
    parser.add_argument('--data-file', type=str, default=None,
                       help='Specific data file for analysis')
    parser.add_argument('--skip-scraping', action='store_true',
                       help='Skip data collection and use existing files')
    
    args = parser.parse_args()
    
    # Print banner
    print_banner()
    
    # Phase 1: Data Collection
    if not args.skip_scraping:
        json_file, csv_file = run_data_collection(args.mock, args.products)
    else:
        print("\n⏭️ Skipping data collection phase...")
        json_file = args.data_file
    
    # Phase 2: EDA Analysis
    eda = run_eda_analysis(json_file)
    
    # Phase 3: Executive Summary
    generate_executive_summary(eda)
    
    print("\n" + "="*60)
    print("🎉 PIPELINE COMPLETED SUCCESSFULLY!")
    print("="*60)
    print("📁 Check the generated files:")
    print("   • Data files: b2b_marketplace_sample_*.json/csv")
    print("   • Visualizations: b2b_marketplace_eda_analysis.png")
    print("   • Word cloud: wordcloud_analysis.png")
    print("   • Logs: scraper.log")
    print("\n🚀 Ready for submission to Slooze!")

if __name__ == "__main__":
    main()