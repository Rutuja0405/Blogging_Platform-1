from db_connection import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash

class User:
    @staticmethod
    def create(username, email, password):
        """Create a new user"""
        connection = get_db_connection()
        if not connection:
            return None
        
        cursor = connection.cursor()
        hashed_password = generate_password_hash(password)
        
        try:
            cursor.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (username, email, hashed_password)
            )
            connection.commit()
            user_id = cursor.lastrowid
            cursor.close()
            connection.close()
            return user_id
        except Exception as e:
            print(f"Error creating user: {e}")
            cursor.close()
            connection.close()
            return None
    
    @staticmethod
    def get_by_username(username):
        """Get user by username"""
        connection = get_db_connection()
        if not connection:
            return None
        
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        cursor.close()
        connection.close()
        
        # Convert Row object to dictionary
        if user:
            return dict(user)
        return None
    
    @staticmethod
    def get_by_id(user_id):
        """Get user by ID"""
        connection = get_db_connection()
        if not connection:
            return None
        
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()
        cursor.close()
        connection.close()
        
        # Convert Row object to dictionary
        if user:
            return dict(user)
        return None
    
    @staticmethod
    def verify_password(stored_password, provided_password):
        """Verify password"""
        return check_password_hash(stored_password, provided_password)


class Post:
    @staticmethod
    def create(title, content, category_id, user_id):
        """Create a new post"""
        connection = get_db_connection()
        if not connection:
            return None
        
        cursor = connection.cursor()
        try:
            cursor.execute(
                "INSERT INTO posts (title, content, category_id, user_id) VALUES (?, ?, ?, ?)",
                (title, content, category_id, user_id)
            )
            connection.commit()
            post_id = cursor.lastrowid
            cursor.close()
            connection.close()
            return post_id
        except Exception as e:
            print(f"Error creating post: {e}")
            cursor.close()
            connection.close()
            return None
    
    @staticmethod
    def get_all(limit=None, offset=0, category_id=None):
        """Get all posts with pagination and optional category filter"""
        connection = get_db_connection()
        if not connection:
            return []
        
        cursor = connection.cursor()
        
        if category_id:
            query = """
                SELECT p.*, u.username, c.name as category_name 
                FROM posts p 
                JOIN users u ON p.user_id = u.id 
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.category_id = ?
                ORDER BY p.created_at DESC
            """
            params = [category_id]
        else:
            query = """
                SELECT p.*, u.username, c.name as category_name 
                FROM posts p 
                JOIN users u ON p.user_id = u.id 
                LEFT JOIN categories c ON p.category_id = c.id
                ORDER BY p.created_at DESC
            """
            params = []
        
        if limit:
            query += " LIMIT ? OFFSET ?"
            params.extend([limit, offset])
        
        cursor.execute(query, params)
        posts = cursor.fetchall()
        cursor.close()
        connection.close()
        
        # Convert Row objects to dictionaries
        return [dict(post) for post in posts]
    
    @staticmethod
    def get_by_id(post_id):
        """Get a single post by ID"""
        connection = get_db_connection()
        if not connection:
            return None
        
        cursor = connection.cursor()
        cursor.execute("""
            SELECT p.*, u.username, c.name as category_name 
            FROM posts p 
            JOIN users u ON p.user_id = u.id 
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.id = ?
        """, (post_id,))
        post = cursor.fetchone()
        cursor.close()
        connection.close()
        
        # Convert Row object to dictionary
        if post:
            return dict(post)
        return None
    
    @staticmethod
    def get_by_user(user_id):
        """Get all posts by a user"""
        connection = get_db_connection()
        if not connection:
            return []
        
        cursor = connection.cursor()
        cursor.execute("""
            SELECT p.*, c.name as category_name 
            FROM posts p 
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.user_id = ? 
            ORDER BY p.created_at DESC
        """, (user_id,))
        posts = cursor.fetchall()
        cursor.close()
        connection.close()
        
        # Convert Row objects to dictionaries
        return [dict(post) for post in posts]
    
    @staticmethod
    def update(post_id, title, content, category_id):
        """Update a post"""
        connection = get_db_connection()
        if not connection:
            return False
        
        cursor = connection.cursor()
        try:
            cursor.execute(
                "UPDATE posts SET title = ?, content = ?, category_id = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (title, content, category_id, post_id)
            )
            connection.commit()
            cursor.close()
            connection.close()
            return True
        except Exception as e:
            print(f"Error updating post: {e}")
            cursor.close()
            connection.close()
            return False
    
    @staticmethod
    def delete(post_id):
        """Delete a post"""
        connection = get_db_connection()
        if not connection:
            return False
        
        cursor = connection.cursor()
        try:
            cursor.execute("DELETE FROM posts WHERE id = ?", (post_id,))
            connection.commit()
            cursor.close()
            connection.close()
            return True
        except Exception as e:
            print(f"Error deleting post: {e}")
            cursor.close()
            connection.close()
            return False
    
    @staticmethod
    def count(category_id=None):
        """Count total posts"""
        connection = get_db_connection()
        if not connection:
            return 0
        
        cursor = connection.cursor()
        if category_id:
            cursor.execute("SELECT COUNT(*) FROM posts WHERE category_id = ?", (category_id,))
        else:
            cursor.execute("SELECT COUNT(*) FROM posts")
        count = cursor.fetchone()[0]
        cursor.close()
        connection.close()
        return count


class Comment:
    @staticmethod
    def create(content, post_id, user_id):
        """Create a new comment"""
        connection = get_db_connection()
        if not connection:
            return None
        
        cursor = connection.cursor()
        try:
            cursor.execute(
                "INSERT INTO comments (content, post_id, user_id) VALUES (?, ?, ?)",
                (content, post_id, user_id)
            )
            connection.commit()
            comment_id = cursor.lastrowid
            cursor.close()
            connection.close()
            return comment_id
        except Exception as e:
            print(f"Error creating comment: {e}")
            cursor.close()
            connection.close()
            return None
    
    @staticmethod
    def get_by_post(post_id):
        """Get all comments for a post"""
        connection = get_db_connection()
        if not connection:
            return []
        
        cursor = connection.cursor()
        cursor.execute("""
            SELECT c.*, u.username 
            FROM comments c 
            JOIN users u ON c.user_id = u.id 
            WHERE c.post_id = ? 
            ORDER BY c.created_at DESC
        """, (post_id,))
        comments = cursor.fetchall()
        cursor.close()
        connection.close()
        
        # Convert Row objects to dictionaries
        return [dict(comment) for comment in comments]


class Category:
    @staticmethod
    def get_all():
        """Get all categories"""
        connection = get_db_connection()
        if not connection:
            return []
        
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM categories ORDER BY name")
        categories = cursor.fetchall()
        cursor.close()
        connection.close()
        
        # Convert Row objects to dictionaries
        return [dict(category) for category in categories]
    
    @staticmethod
    def get_by_id(category_id):
        """Get category by ID"""
        connection = get_db_connection()
        if not connection:
            return None
        
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
        category = cursor.fetchone()
        cursor.close()
        connection.close()
        
        # Convert Row object to dictionary
        if category:
            return dict(category)
        return None