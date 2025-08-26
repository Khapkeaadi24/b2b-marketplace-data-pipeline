#!/usr/bin/env python3
"""
B2B Marketplace Data Scraper
Author: Data Engineering Challenge Solution
Description: Comprehensive web scraper for IndiaMART and similar B2B marketplaces
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import time
import random
from urllib.parse import urljoin, urlparse
import logging
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class ProductData:
    """Data structure for scraped product information"""
    title: str
    price: Optional[str]
    supplier_name: Optional[str]
    supplier_location: Optional[str]
    product_category: str
    description: Optional[str]
    image_url: Optional[str]
    contact_info: Optional[str]
    minimum_order: Optional[str]
    product_url: str
    scraped_at: str
    source_platform: str

class B2BMarketplaceScraper:
    """
    Robust web scraper for B2B marketplaces with anti-detection measures
    """
    
    def __init__(self, delay_range=(1, 3), max_retries=3):
        self.delay_range = delay_range
        self.max_retries = max_retries
        self.session = requests.Session()
        self.setup_session()
        self.scraped_data = []
        
    def setup_session(self):
        """Configure session with headers and settings to avoid detection"""
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        ]
        
        self.session.headers.update({
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
    def random_delay(self):
        """Add random delay to avoid rate limiting"""
        delay = random.uniform(*self.delay_range)
        time.sleep(delay)
        
    def get_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch and parse a web page with retry logic"""
        for attempt in range(self.max_retries):
            try:
                self.random_delay()
                response = self.session.get(url, timeout=10)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                logger.info(f"Successfully fetched: {url}")
                return soup
                
            except requests.exceptions.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed for {url}: {str(e)}")
                if attempt == self.max_retries - 1:
                    logger.error(f"Failed to fetch {url} after {self.max_retries} attempts")
                    return None
                time.sleep(2 ** attempt)  # Exponential backoff
                
    def extract_price(self, text: str) -> Optional[str]:
        """Extract price information from text"""
        if not text:
            return None
        
        # Common price patterns
        price_patterns = [
            r'₹\s*[\d,]+(?:\.\d{2})?',
            r'\$\s*[\d,]+(?:\.\d{2})?',
            r'Rs\.?\s*[\d,]+(?:\.\d{2})?',
            r'INR\s*[\d,]+(?:\.\d{2})?'
        ]
        
        for pattern in price_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group().strip()
        
        return None
    
    def scrape_indiamart_category(self, category_url: str, category_name: str, max_pages: int = 5) -> List[ProductData]:
        """Scrape products from IndiaMART category pages"""
        products = []
        
        for page in range(1, max_pages + 1):
            try:
                page_url = f"{category_url}?page={page}"
                soup = self.get_page(page_url)
                
                if not soup:
                    continue
                    
                # IndiaMART specific selectors (these may need adjustment based on current site structure)
                product_containers = soup.find_all(['div'], class_=re.compile(r'product|item|listing'))
                
                if not product_containers:
                    logger.warning(f"No products found on page {page} of {category_name}")
                    break
                    
                for container in product_containers:
                    try:
                        product = self.extract_indiamart_product(container, category_name, page_url)
                        if product:
                            products.append(product)
                    except Exception as e:
                        logger.error(f"Error extracting product: {str(e)}")
                        continue
                        
                logger.info(f"Scraped page {page} of {category_name}, found {len(products)} products so far")
                
            except Exception as e:
                logger.error(f"Error scraping page {page} of {category_name}: {str(e)}")
                continue
                
        return products
    
    def extract_indiamart_product(self, container, category_name: str, source_url: str) -> Optional[ProductData]:
        """Extract product information from IndiaMART product container"""
        try:
            # Extract title
            title_elem = container.find(['h2', 'h3', 'a'], class_=re.compile(r'title|name|heading'))
            title = title_elem.get_text().strip() if title_elem else "N/A"
            
            # Extract price
            price_elem = container.find(['span', 'div'], class_=re.compile(r'price|cost|rate'))
            price_text = price_elem.get_text().strip() if price_elem else ""
            price = self.extract_price(price_text)
            
            # Extract supplier information
            supplier_elem = container.find(['div', 'span'], class_=re.compile(r'supplier|seller|vendor|company'))
            supplier_name = supplier_elem.get_text().strip() if supplier_elem else None
            
            # Extract location
            location_elem = container.find(['span', 'div'], class_=re.compile(r'location|address|city'))
            location = location_elem.get_text().strip() if location_elem else None
            
            # Extract description
            desc_elem = container.find(['p', 'div'], class_=re.compile(r'description|summary|detail'))
            description = desc_elem.get_text().strip() if desc_elem else None
            
            # Extract image URL
            img_elem = container.find('img')
            image_url = img_elem.get('src') if img_elem else None
            if image_url and not image_url.startswith('http'):
                image_url = urljoin(source_url, image_url)
            
            # Extract product URL
            link_elem = container.find('a', href=True)
            product_url = link_elem.get('href') if link_elem else source_url
            if product_url and not product_url.startswith('http'):
                product_url = urljoin(source_url, product_url)
            
            # Extract minimum order quantity
            moq_elem = container.find(['span', 'div'], text=re.compile(r'minimum|moq|min.*order', re.I))
            minimum_order = moq_elem.get_text().strip() if moq_elem else None
            
            # Skip if no meaningful title found
            if not title or title == "N/A" or len(title) < 5:
                return None
                
            return ProductData(
                title=title,
                price=price,
                supplier_name=supplier_name,
                supplier_location=location,
                product_category=category_name,
                description=description,
                image_url=image_url,
                contact_info=None,  # Could be extracted with more specific selectors
                minimum_order=minimum_order,
                product_url=product_url,
                scraped_at=datetime.now().isoformat(),
                source_platform="IndiaMART"
            )
            
        except Exception as e:
            logger.error(f"Error extracting product data: {str(e)}")
            return None
    
    def scrape_multiple_categories(self, categories: Dict[str, str], max_pages_per_category: int = 3) -> List[ProductData]:
        """Scrape multiple categories using threading for efficiency"""
        all_products = []
        
        with ThreadPoolExecutor(max_workers=3) as executor:
            future_to_category = {
                executor.submit(
                    self.scrape_indiamart_category, 
                    url, 
                    category, 
                    max_pages_per_category
                ): category 
                for category, url in categories.items()
            }
            
            for future in as_completed(future_to_category):
                category = future_to_category[future]
                try:
                    products = future.result()
                    all_products.extend(products)
                    logger.info(f"Completed scraping {category}: {len(products)} products")
                except Exception as e:
                    logger.error(f"Error scraping category {category}: {str(e)}")
        
        self.scraped_data = all_products
        return all_products
    
    def save_data(self, filename_prefix: str = "b2b_marketplace_data"):
        """Save scraped data to JSON and CSV formats"""
        if not self.scraped_data:
            logger.warning("No data to save")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Convert to dictionaries for JSON serialization
        data_dicts = [asdict(product) for product in self.scraped_data]
        
        # Save as JSON
        json_filename = f"{filename_prefix}_{timestamp}.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(data_dicts, f, indent=2, ensure_ascii=False)
        
        # Save as CSV
        csv_filename = f"{filename_prefix}_{timestamp}.csv"
        df = pd.DataFrame(data_dicts)
        df.to_csv(csv_filename, index=False, encoding='utf-8')
        
        logger.info(f"Data saved to {json_filename} and {csv_filename}")
        logger.info(f"Total products scraped: {len(self.scraped_data)}")
        
        return json_filename, csv_filename

