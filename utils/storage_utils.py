import sqlite3
from .security_utils import encrypt_embeddings, decrypt_embeddings
from config import DATABASE_PATH

conn = sqlite3.connect(DATABASE_PATH)
cursor = conn.cursor()

# storage_utils.py - Update the table creation
cursor.executescript('''
    CREATE TABLE IF NOT EXISTS Students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        registrationNo TEXT UNIQUE NOT NULL
    );
    CREATE TABLE IF NOT EXISTS Encodings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        face_id INTEGER REFERENCES Students(id),
        embeddings BLOB,
        angle_number INTEGER DEFAULT 1  -- Track which angle (1, 2, 3)
    );
    CREATE TABLE IF NOT EXISTS Attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER REFERENCES Students(id),
        timestamp TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS Admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    );
''')

def createStudent(name, registrationNo):
    cursor.execute('''
        INSERT INTO Students(name, registrationNo) VALUES(?, ?);
    ''', (name, registrationNo))
    conn.commit()
    print("Student added in the table successfully 👌")

def mark_attendance(user_id, timestamp):
    cursor.execute('INSERT INTO Attendance(user_id, timestamp) VALUES(?, ?)', (user_id, timestamp))
    conn.commit()

def get_all_users():
    cursor.execute('SELECT id, name, registrationNo FROM Students')
    return cursor.fetchall()

def save_embeddings(id, embeddings, angle_number=1):
    """Save a single embedding with angle tracking"""
    encrypted = encrypt_embeddings(embeddings)
    cursor.execute('''
        INSERT INTO Encodings(face_id, embeddings, angle_number) 
        VALUES(?, ?, ?);
    ''', (id, encrypted, angle_number))
    conn.commit()

def get_all_embeddings_for_user(user_id):
    """Get ALL embeddings for a user (multiple angles)"""
    cursor.execute(
        'SELECT embeddings FROM Encodings WHERE face_id = ? ORDER BY angle_number', 
        (user_id,)
    )
    rows = cursor.fetchall()
    if rows:
        return [decrypt_embeddings(row[0]) for row in rows]
    return []

# Keep old function for backward compatibility
def get_embeddings_for_user(user_id):
    """Get first embedding for a user (legacy)"""
    cursor.execute('SELECT embeddings FROM Encodings WHERE face_id = ? LIMIT 1', (user_id,))
    row = cursor.fetchone()
    if row:
        return decrypt_embeddings(row[0])
    return None