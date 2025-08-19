#!/usr/bin/env python3
"""
Smart Attendance System - Attendance Manager
Day 3: Core attendance marking and session management
"""

from datetime import datetime, timedelta, time
import threading
import os
import sys
import json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from smart_attendance.database_manager import DatabaseManager

class DateTimeJSONEncoder(json.JSONEncoder):
    """JSON encoder that can handle datetime and time objects"""
    def default(self, obj):
        if isinstance(obj, (datetime, time)):
            return obj.isoformat()
        elif isinstance(obj, set):
            return list(obj)
        return super().default(obj)

class AttendanceManager:
    def __init__(self, db_manager=None):
        """Initialize attendance manager"""
        self.db = db_manager or DatabaseManager()
        
        # Attendance settings
        self.duplicate_prevention_minutes = 5
        self.late_threshold_minutes = 15
        self.early_exit_threshold_minutes = 15
        self.minimum_class_duration_minutes = 30
        
        # Session tracking
        self.active_sessions = {}
        self.student_presence = {}  # Track when students were last seen
        self.attendance_cache = {}  # Cache recent attendance records
        
        # Threading locks
        self.attendance_lock = threading.Lock()
        
    def create_class_session(self, class_name, subject, start_time, duration_minutes, room_number=None):
        """Create a new class session"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Insert class session
            cursor.execute("""
                INSERT INTO classes (class_name, subject, start_time, duration_minutes, room_number, session_date)
                VALUES (?, ?, ?, ?, ?, date('now'))
            """, (class_name, subject, start_time, duration_minutes, room_number))
            
            session_id = cursor.lastrowid
            conn.commit()
            
            # Add to active sessions
            session_data = {
                'id': session_id,
                'class_name': class_name,
                'subject': subject,
                'start_time': datetime.strptime(start_time, '%H:%M:%S').time(),
                'duration_minutes': duration_minutes,
                'room_number': room_number,
                'created_at': datetime.now(),
                'students_present': set(),
                'attendance_marked': {}
            }
            
            self.active_sessions[session_id] = session_data
            
            print(f"✅ Class session created: {class_name} - {subject} (ID: {session_id})")
            
            # Log the event
            self.db.log_event(
                'session_created', 
                f"Class session created: {class_name} - {subject}", 
                json.dumps(session_data, cls=DateTimeJSONEncoder)
            )
            
            return session_id
            
        except Exception as e:
            print(f"❌ Error creating class session: {e}")
            return None
        finally:
            conn.close()
    
    def get_active_sessions(self):
        """Get all currently active class sessions"""
        return self.active_sessions.copy()
    
    def mark_attendance(self, student_id, session_id=None, confidence=0.0, detection_time=None):
        """Mark attendance for a student"""
        with self.attendance_lock:
            try:
                if detection_time is None:
                    detection_time = datetime.now()
                
                # Get student information
                student = self.db.get_student(student_id)
                if not student:
                    print(f"❌ Student {student_id} not found")
                    return False
                
                # Find appropriate session if not specified
                if session_id is None:
                    session_id = self.find_current_session(student['class_name'])
                    
                if session_id is None or session_id not in self.active_sessions:
                    print(f"⚠️ No active session found for student {student_id}")
                    return False
                
                # Check for duplicate attendance
                if self.is_duplicate_attendance(student_id, session_id, detection_time):
                    print(f"⚠️ Duplicate attendance prevented for {student_id}")
                    return False
                
                # Determine attendance status
                session = self.active_sessions[session_id]
                status = self.determine_attendance_status(detection_time, session)
                
                # Check if this is entry or exit
                date_str = detection_time.date().isoformat()
                existing_attendance = self.get_todays_attendance(student_id, date_str)
                
                if existing_attendance:
                    # This is an exit - update existing record
                    success = self.mark_exit(existing_attendance['id'], detection_time)
                    if success:
                        print(f"🚪 Exit marked for {student['first_name']} {student['last_name']} at {detection_time.strftime('%H:%M:%S')}")
                else:
                    # This is an entry - create new attendance record
                    success = self.mark_entry(student_id, session_id, detection_time, status, confidence)
                    if success:
                        print(f"🚪 Entry marked for {student['first_name']} {student['last_name']} at {detection_time.strftime('%H:%M:%S')} - Status: {status}")
                
                # Update session tracking
                if success:
                    session['students_present'].add(student_id)
                    session['attendance_marked'][student_id] = {
                        'time': detection_time,
                        'status': status,
                        'confidence': confidence
                    }
                    
                    # Update presence tracking
                    self.student_presence[student_id] = {
                        'last_seen': detection_time,
                        'session_id': session_id,
                        'confidence': confidence
                    }
                
                return success
                
            except Exception as e:
                print(f"❌ Error marking attendance: {e}")
                return False
    
    def mark_entry(self, student_id, session_id, entry_time, status, confidence):
        """Mark student entry"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO attendance (student_id, date, time_in, status, confidence)
                VALUES (?, ?, ?, ?, ?)
            """, (
                student_id,
                entry_time.date().isoformat(),
                entry_time.strftime('%H:%M:%S'),  # Format time as HH:MM:SS
                status,
                confidence
            ))
            
            conn.commit()
            
            # Log the event
            event_data = {
                'student_id': student_id,
                'session_id': session_id,
                'entry_time': entry_time,
                'status': status,
                'confidence': confidence
            }
            self.db.log_event(
                'attendance_marked', 
                f"Entry marked for {student_id}", 
                json.dumps(event_data, cls=DateTimeJSONEncoder)
            )
            
            return True
            
        except Exception as e:
            print(f"❌ Error marking entry: {e}")
            return False
        finally:
            conn.close()
    
    def mark_exit(self, attendance_id, exit_time):
        """Mark student exit and calculate duration"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Get the existing attendance record
            cursor.execute("SELECT * FROM attendance WHERE id = ?", (attendance_id,))
            record = cursor.fetchone()
            
            if not record:
                return False
            
            # Calculate duration
            entry_time = datetime.combine(
                datetime.fromisoformat(record[2]).date(),  # date
                datetime.fromisoformat(record[3]).time()   # time_in
            )
            
            duration_minutes = int((exit_time - entry_time).total_seconds() / 60)
            
            # Update record with exit time and duration
            cursor.execute("""
                UPDATE attendance 
                SET time_out = ?, duration_minutes = ?
                WHERE id = ?
            """, (exit_time.time().isoformat(), duration_minutes, attendance_id))
            
            conn.commit()
            
            # Log the event
            event_data = {
                'attendance_id': attendance_id,
                'exit_time': exit_time,
                'duration_minutes': duration_minutes
            }
            self.db.log_event(
                'attendance_updated', 
                f"Exit marked for record {attendance_id}", 
                json.dumps(event_data, cls=DateTimeJSONEncoder)
            )
            
            return True
            
        except Exception as e:
            print(f"❌ Error marking exit: {e}")
            return False
        finally:
            conn.close()
    
    def get_todays_attendance(self, student_id, date_str):
        """Get today's attendance record for a student"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM attendance 
                WHERE student_id = ? AND date = ? AND time_out IS NULL
                ORDER BY time_in DESC LIMIT 1
            """, (student_id, date_str))
            
            result = cursor.fetchone()
            
            if result:
                columns = [desc[0] for desc in cursor.description]
                return dict(zip(columns, result))
            
            return None
            
        except Exception as e:
            print(f"❌ Error getting today's attendance: {e}")
            return None
        finally:
            conn.close()
    
    def is_duplicate_attendance(self, student_id, session_id, detection_time):
        """Check if this is duplicate attendance within prevention window"""
        if student_id not in self.student_presence:
            return False
        
        last_detection = self.student_presence[student_id]['last_seen']
        time_diff = detection_time - last_detection
        
        return time_diff < timedelta(minutes=self.duplicate_prevention_minutes)
    
    def determine_attendance_status(self, detection_time, session):
        """Determine if student is present, late, or early departure"""
        session_start = datetime.combine(detection_time.date(), session['start_time'])
        session_end = session_start + timedelta(minutes=session['duration_minutes'])
        
        # Check if late
        late_threshold = session_start + timedelta(minutes=self.late_threshold_minutes)
        if detection_time > late_threshold:
            return 'late'
        
        # Check if early (during last part of class)
        early_threshold = session_end - timedelta(minutes=self.early_exit_threshold_minutes)
        if detection_time > early_threshold:
            return 'early_exit'
        
        return 'present'
    
    def find_current_session(self, class_name):
        """Find current active session for a class"""
        current_time = datetime.now().time()
        
        for session_id, session in self.active_sessions.items():
            if session['class_name'] == class_name:
                session_start = session['start_time']
                session_end = (datetime.combine(datetime.today(), session_start) + 
                              timedelta(minutes=session['duration_minutes'])).time()
                
                if session_start <= current_time <= session_end:
                    return session_id
        
        return None
    
    def get_session_attendance_summary(self, session_id):
        """Get attendance summary for a session"""
        if session_id not in self.active_sessions:
            return None
        
        session = self.active_sessions[session_id]
        
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Get all students in this class
            cursor.execute("""
                SELECT COUNT(*) FROM students WHERE class_name = ?
            """, (session['class_name'],))
            total_students = cursor.fetchone()[0]
            
            # Get attendance for today
            today = datetime.now().date().isoformat()
            cursor.execute("""
                SELECT s.student_id, s.first_name, s.last_name, a.time_in, a.time_out, 
                       a.duration_minutes, a.status, a.confidence
                FROM students s
                LEFT JOIN attendance a ON s.student_id = a.student_id AND a.date = ?
                WHERE s.class_name = ?
                ORDER BY s.last_name, s.first_name
            """, (today, session['class_name']))
            
            results = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            attendance_records = [dict(zip(columns, row)) for row in results]
            
            # Calculate statistics
            present_count = len([r for r in attendance_records if r['time_in']])
            late_count = len([r for r in attendance_records if r['status'] == 'late'])
            absent_count = total_students - present_count
            
            return {
                'session_id': session_id,
                'class_name': session['class_name'],
                'subject': session['subject'],
                'total_students': total_students,
                'present_count': present_count,
                'late_count': late_count,
                'absent_count': absent_count,
                'attendance_percentage': round((present_count / total_students) * 100, 2) if total_students > 0 else 0,
                'records': attendance_records
            }
            
        except Exception as e:
            print(f"❌ Error getting session attendance summary: {e}")
            return None
        finally:
            conn.close()
    
    def get_student_attendance_history(self, student_id, days=30):
        """Get attendance history for a student"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Get attendance records for the last N days
            start_date = (datetime.now() - timedelta(days=days)).date().isoformat()
            
            cursor.execute("""
                SELECT a.*, s.first_name, s.last_name, s.class_name
                FROM attendance a
                JOIN students s ON a.student_id = s.student_id
                WHERE a.student_id = ? AND a.date >= ?
                ORDER BY a.date DESC, a.time_in DESC
            """, (student_id, start_date))
            
            results = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            records = [dict(zip(columns, row)) for row in results]
            
            # Calculate statistics
            total_days = len(records)
            present_days = len([r for r in records if r['status'] in ['present', 'late']])
            late_days = len([r for r in records if r['status'] == 'late'])
            
            return {
                'student_id': student_id,
                'total_days': total_days,
                'present_days': present_days,
                'late_days': late_days,
                'absent_days': max(0, days - present_days),
                'attendance_percentage': round((present_days / days) * 100, 2) if days > 0 else 0,
                'punctuality_percentage': round(((present_days - late_days) / present_days) * 100, 2) if present_days > 0 else 100,
                'records': records
            }
            
        except Exception as e:
            print(f"❌ Error getting student attendance history: {e}")
            return None
        finally:
            conn.close()
    
    def end_session(self, session_id):
        """End a class session"""
        if session_id in self.active_sessions:
            session = self.active_sessions[session_id]
            
            # Log session end
            event_data = {
                'session_id': session_id,
                'students_present': len(session['students_present']),
                'duration': session['duration_minutes']
            }
            self.db.log_event(
                'session_ended', 
                f"Session ended: {session['class_name']} - {session['subject']}", 
                json.dumps(event_data, cls=DateTimeJSONEncoder)
            )
            
            print(f"✅ Session ended: {session['class_name']} - {session['subject']}")
            print(f"   Students present: {len(session['students_present'])}")
            
            # Remove from active sessions
            del self.active_sessions[session_id]
            
            return True
        
        return False
    
    def cleanup_old_presence_data(self):
        """Clean up old presence tracking data"""
        cutoff_time = datetime.now() - timedelta(hours=1)
        
        to_remove = []
        for student_id, data in self.student_presence.items():
            if data['last_seen'] < cutoff_time:
                to_remove.append(student_id)
        
        for student_id in to_remove:
            del self.student_presence[student_id]
        
        print(f"🧹 Cleaned up {len(to_remove)} old presence records")

# Test the attendance manager
if __name__ == "__main__":
    print("📊 TESTING ATTENDANCE MANAGER")
    print("=" * 40)
    
    # Initialize attendance manager
    attendance_mgr = AttendanceManager()
    
    # Create test student
    test_student = {
        'student_id': 'STU001',
        'first_name': 'John',
        'last_name': 'Doe',
        'class_name': '10A',
        'roll_number': '001',
        'email': 'john.doe@school.com',
        'phone': '9876543210'
    }
    attendance_mgr.db.add_student(test_student)
    print("\n✅ Created test student:", test_student['student_id'])
    
    # Create a test session
    session_id = attendance_mgr.create_class_session(
        class_name="10A",
        subject="Mathematics", 
        start_time="09:00:00",
        duration_minutes=60,
        room_number="101"
    )
    
    if session_id:
        print(f"✅ Test session created with ID: {session_id}")
        
        # Test marking attendance (you'll need actual student IDs from your database)
        test_student_id = "STU001"
        print(f"\nMarking attendance for student {test_student_id}...")
        attendance_mgr.mark_attendance(test_student_id, session_id, confidence=0.95)
        
        # Get session summary
        summary = attendance_mgr.get_session_attendance_summary(session_id)
        if summary:
            print("\n📊 Session Summary:")
            print(f"   Class: {summary['class_name']} - {summary['subject']}")
            print(f"   Total Students: {summary['total_students']}")
            print(f"   Present: {summary['present_count']}")
            print(f"   Attendance: {summary['attendance_percentage']}%")
        
        # End session
        attendance_mgr.end_session(session_id)
    
    print("\n🎉 Attendance manager test completed!")
