from flask import Flask, render_template, request, redirect, url_for, session, flash
from config import Config
from db_connection import init_db
from models import User, Post, Comment, Category
from utils import fetch_trending_news, format_date, truncate_text
import math
import os
print("🔍 API_KEY from environment:", os.getenv("API_KEY"))


app = Flask(__name__)
app.config.from_object(Config)

# Custom Jinja2 filters
app.jinja_env.filters['format_date'] = format_date
app.jinja_env.filters['truncate_text'] = truncate_text

# Initialize database
init_db()

# Home route
@app.route('/')
@app.route('/page/<int:page>')
def index(page=1):
    """Home page showing all blog posts with pagination"""
    category_id = request.args.get('category', type=int)
    
    # Get total posts for pagination
    total_posts = Post.count(category_id)
    total_pages = math.ceil(total_posts / Config.POSTS_PER_PAGE)
    
    # Calculate offset
    offset = (page - 1) * Config.POSTS_PER_PAGE
    
    # Get posts for current page
    posts = Post.get_all(limit=Config.POSTS_PER_PAGE, offset=offset, category_id=category_id)
    
    # Get all categories
    categories = Category.get_all()
    
    # Get trending news
    trending_news = fetch_trending_news()
    
    # Get current category name if filtered
    current_category = None
    if category_id:
        current_category = Category.get_by_id(category_id)
    
    return render_template('index.html', 
                         posts=posts, 
                         categories=categories,
                         trending_news=trending_news,
                         page=page,
                         total_pages=total_pages,
                         current_category=current_category)

# Register route
@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if 'user_id' in session:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required!', 'danger')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('register'))
        
        # Check if user exists
        if User.get_by_username(username):
            flash('Username already exists!', 'danger')
            return redirect(url_for('register'))
        
        # Create user
        user_id = User.create(username, email, password)
        if user_id:
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Registration failed. Please try again.', 'danger')
    
    return render_template('register.html')

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if 'user_id' in session:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.get_by_username(username)
        
        if user and User.verify_password(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Login successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password!', 'danger')
    
    return render_template('login.html')

# Logout route
@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

# Create post route
@app.route('/post/create', methods=['GET', 'POST'])
def create_post():
    """Create a new post"""
    if 'user_id' not in session:
        flash('Please login to create a post.', 'warning')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        category_id = request.form.get('category_id', type=int)
        
        if not title or not content:
            flash('Title and content are required!', 'danger')
            return redirect(url_for('create_post'))
        
        post_id = Post.create(title, content, category_id, session['user_id'])
        if post_id:
            flash('Post created successfully!', 'success')
            return redirect(url_for('post_detail', post_id=post_id))
        else:
            flash('Failed to create post. Please try again.', 'danger')
    
    categories = Category.get_all()
    return render_template('create_post.html', categories=categories)

# Post detail route
@app.route('/post/<int:post_id>', methods=['GET', 'POST'])
def post_detail(post_id):
    """View a single post with comments"""
    post = Post.get_by_id(post_id)
    if not post:
        flash('Post not found!', 'danger')
        return redirect(url_for('index'))
    
    # Handle comment submission
    if request.method == 'POST' and 'user_id' in session:
        comment_content = request.form.get('comment')
        if comment_content:
            Comment.create(comment_content, post_id, session['user_id'])
            flash('Comment added!', 'success')
            return redirect(url_for('post_detail', post_id=post_id))
    
    comments = Comment.get_by_post(post_id)
    return render_template('post_detail.html', post=post, comments=comments)

# Edit post route
@app.route('/post/<int:post_id>/edit', methods=['GET', 'POST'])
def edit_post(post_id):
    """Edit an existing post"""
    if 'user_id' not in session:
        flash('Please login to edit posts.', 'warning')
        return redirect(url_for('login'))
    
    post = Post.get_by_id(post_id)
    if not post:
        flash('Post not found!', 'danger')
        return redirect(url_for('index'))
    
    # Check if user owns the post
    if post['user_id'] != session['user_id']:
        flash('You can only edit your own posts!', 'danger')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        category_id = request.form.get('category_id', type=int)
        
        if not title or not content:
            flash('Title and content are required!', 'danger')
            return redirect(url_for('edit_post', post_id=post_id))
        
        if Post.update(post_id, title, content, category_id):
            flash('Post updated successfully!', 'success')
            return redirect(url_for('post_detail', post_id=post_id))
        else:
            flash('Failed to update post.', 'danger')
    
    categories = Category.get_all()
    return render_template('edit_post.html', post=post, categories=categories)

# Delete post route
@app.route('/post/<int:post_id>/delete', methods=['POST'])
def delete_post(post_id):
    """Delete a post"""
    if 'user_id' not in session:
        flash('Please login to delete posts.', 'warning')
        return redirect(url_for('login'))
    
    post = Post.get_by_id(post_id)
    if not post:
        flash('Post not found!', 'danger')
        return redirect(url_for('index'))
    
    # Check if user owns the post
    if post['user_id'] != session['user_id']:
        flash('You can only delete your own posts!', 'danger')
        return redirect(url_for('index'))
    
    if Post.delete(post_id):
        flash('Post deleted successfully!', 'success')
    else:
        flash('Failed to delete post.', 'danger')
    
    return redirect(url_for('profile'))

# Profile route
@app.route('/profile')
def profile():
    """User profile showing their posts"""
    if 'user_id' not in session:
        flash('Please login to view your profile.', 'warning')
        return redirect(url_for('login'))
    
    user = User.get_by_id(session['user_id'])
    posts = Post.get_by_user(session['user_id'])
    
    return render_template('profile.html', user=user, posts=posts)

# About page
@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')

if __name__ == '__main__':
    app.run(debug=True)