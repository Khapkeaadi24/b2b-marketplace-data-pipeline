#!/usr/bin/env python3
"""
B2B Marketplace Data Engineering - Demo Script
Quick demonstration of individual components
"""

import json
from b2b_scraper import MockDataGenerator, B2BMarketplaceScraper
from eda_analysis import B2BMarketplaceEDA

def demo_scraper():
    """Demonstrate the scraper functionality"""
    print("🔍 DEMO: B2B Marketplace Scraper")
    print("=" * 50)
    
    # Generate mock data
    generator = MockDataGenerator()
    products = generator.generate_mock_data(50)
    
    # Save data
    scraper = B2BMarketplaceScraper()
    scraper.scraped_data = products
    json_file, csv_file = scraper.save_data("demo_data")
    
    print(f"✅ Generated {len(products)} products")
    print(f"📁 Saved to: {json_file}")
    
    # Show sample product
    if products:
        sample = products[0]
        print(f"\n📋 Sample Product:")
        print(f"   Title: {sample.title}")
        print(f"   Category: {sample.product_category}")
        print(f"   Price: {sample.price}")
        print(f"   Supplier: {sample.supplier_name}")
        print(f"   Location: {sample.supplier_location}")
    
    return json_file

def demo_eda(data_file):
    """Demonstrate the EDA functionality"""
    print("\n📊 DEMO: Exploratory Data Analysis")
    print("=" * 50)
    
    # Load and analyze data
    eda = B2BMarketplaceEDA(data_file)
    
    # Generate summary statistics
    print("📈 Summary Statistics:")
    summary = eda.generate_summary_statistics()
    
    # Create visualizations
    print("\n📊 Creating visualizations...")
    eda.create_visualizations()
    
    # Generate word cloud
    print("☁️ Generating word cloud...")
    eda.create_word_cloud_analysis()
    
    # Business insights
    print("\n💡 Business Insights:")
    insights = eda.generate_business_insights()
    
    print(f"   • Top categories: {list(insights['top_categories'].keys())}")
    if 'price_insights' in insights:
        print(f"   • Average price: ₹{insights['price_insights']['mean_price']:,.0f}")
    print(f"   • Data quality: {insights['data_quality']['completeness_percentage']:.1f}%")

def demo_individual_components():
    """Show how to use individual components"""
    print("🚀 B2B Marketplace Data Engineering - Component Demo")
    print("=" * 60)
    
    # Demo scraper
    data_file = demo_scraper()
    
    # Demo EDA
    demo_eda(data_file)
    
    print("\n✅ Demo completed successfully!")
    print("📁 Check the generated files for detailed results")

if __name__ == "__main__":
    demo_individual_components()