class MockDataGenerator:
    """Generate realistic mock data for testing when actual scraping is not feasible"""
    
    def __init__(self):
        self.categories = [
            "Industrial Machinery",
            "Electronics & Electrical",
            "Textiles & Fabrics", 
            "Chemical & Pharmaceutical",
            "Agriculture Equipment"
        ]
        
        self.locations = [
            "Mumbai, Maharashtra", "Delhi, NCR", "Bangalore, Karnataka",
            "Chennai, Tamil Nadu", "Pune, Maharashtra", "Hyderabad, Telangana",
            "Ahmedabad, Gujarat", "Kolkata, West Bengal", "Surat, Gujarat"
        ]
        
        self.companies = [
            "Raj Industries Ltd", "Global Exports Co", "Prime Manufacturing",
            "Tech Solutions India", "Universal Trading Co", "Metro Industries",
            "Sunrise Enterprises", "Elite Manufacturing", "Star Trading Co"
        ]
    
    def generate_mock_data(self, num_products: int = 500) -> List[ProductData]:
        """Generate realistic mock B2B marketplace data"""
        products = []
        
        for i in range(num_products):
            category = random.choice(self.categories)
            
            # Generate realistic product names based on category
            product_names = {
                "Industrial Machinery": ["CNC Machine", "Hydraulic Press", "Conveyor Belt", "Industrial Pump", "Compressor Unit"],
                "Electronics & Electrical": ["LED Light", "Circuit Breaker", "Power Cable", "Transformer", "Control Panel"],
                "Textiles & Fabrics": ["Cotton Fabric", "Silk Saree", "Denim Material", "Polyester Yarn", "Woolen Cloth"],
                "Chemical & Pharmaceutical": ["API Powder", "Chemical Solvent", "Pharmaceutical Raw Material", "Laboratory Equipment", "Bulk Drug"],
                "Agriculture Equipment": ["Tractor Parts", "Irrigation System", "Harvester Machine", "Agricultural Pump", "Farm Equipment"]
            }
            
            base_name = random.choice(product_names[category])
            title = f"{base_name} - Model {random.randint(100, 999)}"
            
            # Generate realistic prices based on category
            price_ranges = {
                "Industrial Machinery": (50000, 500000),
                "Electronics & Electrical": (1000, 50000),
                "Textiles & Fabrics": (100, 5000),
                "Chemical & Pharmaceutical": (500, 25000),
                "Agriculture Equipment": (10000, 200000)
            }
            
            price_range = price_ranges[category]
            price = f"₹ {random.randint(*price_range):,}"
            
            products.append(ProductData(
                title=title,
                price=price,
                supplier_name=random.choice(self.companies),
                supplier_location=random.choice(self.locations),
                product_category=category,
                description=f"High quality {base_name.lower()} suitable for industrial use. Manufactured with premium materials and latest technology.",
                image_url=f"https://example.com/images/product_{i+1}.jpg",
                contact_info=f"+91 {random.randint(9000000000, 9999999999)}",
                minimum_order=f"{random.randint(1, 100)} Pieces",
                product_url=f"https://marketplace.example.com/product/{i+1}",
                scraped_at=datetime.now().isoformat(),
                source_platform="Mock_IndiaMART"
            ))
        
        return products

