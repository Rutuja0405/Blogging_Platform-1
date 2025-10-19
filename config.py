import os

class Config:
    # Secret key for session management
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here-change-in-production'
    
    # SQLite Database Configuration
    SQLALCHEMY_DATABASE_URI = 'sqlite:///flask_blog.db'
    DATABASE_PATH = 'flask_blog.db'
    
    # Pagination
    POSTS_PER_PAGE = 6
    
    # External API Configuration (NewsAPI)
    NEWS_API_KEY = '1de3a3b528004675ba3ee76e2dd10eb8'  # Get from https://newsapi.org
    NEWS_API_URL = 'https://newsapi.org/v2/top-headlines'
    
    # Upload folder (if you add image upload later)
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size