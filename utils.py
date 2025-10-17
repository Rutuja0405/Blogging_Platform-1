import requests
from config import Config
from datetime import datetime

def fetch_trending_news():
    """Fetch trending news from NewsAPI"""
    try:
        params = {
            'apiKey': Config.NEWS_API_KEY,
            'country': 'us',
            'category': 'technology',
            'pageSize': 5
        }
        response = requests.get(Config.NEWS_API_URL, params=params, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            return data.get('articles', [])
        else:
            print(f"News API error: {response.status_code}")
            return []
    except Exception as e:
        print(f"Error fetching news: {e}")
        return []

def format_date(date_obj):
    """Format datetime object to readable string"""
    if isinstance(date_obj, str):
        try:
            date_obj = datetime.strptime(date_obj, '%Y-%m-%d %H:%M:%S')
        except:
            return date_obj
    
    now = datetime.now()
    diff = now - date_obj
    
    if diff.days == 0:
        if diff.seconds < 60:
            return "just now"
        elif diff.seconds < 3600:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
        else:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif diff.days == 1:
        return "yesterday"
    elif diff.days < 7:
        return f"{diff.days} days ago"
    else:
        return date_obj.strftime('%B %d, %Y')

def truncate_text(text, length=150):
    """Truncate text to specified length"""
    if len(text) <= length:
        return text
    return text[:length].rsplit(' ', 1)[0] + '...'