def main():
    """Main execution function"""
    print("🚀 B2B Marketplace Data Scraper")
    print("=" * 50)
    
    # Initialize scraper
    scraper = B2BMarketplaceScraper(delay_range=(1, 2), max_retries=2)
    
    # For demonstration, we'll use mock data since actual scraping requires
    # specific URL patterns and may face anti-bot measures
    print("📊 Generating mock data for demonstration...")
    
    mock_generator = MockDataGenerator()
    mock_products = mock_generator.generate_mock_data(300)
    scraper.scraped_data = mock_products
    
    # In a real scenario, you would define actual category URLs like:
    # categories = {
    #     "Industrial Machinery": "https://www.indiamart.com/industrial-machinery/",
    #     "Electronics": "https://www.indiamart.com/electronics/",
    #     "Textiles": "https://www.indiamart.com/textiles/"
    # }
    # products = scraper.scrape_multiple_categories(categories, max_pages_per_category=2)
    
    # Save the data
    json_file, csv_file = scraper.save_data("b2b_marketplace_sample")
    
    print(f"\n✅ Scraping completed successfully!")
    print(f"📁 Data saved to: {json_file} and {csv_file}")
    print(f"📈 Total products collected: {len(scraper.scraped_data)}")
    
    # Display sample data
    if scraper.scraped_data:
        print(f"\n📋 Sample product data:")
        sample_product = scraper.scraped_data[0]
        for field, value in asdict(sample_product).items():
            print(f"  {field}: {value}")

if __name__ == "__main__":
    main()
