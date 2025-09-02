import requests
from bs4 import BeautifulSoup
import json
import time
import re
from urllib.parse import urljoin, urlparse
from typing import Dict, List, Optional

class GDPRScraper:
    def __init__(self, base_url: str = "https://gdpr-info.eu", delay: float = 1.0):
        """
        Initialize the GDPR scraper
        
        Args:
            base_url: The base URL of the GDPR website
            delay: Delay between requests in seconds (be respectful)
        """
        self.base_url = base_url
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def get_page(self, url: str) -> Optional[BeautifulSoup]:
        """
        Fetch and parse a webpage
        
        Args:
            url: The URL to fetch
            
        Returns:
            BeautifulSoup object or None if failed
        """
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def extract_article_content(self, soup: BeautifulSoup) -> Dict:
        """
        Extract article content from a GDPR article page
        
        Args:
            soup: BeautifulSoup object of the article page
            
        Returns:
            Dictionary containing extracted article data
        """
        article_data = {}
        
        # Extract article title and number
        title_elem = soup.find('h1', class_='entry-title')
        if title_elem:
            article_number = title_elem.find('span', class_='dsgvo-number')
            article_title = title_elem.find('span', class_='dsgvo-title')
            
            article_data['article_number'] = article_number.get_text().strip() if article_number else ""
            article_data['article_title'] = article_title.get_text().strip() if article_title else ""
            article_data['full_title'] = title_elem.get_text().strip()
        
        # Extract main content
        content_div = soup.find('div', class_='entry-content')
        if content_div:
            # Extract the main article text (usually in ordered lists)
            article_text = []
            
            # Find all ordered lists (ol) which contain the article content
            ol_elements = content_div.find_all('ol', recursive=False)
            for ol in ol_elements:
                article_text.append(self._extract_list_content(ol))
            
            article_data['content'] = article_text
            
            # Extract plain text version
            article_data['content_text'] = content_div.get_text().strip()
        
        # Extract suitable recitals
        recitals_section = soup.find('div', class_='empfehlung-erwaegungsgruende')
        if recitals_section:
            recitals = []
            recital_links = recitals_section.find_all('a')
            for link in recital_links:
                recital_text = link.get_text().strip()
                recital_url = urljoin(self.base_url, link.get('href', ''))
                recitals.append({
                    'text': recital_text,
                    'url': recital_url
                })
            article_data['recitals'] = recitals
        
        # Extract navigation links
        nav_section = soup.find('div', class_='page-navigation')
        if nav_section:
            prev_link = nav_section.find('div', class_='alignleft')
            next_link = nav_section.find('div', class_='alignright')
            
            navigation = {}
            if prev_link and prev_link.find('a'):
                prev_a = prev_link.find('a')
                navigation['previous'] = {
                    'text': prev_a.get_text().strip(),
                    'url': urljoin(self.base_url, prev_a.get('href', ''))
                }
            
            if next_link and next_link.find('a'):
                next_a = next_link.find('a')
                navigation['next'] = {
                    'text': next_a.get_text().strip(),
                    'url': urljoin(self.base_url, next_a.get('href', ''))
                }
            
            article_data['navigation'] = navigation
        
        return article_data
    
    def _extract_list_content(self, ol_element) -> List:
        """
        Recursively extract content from ordered/unordered lists
        
        Args:
            ol_element: BeautifulSoup element representing a list
            
        Returns:
            List of extracted content
        """
        items = []
        for li in ol_element.find_all('li', recursive=False):
            item_content = {}
            
            # Extract direct text content
            li_copy = li.__copy__()
            # Remove nested lists temporarily
            for nested_list in li_copy.find_all(['ol', 'ul']):
                nested_list.decompose()
            
            item_content['text'] = li_copy.get_text().strip()
            
            # Check for nested lists
            nested_lists = li.find_all(['ol', 'ul'], recursive=False)
            if nested_lists:
                item_content['sublists'] = []
                for nested_list in nested_lists:
                    item_content['sublists'].append(self._extract_list_content(nested_list))
            
            items.append(item_content)
        
        return items
    
    def get_all_article_links(self) -> List[str]:
        """
        Get all GDPR article links from the main navigation
        
        Returns:
            List of article URLs
        """
        main_page = self.get_page(self.base_url)
        if not main_page:
            return []
        
        article_links = []
        
        # Find the navigation menu with GDPR articles
        nav_menu = main_page.find('ul', id='menu-gdpr-menu')
        if nav_menu:
            # Look for links that match the pattern /art-X-gdpr/
            links = nav_menu.find_all('a', href=True)
            for link in links:
                href = link.get('href', '')
                if re.search(r'/art-\d+-gdpr/', href):
                    full_url = urljoin(self.base_url, href)
                    article_links.append(full_url)
        
        return sorted(list(set(article_links)))  # Remove duplicates and sort
    
    def scrape_article(self, article_url: str) -> Optional[Dict]:
        """
        Scrape a single GDPR article
        
        Args:
            article_url: URL of the article to scrape
            
        Returns:
            Dictionary containing article data or None if failed
        """
        print(f"Scraping: {article_url}")
        soup = self.get_page(article_url)
        if not soup:
            return None
        
        article_data = self.extract_article_content(soup)
        article_data['url'] = article_url
        
        # Add delay to be respectful to the server
        time.sleep(self.delay)
        
        return article_data
    
    def scrape_all_articles(self) -> List[Dict]:
        """
        Scrape all GDPR articles
        
        Returns:
            List of dictionaries containing article data
        """
        article_links = self.get_all_article_links()
        print(f"Found {len(article_links)} articles to scrape")
        
        articles = []
        for i, link in enumerate(article_links, 1):
            print(f"Progress: {i}/{len(article_links)}")
            article_data = self.scrape_article(link)
            if article_data:
                articles.append(article_data)
        
        return articles
    
    def save_to_json(self, data: List[Dict], filename: str = "gdpr_articles.json"):
        """
        Save scraped data to JSON file
        
        Args:
            data: List of article dictionaries
            filename: Output filename
        """
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")


def main():
    """
    Example usage of the GDPR scraper
    """
    scraper = GDPRScraper(delay=1.0)  # 1 second delay between requests
    
    # Option 1: Scrape a specific article
    article_url = "https://gdpr-info.eu/art-6-gdpr/"
    article_data = scraper.scrape_article(article_url)
    if article_data:
        print("Article data:")
        print(json.dumps(article_data, indent=2, ensure_ascii=False))
    
    #Option 2: Scrape all articles (uncomment to use)
    all_articles = scraper.scrape_all_articles()
    scraper.save_to_json(all_articles)
    
    # Option 3: Get just the article links
    # links = scraper.get_all_article_links()
    # print(f"Found {len(links)} article links:")
    # for link in links[:5]:  # Show first 5
    #     print(link)


if __name__ == "__main__":
    main()    