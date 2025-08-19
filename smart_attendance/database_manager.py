#!/usr/bin/env python3
"""
Smart Attendance System - Database Manager
Day 2: Student database and basic operations
"""

import sqlite3
import os
import json
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path=None):
        """Initialize database connection and create tables"""
        if db_path is None:
            # Get the script's directory
            script_dir = os.path.dirname(os.path.abspath(__file__))
            # Create a data directory inside the script directory
            data_dir = os.path.join(script_dir, 'data')
            # Ensure the data directory exists
            if not os.path.exists(data_dir):
                os.makedirs(data_dir)
                print(f"✅ Created directory: {data_dir}")
            # Set database path
            self.db_path = os.path.join(data_dir, 'smart_attendance.db')
        else:
            self.db_path = os.path.abspath(db_path)
            data_dir = os.path.dirname(self.db_path)
            if not os.path.exists(data_dir):
                os.makedirs(data_dir)
                print(f"✅ Created directory: {data_dir}")
        
        print(f"📁 Using database at: {self.db_path}")
        
        # Initialize database
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Create database tables if they don't exist"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Students table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT UNIQUE NOT NULL,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    class_name TEXT NOT NULL,
                    roll_number TEXT NOT NULL,
                    email TEXT,
                    phone TEXT,
                    face_encoding TEXT,  -- JSON string of face encoding
                    image_path TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Attendance table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS attendance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    date DATE NOT NULL,
                    time_in TIME,
                    time_out TIME,
                    duration_minutes INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'present',  -- present, absent, late
                    confidence REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (student_id) REFERENCES students (student_id)
                )
            """)
            
            # Classes table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS classes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    class_name TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    start_time TIME NOT NULL,
                    duration_minutes INTEGER NOT NULL,
                    room_number TEXT,
                    session_date DATE DEFAULT CURRENT_DATE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(class_name, subject, start_time, session_date)
                )
            """)
            
            # System logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS system_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,  -- registration, attendance, error
                    message TEXT NOT NULL,
                    details TEXT,  -- JSON string for additional details
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
            print("✅ Database tables created successfully!")
            
        except Exception as e:
            print(f"❌ Error creating database: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    def add_student(self, student_data):
        """Add a new student to the database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO students (student_id, first_name, last_name, class_name, 
                                    roll_number, email, phone, face_encoding, image_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                student_data['student_id'],
                student_data['first_name'],
                student_data['last_name'], 
                student_data['class_name'],
                student_data['roll_number'],
                student_data.get('email', ''),
                student_data.get('phone', ''),
                student_data.get('face_encoding', ''),
                student_data.get('image_path', '')
            ))
            
            conn.commit()
            print(f"✅ Student {student_data['first_name']} {student_data['last_name']} added successfully!")
            return True
            
        except sqlite3.IntegrityError:
            print(f"❌ Student with ID {student_data['student_id']} already exists!")
            return False
        except Exception as e:
            print(f"❌ Error adding student: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def get_student(self, student_id):
        """Get student information by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
            result = cursor.fetchone()
            
            if result:
                columns = [desc[0] for desc in cursor.description]
                return dict(zip(columns, result))
            return None
            
        except Exception as e:
            print(f"❌ Error getting student: {e}")
            return None
        finally:
            conn.close()
    
    def get_all_students(self):
        """Get all students"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM students ORDER BY class_name, last_name")
            results = cursor.fetchall()
            
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in results]
            
        except Exception as e:
            print(f"❌ Error getting students: {e}")
            return []
        finally:
            conn.close()
    
    def update_student_encoding(self, student_id, face_encoding, image_path):
        """Update student's face encoding and image path"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Convert face encoding to JSON string
            encoding_json = json.dumps(face_encoding.tolist()) if face_encoding is not None else ''
            
            cursor.execute("""
                UPDATE students 
                SET face_encoding = ?, image_path = ?, updated_at = CURRENT_TIMESTAMP
                WHERE student_id = ?
            """, (encoding_json, image_path, student_id))
            
            conn.commit()
            
            if cursor.rowcount > 0:
                print(f"✅ Face encoding updated for student {student_id}")
                return True
            else:
                print(f"❌ Student {student_id} not found")
                return False
                
        except Exception as e:
            print(f"❌ Error updating student encoding: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def log_event(self, event_type, message, details=None):
        """Log system events"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            details_json = json.dumps(details) if details else ''
            cursor.execute("""
                INSERT INTO system_logs (event_type, message, details)
                VALUES (?, ?, ?)
            """, (event_type, message, details_json))
            
            conn.commit()
            
        except Exception as e:
            print(f"❌ Error logging event: {e}")
        finally:
            conn.close()
    
    def get_database_stats(self):
        """Get database statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Count students
            cursor.execute("SELECT COUNT(*) FROM students")
            student_count = cursor.fetchone()[0]
            
            # Count students with face encodings
            cursor.execute("SELECT COUNT(*) FROM students WHERE face_encoding != ''")
            encoded_students = cursor.fetchone()[0]
            
            # Count attendance records
            cursor.execute("SELECT COUNT(*) FROM attendance")
            attendance_count = cursor.fetchone()[0]
            
            return {
                'total_students': student_count,
                'students_with_encodings': encoded_students,
                'attendance_records': attendance_count
            }
            
        except Exception as e:
            print(f"❌ Error getting database stats: {e}")
            return None
        finally:
            conn.close()

# Test the database
if __name__ == "__main__":
    print("🗄️ TESTING DATABASE SETUP")
    print("=" * 40)
    
    # Initialize database
    db = DatabaseManager()
    
    # Test student creation
    test_student = {
        'student_id': 'STU001',
        'first_name': 'John',
        'last_name': 'Doe',
        'class_name': '10A',
        'roll_number': '001',
        'email': 'john.doe@school.com',
        'phone': '9876543210'
    }
    
    # Add test student
    db.add_student(test_student)
    
    # Get student back
    retrieved = db.get_student('STU001')
    if retrieved:
        print(f"✅ Student retrieved: {retrieved['first_name']} {retrieved['last_name']}")
    
    # Get database stats
    stats = db.get_database_stats()
    if stats:
        print(f"📊 Database Stats:")
        print(f"   Total Students: {stats['total_students']}")
        print(f"   Students with Encodings: {stats['students_with_encodings']}")
        print(f"   Attendance Records: {stats['attendance_records']}")
    
    # Log test event
    db.log_event('test', 'Database setup test completed', {'status': 'success'})
    
    print("\n🎉 Database setup complete and tested!")
