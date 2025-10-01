import os
import psycopg2
from psycopg2.extras import RealDictCursor
import bcrypt
from typing import Optional, List, Dict, Any

DATABASE_URL = os.getenv("DATABASE_URL")

def get_db_connection():
    """Get a database connection."""
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against a hash."""
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))

def create_user(email: str, password: str) -> Optional[Dict[str, Any]]:
    """Create a new user."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        email = email.lower().strip()
        password_hash = hash_password(password)
        cur.execute(
            "INSERT INTO users (email, password_hash) VALUES (%s, %s) RETURNING id, email, created_at",
            (email, password_hash)
        )
        user = cur.fetchone()
        conn.commit()
        return dict(user)
    except psycopg2.IntegrityError:
        conn.rollback()
        return None
    finally:
        cur.close()
        conn.close()

def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """Get a user by email."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        email = email.lower().strip()
        cur.execute("SELECT id, email, password_hash, created_at FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        return dict(user) if user else None
    finally:
        cur.close()
        conn.close()

def authenticate_user(email: str, password: str) -> Optional[Dict[str, Any]]:
    """Authenticate a user."""
    user = get_user_by_email(email)
    if user and verify_password(password, user['password_hash']):
        return {
            'id': user['id'],
            'email': user['email'],
            'created_at': user['created_at']
        }
    return None

def save_podcast(user_id: int, language: str, difficulty: str, style: str, 
                topic: str, length: str, script: str, audio_filename: str) -> int:
    """Save a podcast to the database."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            """INSERT INTO podcasts (user_id, language, difficulty, style, topic, length, script, audio_filename)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
            (user_id, language, difficulty, style, topic, length, script, audio_filename)
        )
        podcast_id = cur.fetchone()['id']
        conn.commit()
        return podcast_id
    finally:
        cur.close()
        conn.close()

def get_user_podcasts(user_id: int, limit: int = 50) -> List[Dict[str, Any]]:
    """Get all podcasts for a user."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            """SELECT id, language, difficulty, style, topic, length, script, audio_filename, created_at
               FROM podcasts WHERE user_id = %s ORDER BY created_at DESC LIMIT %s""",
            (user_id, limit)
        )
        podcasts = cur.fetchall()
        return [dict(p) for p in podcasts]
    finally:
        cur.close()
        conn.close()

def get_podcast_by_id(podcast_id: int) -> Optional[Dict[str, Any]]:
    """Get a podcast by ID."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            """SELECT id, user_id, language, difficulty, style, topic, length, script, audio_filename, created_at
               FROM podcasts WHERE id = %s""",
            (podcast_id,)
        )
        podcast = cur.fetchone()
        return dict(podcast) if podcast else None
    finally:
        cur.close()
        conn.close()

def add_favorite(user_id: int, podcast_id: int) -> bool:
    """Add a podcast to favorites."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            "INSERT INTO favorites (user_id, podcast_id) VALUES (%s, %s)",
            (user_id, podcast_id)
        )
        conn.commit()
        return True
    except psycopg2.IntegrityError:
        conn.rollback()
        return False
    finally:
        cur.close()
        conn.close()

def remove_favorite(user_id: int, podcast_id: int) -> bool:
    """Remove a podcast from favorites."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            "DELETE FROM favorites WHERE user_id = %s AND podcast_id = %s",
            (user_id, podcast_id)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        cur.close()
        conn.close()

def get_user_favorites(user_id: int) -> List[Dict[str, Any]]:
    """Get all favorite podcasts for a user."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            """SELECT p.id, p.language, p.difficulty, p.style, p.topic, p.length, p.script, p.audio_filename, p.created_at
               FROM podcasts p
               JOIN favorites f ON p.id = f.podcast_id
               WHERE f.user_id = %s
               ORDER BY f.created_at DESC""",
            (user_id,)
        )
        favorites = cur.fetchall()
        return [dict(f) for f in favorites]
    finally:
        cur.close()
        conn.close()

def is_favorite(user_id: int, podcast_id: int) -> bool:
    """Check if a podcast is in user's favorites."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            "SELECT 1 FROM favorites WHERE user_id = %s AND podcast_id = %s",
            (user_id, podcast_id)
        )
        return cur.fetchone() is not None
    finally:
        cur.close()
        conn.close()

def create_playlist(user_id: int, name: str) -> int:
    """Create a new playlist."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            "INSERT INTO playlists (user_id, name) VALUES (%s, %s) RETURNING id",
            (user_id, name)
        )
        playlist_id = cur.fetchone()['id']
        conn.commit()
        return playlist_id
    finally:
        cur.close()
        conn.close()

def get_user_playlists(user_id: int) -> List[Dict[str, Any]]:
    """Get all playlists for a user."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            """SELECT id, name, created_at FROM playlists 
               WHERE user_id = %s ORDER BY created_at DESC""",
            (user_id,)
        )
        playlists = cur.fetchall()
        return [dict(p) for p in playlists]
    finally:
        cur.close()
        conn.close()

def add_to_playlist(playlist_id: int, podcast_id: int, user_id: int) -> bool:
    """Add a podcast to a playlist."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            "SELECT user_id FROM playlists WHERE id = %s",
            (playlist_id,)
        )
        playlist = cur.fetchone()
        if not playlist or playlist['user_id'] != user_id:
            return False
        
        cur.execute(
            "SELECT COALESCE(MAX(position), 0) + 1 AS next_pos FROM playlist_items WHERE playlist_id = %s",
            (playlist_id,)
        )
        position = cur.fetchone()['next_pos']
        
        cur.execute(
            "INSERT INTO playlist_items (playlist_id, podcast_id, position) VALUES (%s, %s, %s)",
            (playlist_id, podcast_id, position)
        )
        conn.commit()
        return True
    except psycopg2.IntegrityError:
        conn.rollback()
        return False
    finally:
        cur.close()
        conn.close()

def get_playlist_podcasts(playlist_id: int, user_id: int) -> List[Dict[str, Any]]:
    """Get all podcasts in a playlist."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            "SELECT user_id FROM playlists WHERE id = %s",
            (playlist_id,)
        )
        playlist = cur.fetchone()
        if not playlist or playlist['user_id'] != user_id:
            return []
        
        cur.execute(
            """SELECT p.id, p.language, p.difficulty, p.style, p.topic, p.length, p.script, p.audio_filename, p.created_at
               FROM podcasts p
               JOIN playlist_items pi ON p.id = pi.podcast_id
               WHERE pi.playlist_id = %s
               ORDER BY pi.position""",
            (playlist_id,)
        )
        podcasts = cur.fetchall()
        return [dict(p) for p in podcasts]
    finally:
        cur.close()
        conn.close()

def remove_from_playlist(playlist_id: int, podcast_id: int, user_id: int) -> bool:
    """Remove a podcast from a playlist."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            "SELECT user_id FROM playlists WHERE id = %s",
            (playlist_id,)
        )
        playlist = cur.fetchone()
        if not playlist or playlist['user_id'] != user_id:
            return False
        
        cur.execute(
            "DELETE FROM playlist_items WHERE playlist_id = %s AND podcast_id = %s",
            (playlist_id, podcast_id)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        cur.close()
        conn.close()

def delete_playlist(playlist_id: int, user_id: int) -> bool:
    """Delete a playlist."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            "DELETE FROM playlists WHERE id = %s AND user_id = %s",
            (playlist_id, user_id)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        cur.close()
        conn.close()
