import requests
import json

class ImageSearcher:
    def __init__(self):
        self.wikimedia_api = "https://commons.wikimedia.org/w/api.php"
    
    def search_wikimedia(self, query, max_results=3):
        """Search Wikimedia Commons for images"""
        params = {
            'action': 'query',
            'format': 'json',
            'list': 'search',
            'srsearch': query,
            'srnamespace': '6',  # File namespace
            'srlimit': max_results
        }
        
        try:
            response = requests.get(self.wikimedia_api, params=params, timeout=10)
            data = response.json()
            
            images = []
            for result in data.get('query', {}).get('search', []):
                title = result.get('title', '')
                if title.startswith('File:'):
                    image_info = self.get_image_url(title[5:])  # Remove 'File:' prefix
                    if image_info:
                        images.append(image_info)
                        if len(images) >= max_results:
                            break
            
            return images
        except Exception as e:
            print(f"Image search error: {e}")
            return []
    
    def get_image_url(self, filename):
        """Get the actual image URL for a Wikimedia file"""
        params = {
            'action': 'query',
            'format': 'json',
            'titles': f'File:{filename}',
            'prop': 'imageinfo',
            'iiprop': 'url'
        }
        
        try:
            response = requests.get(self.wikimedia_api, params=params, timeout=10)
            data = response.json()
            
            pages = data.get('query', {}).get('pages', {})
            for page_id, page_data in pages.items():
                imageinfo = page_data.get('imageinfo', [{}])
                if imageinfo:
                    return {
                        'url': imageinfo[0].get('url'),
                        'title': filename,
                        'description': f"Wikimedia image for {filename}"
                    }
        except Exception as e:
            print(f"Image URL error: {e}")
        
        return None
    
    def search_simple(self, query, max_results=3):
        """Simplified image search that's more reliable"""
        try:
            # Use a fallback placeholder image service
            return [{
                'url': f'https://via.placeholder.com/300x200/4A90E2/FFFFFF?text={query.replace(" ", "+")}',
                'title': query,
                'description': f'Placeholder for {query}'
            }]
        except Exception as e:
            print(f"Simple image search error: {e}")
            return []