#!/usr/bin/env python3
"""
B2B Marketplace Exploratory Data Analysis
Author: Data Engineering Challenge Solution
Description: Comprehensive EDA for scraped B2B marketplace data
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import re
from collections import Counter
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class B2BMarketplaceEDA:
    """
    Comprehensive Exploratory Data Analysis for B2B Marketplace Data
    """
    
    def __init__(self, data_file: str):
        """Initialize EDA with data file"""
        self.data_file = data_file
        self.df = None
        self.load_data()
        self.clean_data()
        
    def load_data(self):
        """Load data from JSON or CSV file"""
        try:
            if self.data_file.endswith('.json'):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.df = pd.DataFrame(data)
            elif self.data_file.endswith('.csv'):
                self.df = pd.read_csv(self.data_file)
            else:
                raise ValueError("Unsupported file format. Please use JSON or CSV.")
                
            print(f"✅ Data loaded successfully: {len(self.df)} records")
            
        except Exception as e:
            print(f"❌ Error loading data: {str(e)}")
            raise
    
    def clean_data(self):
        """Clean and preprocess the data"""
        if self.df is None:
            return
            
        # Convert scraped_at to datetime
        if 'scraped_at' in self.df.columns:
            self.df['scraped_at'] = pd.to_datetime(self.df['scraped_at'])
        
        # Clean price data
        if 'price' in self.df.columns:
            self.df['price_numeric'] = self.df['price'].apply(self.extract_numeric_price)
        
        # Clean supplier location
        if 'supplier_location' in self.df.columns:
            self.df['city'] = self.df['supplier_location'].apply(self.extract_city)
            self.df['state'] = self.df['supplier_location'].apply(self.extract_state)
        
        # Extract minimum order quantity numeric value
        if 'minimum_order' in self.df.columns:
            self.df['moq_numeric'] = self.df['minimum_order'].apply(self.extract_moq_numeric)
        
        print("✅ Data cleaning completed")
    
    def extract_numeric_price(self, price_str):
        """Extract numeric price from price string"""
        if pd.isna(price_str) or not price_str:
            return None
        
        # Remove currency symbols and commas
        price_clean = re.sub(r'[₹$Rs.,INR\s]', '', str(price_str))
        
        try:
            return float(price_clean)
        except (ValueError, TypeError):
            return None
    
    def extract_city(self, location_str):
        """Extract city from location string"""
        if pd.isna(location_str) or not location_str:
            return None
        
        # Typically format is "City, State"
        parts = str(location_str).split(',')
        return parts[0].strip() if parts else None
    
    def extract_state(self, location_str):
        """Extract state from location string"""
        if pd.isna(location_str) or not location_str:
            return None
        
        parts = str(location_str).split(',')
        return parts[1].strip() if len(parts) > 1 else None
    
    def extract_moq_numeric(self, moq_str):
        """Extract numeric MOQ from MOQ string"""
        if pd.isna(moq_str) or not moq_str:
            return None
        
        # Extract numbers from MOQ string
        numbers = re.findall(r'\d+', str(moq_str))
        return int(numbers[0]) if numbers else None
    
    def generate_summary_statistics(self):
        """Generate comprehensive summary statistics"""
        print("\n" + "="*60)
        print("📊 DATASET OVERVIEW")
        print("="*60)
        
        # Basic info
        print(f"📋 Dataset Shape: {self.df.shape}")
        print(f"📅 Data Collection Period: {self.df['scraped_at'].min()} to {self.df['scraped_at'].max()}")
        print(f"🏪 Source Platforms: {self.df['source_platform'].unique().tolist()}")
        
        # Missing values analysis
        print(f"\n📊 Missing Values Analysis:")
        missing_data = self.df.isnull().sum()
        missing_percentage = (missing_data / len(self.df)) * 100
        missing_df = pd.DataFrame({
            'Missing Count': missing_data,
            'Missing Percentage': missing_percentage.round(2)
        })
        missing_df = missing_df[missing_df['Missing Count'] > 0].sort_values('Missing Percentage', ascending=False)
        print(missing_df)
        
        # Category distribution
        print(f"\n📈 Product Category Distribution:")
        category_counts = self.df['product_category'].value_counts()
        for category, count in category_counts.items():
            percentage = (count / len(self.df)) * 100
            print(f"  {category}: {count} ({percentage:.1f}%)")
        
        # Price statistics
        if 'price_numeric' in self.df.columns and self.df['price_numeric'].notna().any():
            price_stats = self.df['price_numeric'].describe()
            print(f"\n💰 Price Statistics (₹):")
            print(f"  Mean: ₹{price_stats['mean']:,.0f}")
            print(f"  Median: ₹{price_stats['50%']:,.0f}")
            print(f"  Min: ₹{price_stats['min']:,.0f}")
            print(f"  Max: ₹{price_stats['max']:,.0f}")
            print(f"  Std Dev: ₹{price_stats['std']:,.0f}")
        
        # Location analysis
        if 'city' in self.df.columns:
            top_cities = self.df['city'].value_counts().head(10)
            print(f"\n🏙️ Top 10 Cities by Supplier Count:")
            for city, count in top_cities.items():
                print(f"  {city}: {count}")
        
        return {
            'shape': self.df.shape,
            'missing_values': missing_df,
            'categories': category_counts,
            'price_stats': self.df['price_numeric'].describe() if 'price_numeric' in self.df.columns else None
        }
    
    def create_visualizations(self):
        """Create comprehensive visualizations"""
        fig, axes = plt.subplots(3, 3, figsize=(20, 16))
        fig.suptitle('B2B Marketplace Data Analysis', fontsize=16, fontweight='bold')
        
        # 1. Category Distribution
        category_counts = self.df['product_category'].value_counts()
        axes[0, 0].pie(category_counts.values, labels=category_counts.index, autopct='%1.1f%%', startangle=90)
        axes[0, 0].set_title('Product Category Distribution', fontsize=12, fontweight='bold')
        
        # 2. Price Distribution
        if 'price_numeric' in self.df.columns and self.df['price_numeric'].notna().any():
            price_data = self.df['price_numeric'].dropna()
            # Remove outliers for better visualization
            Q1 = price_data.quantile(0.25)
            Q3 = price_data.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            filtered_prices = price_data[(price_data >= lower_bound) & (price_data <= upper_bound)]
            
            axes[0, 1].hist(filtered_prices, bins=50, alpha=0.7, color='skyblue', edgecolor='black')
            axes[0, 1].set_xlabel('Price (₹)')
            axes[0, 1].set_ylabel('Frequency')
            axes[0, 1].set_title('Price Distribution (Outliers Removed)', fontsize=12, fontweight='bold')
            axes[0, 1].ticklabel_format(style='plain', axis='x')
        
        # 3. Top Cities
        if 'city' in self.df.columns:
            top_cities = self.df['city'].value_counts().head(10)
            axes[0, 2].barh(range(len(top_cities)), top_cities.values)
            axes[0, 2].set_yticks(range(len(top_cities)))
            axes[0, 2].set_yticklabels(top_cities.index)
            axes[0, 2].set_xlabel('Number of Suppliers')
            axes[0, 2].set_title('Top 10 Cities by Supplier Count', fontsize=12, fontweight='bold')
            axes[0, 2].invert_yaxis()
        
        # 4. Price by Category Box Plot
        if 'price_numeric' in self.df.columns and self.df['price_numeric'].notna().any():
            price_category_data = []
            categories = []
            for category in self.df['product_category'].unique():
                cat_prices = self.df[self.df['product_category'] == category]['price_numeric'].dropna()
                if len(cat_prices) > 0:
                    # Remove extreme outliers
                    Q1 = cat_prices.quantile(0.25)
                    Q3 = cat_prices.quantile(0.75)
                    IQR = Q3 - Q1
                    filtered_prices = cat_prices[(cat_prices >= Q1 - 1.5*IQR) & (cat_prices <= Q3 + 1.5*IQR)]
                    if len(filtered_prices) > 0:
                        price_category_data.append(filtered_prices)
                        categories.append(category[:15])  # Truncate long names
            
            if price_category_data:
                axes[1, 0].boxplot(price_category_data, labels=categories)
                axes[1, 0].tick_params(axis='x', rotation=45)
                axes[1, 0].set_ylabel('Price (₹)')
                axes[1, 0].set_title('Price Distribution by Category', fontsize=12, fontweight='bold')
                axes[1, 0].set_yscale('log')  # Use log scale for better visualization
        
        # 5. State Distribution
        if 'state' in self.df.columns:
            state_counts = self.df['state'].value_counts().head(8)
            axes[1, 1].bar(range(len(state_counts)), state_counts.values, color='lightcoral')
            axes[1, 1].set_xticks(range(len(state_counts)))
            axes[1, 1].set_xticklabels([s[:10] for s in state_counts.index], rotation=45)
            axes[1, 1].set_ylabel('Number of Suppliers')
            axes[1, 1].set_title('Top States by Supplier Count', fontsize=12, fontweight='bold')
        
        # 6. MOQ Distribution
        if 'moq_numeric' in self.df.columns and self.df['moq_numeric'].notna().any():
            moq_data = self.df['moq_numeric'].dropna()
            # Remove extreme outliers
            moq_filtered = moq_data[moq_data <= moq_data.quantile(0.95)]
            axes[1, 2].hist(moq_filtered, bins=30, alpha=0.7, color='lightgreen', edgecolor='black')
            axes[1, 2].set_xlabel('Minimum Order Quantity')
            axes[1, 2].set_ylabel('Frequency')
            axes[1, 2].set_title('MOQ Distribution', fontsize=12, fontweight='bold')
        
        # 7. Supplier Name Analysis
        if 'supplier_name' in self.df.columns:
            supplier_counts = self.df['supplier_name'].value_counts().head(10)
            axes[2, 0].barh(range(len(supplier_counts)), supplier_counts.values, color='gold')
            axes[2, 0].set_yticks(range(len(supplier_counts)))
            axes[2, 0].set_yticklabels([s[:20] for s in supplier_counts.index])
            axes[2, 0].set_xlabel('Number of Products')
            axes[2, 0].set_title('Top 10 Suppliers by Product Count', fontsize=12, fontweight='bold')
            axes[2, 0].invert_yaxis()
        
        # 8. Data Quality Score
        completeness_scores = []
        columns_to_check = ['title', 'price', 'supplier_name', 'supplier_location', 'description']
        
        for idx, row in self.df.iterrows():
            score = sum(1 for col in columns_to_check if pd.notna(row.get(col)) and row.get(col))
            completeness_scores.append(score / len(columns_to_check) * 100)
        
        axes[2, 1].hist(completeness_scores, bins=20, alpha=0.7, color='purple', edgecolor='black')
        axes[2, 1].set_xlabel('Data Completeness Score (%)')
        axes[2, 1].set_ylabel('Number of Records')
        axes[2, 1].set_title('Data Quality Distribution', fontsize=12, fontweight='bold')
        
        # 9. Scraping Timeline
        if 'scraped_at' in self.df.columns:
            self.df['scrape_date'] = self.df['scraped_at'].dt.date
            timeline_counts = self.df['scrape_date'].value_counts().sort_index()
            axes[2, 2].plot(timeline_counts.index, timeline_counts.values, marker='o', linestyle='-', color='red')
            axes[2, 2].set_xlabel('Scrape Date')
            axes[2, 2].set_ylabel('Records Scraped')
            axes[2, 2].set_title('Data Collection Timeline', fontsize=12, fontweight='bold')
            axes[2, 2].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig('b2b_marketplace_eda_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("📊 Visualizations saved as 'b2b_marketplace_eda_analysis.png'")
    
    def create_word_cloud_analysis(self):
        """Create word cloud from product titles and descriptions"""
        # Combine titles and descriptions
        text_data = []
        
        if 'title' in self.df.columns:
            text_data.extend(self.df['title'].dropna().tolist())
        
        if 'description' in self.df.columns:
            text_data.extend(self.df['description'].dropna().tolist())
        
        if not text_data:
            print("⚠️ No text data available for word cloud")
            return
        
        # Combine all text
        combined_text = ' '.join(text_data)
        
        # Clean text
        cleaned_text = re.sub(r'[^\w\s]', '', combined_text.lower())
        
        # Create word cloud
        wordcloud = WordCloud(
            width=1200, 
            height=800, 
            background_color='white',
            max_words=100,
            colormap='viridis'
        ).generate(cleaned_text)
        
        # Display word cloud
        plt.figure(figsize=(15, 10))
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis('off')
        plt.title('B2B Marketplace - Product Keywords', fontsize=16, fontweight='bold', pad=20)
        plt.tight_layout()
        plt.savefig('wordcloud_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("☁️ Word cloud saved as 'wordcloud_analysis.png'")
    
    def generate_business_insights(self):
        """Generate business insights and recommendations"""
        insights = {}
        
        # Category insights
        category_insights = self.df['product_category'].value_counts()
        insights['top_categories'] = category_insights.head(3).to_dict()
        
        # Price insights
        if 'price_numeric' in self.df.columns and self.df['price_numeric'].notna().any():
            price_stats = self.df['price_numeric'].describe()
            insights['price_insights'] = {
                'mean_price': price_stats['mean'],
                'median_price': price_stats['50%'],
                'price_range': (price_stats['min'], price_stats['max'])
            }
        
        # Geographic insights
        if 'city' in self.df.columns:
            city_insights = self.df['city'].value_counts()
            insights['top_cities'] = city_insights.head(5).to_dict()
        
        # Data quality insights
        missing_data = self.df.isnull().sum()
        completeness = ((len(self.df) - missing_data) / len(self.df) * 100).mean()
        insights['data_quality'] = {
            'completeness_percentage': completeness,
            'total_records': len(self.df)
        }
        
        return insights

def main():
    """Main function for standalone execution"""
    import sys
    
    if len(sys.argv) > 1:
        data_file = sys.argv[1]
    else:
        # Auto-detect the most recent data file
        import glob
        json_files = glob.glob("b2b_marketplace_sample_*.json")
        if json_files:
            data_file = sorted(json_files)[-1]
            print(f"Auto-detected data file: {data_file}")
        else:
            print("No data files found. Please run the scraper first.")
            return 1
    
    try:
        # Initialize EDA
        eda = B2BMarketplaceEDA(data_file)
        
        # Generate analysis
        print("Generating summary statistics...")
        eda.generate_summary_statistics()
        
        print("Creating visualizations...")
        eda.create_visualizations()
        
        print("Generating word cloud...")
        eda.create_word_cloud_analysis()
        
        print("Generating business insights...")
        insights = eda.generate_business_insights()
        
        print("✅ EDA analysis completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())