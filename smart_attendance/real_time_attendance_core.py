#!/usr/bin/env python3
"""
Smart Attendance System - Real-Time Integration
Day 3 Step 2A: Core integration connecting all components
"""

import cv2
import threading
import time
from datetime import datetime
import sys
import os

# Import our custom modules
try:
    from smart_attendance.face_detection import FaceDetectionSystem
    from smart_attendance.attendance_manager import AttendanceManager
    from smart_attendance.database_manager import DatabaseManager  # Fixed: db_manager -> database_manager
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("Make sure you have these files in the smart_attendance directory:")
    print("  - face_detection.py (Day 2)")
    print("  - attendance_manager.py (Day 3 Step 1)")
    print("  - database_manager.py (Day 2)")
    sys.exit(1)

class RealTimeAttendanceCore:
    def __init__(self):
        """Initialize the real-time attendance system"""
        print("🚀 INITIALIZING REAL-TIME ATTENDANCE SYSTEM")
        print("=" * 50)
        
        # Initialize core components
        self.db = DatabaseManager()
        self.face_detector = FaceDetectionSystem(self.db)
        self.attendance_manager = AttendanceManager(self.db)
        
        # System state
        self.camera = None
        self.camera_active = False
        self.processing_active = False
        self.current_session_id = None
        
        # Statistics
        self.stats = {
            'frames_processed': 0,
            'faces_detected': 0,
            'faces_recognized': 0,
            'attendance_marked': 0,
            'start_time': None
        }
        
        # Processing settings
        self.process_every_nth_frame = 3  # Process every 3rd frame for performance
        self.recognition_confidence_threshold = 0.6
        
        print("✅ System initialized successfully!")
        self.show_system_status()
    
    def show_system_status(self):
        """Display current system status"""
        print("\n📊 SYSTEM STATUS:")
        print("-" * 30)
        
        # Check components
        db_stats = self.db.get_database_stats()
        face_stats = self.face_detector.get_system_stats()
        
        print(f"🗄️ Database: {db_stats['total_students']} students registered")
        print(f"👁️ Face Recognition: {face_stats['known_faces']} face encodings loaded")
        print(f"📹 Camera: {'Ready' if cv2.VideoCapture(0).isOpened() else 'Not available'}")
        print(f"🎯 Session: {'Active' if self.current_session_id else 'None'}")
        
        if db_stats['total_students'] == 0:
            print("\n⚠️ WARNING: No students registered!")
            print("   Please run 'python student_registration.py' first")
        
        if face_stats['known_faces'] == 0:
            print("\n⚠️ WARNING: No face encodings found!")
            print("   Please register students with photos first")
    
    def create_session(self, class_name, subject, duration_minutes=60):
        """Create a new attendance session"""
        print(f"\n📚 CREATING SESSION: {class_name} - {subject}")
        
        current_time = datetime.now().strftime("%H:%M:%S")
        session_id = self.attendance_manager.create_class_session(
            class_name=class_name,
            subject=subject,
            start_time=current_time,
            duration_minutes=duration_minutes
        )
        
        if session_id:
            self.current_session_id = session_id
            print(f"✅ Session created successfully (ID: {session_id})")
            return True
        else:
            print("❌ Failed to create session")
            return False
    
    def start_camera(self):
        """Start camera and begin processing"""
        print("\n📹 STARTING CAMERA...")
        
        try:
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                print("❌ Could not access camera")
                return False
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            
            self.camera_active = True
            self.processing_active = True
            self.stats['start_time'] = datetime.now()
            
            print("✅ Camera started successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Camera error: {e}")
            return False
    
    def stop_camera(self):
        """Stop camera and processing"""
        print("\n🛑 STOPPING CAMERA...")
        
        self.processing_active = False
        self.camera_active = False
        
        if self.camera:
            self.camera.release()
            self.camera = None
        
        cv2.destroyAllWindows()
        print("✅ Camera stopped")
    
    def process_video_feed(self):
        """Main video processing loop"""
        frame_count = 0
        
        print("\n🔄 STARTING VIDEO PROCESSING...")
        print("Press 'q' to quit, 's' to show stats, 'r' to restart session")
        
        while self.processing_active and self.camera_active:
            try:
                ret, frame = self.camera.read()
                if not ret:
                    continue
                
                frame_count += 1
                self.stats['frames_processed'] = frame_count
                
                # Process every Nth frame for performance
                if frame_count % self.process_every_nth_frame == 0:
                    self.process_frame_for_attendance(frame)
                
                # Display frame with annotations
                display_frame = self.annotate_frame(frame)
                cv2.imshow('Smart Attendance System - Live Feed', display_frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    print("\n🛑 Quit requested by user")
                    break
                elif key == ord('s'):
                    self.show_statistics()
                elif key == ord('r'):
                    self.show_session_summary()
                
                # Small delay to prevent excessive CPU usage
                time.sleep(0.03)  # ~30 FPS
                
            except Exception as e:
                print(f"❌ Error in video processing: {e}")
                time.sleep(1)
        
        print("✅ Video processing stopped")
    
    def process_frame_for_attendance(self, frame):
        """Process a frame for attendance marking"""
        if not self.current_session_id:
            return  # No active session
        
        try:
            # Detect and recognize faces
            processed_frame, face_locations, names, student_ids = self.face_detector.process_frame(frame)
            
            self.stats['faces_detected'] += len(face_locations)
            
            # Mark attendance for recognized students
            for student_id, name in zip(student_ids, names):
                if student_id and name != "Unknown":
                    self.stats['faces_recognized'] += 1
                    
                    # Calculate confidence (simplified)
                    confidence = min(0.95, self.recognition_confidence_threshold + 0.2)
                    
                    # Mark attendance
                    success = self.attendance_manager.mark_attendance(
                        student_id=student_id,
                        session_id=self.current_session_id,
                        confidence=confidence
                    )
                    
                    if success:
                        self.stats['attendance_marked'] += 1
                        print(f"✅ Attendance marked: {name} ({student_id})")
        
        except Exception as e:
            print(f"❌ Error processing frame for attendance: {e}")
    
    def annotate_frame(self, frame):
        """Add annotations to frame"""
        try:
            # Add system info overlay
            height, width = frame.shape[:2]
            
            # Background for text
            cv2.rectangle(frame, (10, 10), (width-10, 120), (0, 0, 0), -1)
            cv2.rectangle(frame, (10, 10), (width-10, 120), (255, 255, 255), 2)
            
            # System status text
            font = cv2.FONT_HERSHEY_SIMPLEX
            
            # Line 1: Session info
            session_text = f"Session: {'Active' if self.current_session_id else 'None'}"
            cv2.putText(frame, session_text, (20, 30), font, 0.6, (255, 255, 255), 2)
            
            # Line 2: Statistics
            stats_text = f"Faces: {self.stats['faces_detected']} | Recognized: {self.stats['faces_recognized']} | Marked: {self.stats['attendance_marked']}"
            cv2.putText(frame, stats_text, (20, 55), font, 0.5, (255, 255, 255), 1)
            
            # Line 3: Instructions
            instructions = "Press 'q' to quit, 's' for stats, 'r' for session info"
            cv2.putText(frame, instructions, (20, 80), font, 0.4, (200, 200, 200), 1)
            
            # Line 4: Time
            current_time = datetime.now().strftime("%H:%M:%S")
            cv2.putText(frame, f"Time: {current_time}", (20, 105), font, 0.5, (255, 255, 255), 1)
            
            return frame
            
        except Exception as e:
            print(f"❌ Error annotating frame: {e}")
            return frame
    
    def show_statistics(self):
        """Show current system statistics"""
        print("\n📊 CURRENT STATISTICS:")
        print("-" * 30)
        
        runtime = datetime.now() - self.stats['start_time'] if self.stats['start_time'] else None
        runtime_str = str(runtime).split('.')[0] if runtime else "N/A"
        
        print(f"⏱️ Runtime: {runtime_str}")
        print(f"🎞️ Frames processed: {self.stats['frames_processed']}")
        print(f"👁️ Faces detected: {self.stats['faces_detected']}")
        print(f"🎯 Faces recognized: {self.stats['faces_recognized']}")
        print(f"✅ Attendance marked: {self.stats['attendance_marked']}")
        
        if self.stats['frames_processed'] > 0:
            detection_rate = (self.stats['faces_detected'] / self.stats['frames_processed']) * 100
            print(f"📈 Detection rate: {detection_rate:.1f}%")
        
        if self.stats['faces_detected'] > 0:
            recognition_rate = (self.stats['faces_recognized'] / self.stats['faces_detected']) * 100
            print(f"🎯 Recognition rate: {recognition_rate:.1f}%")
    
    def show_session_summary(self):
        """Show current session summary"""
        if self.current_session_id:
            print("\n📊 SESSION SUMMARY:")
            print("-" * 30)
            
            summary = self.attendance_manager.get_session_attendance_summary(self.current_session_id)
            if summary:
                print(f"Class: {summary['class_name']} - {summary['subject']}")
                print(f"Total Students: {summary['total_students']}")
                print(f"Present: {summary['present_count']}")
                print(f"Absent: {summary['absent_count']}")
                print(f"Attendance Rate: {summary['attendance_percentage']}%")
            else:
                print("No summary available")
        else:
            print("\n⚠️ No active session")
    
    def end_session(self):
        """End the current session"""
        if self.current_session_id:
            success = self.attendance_manager.end_session(self.current_session_id)
            if success:
                print(f"✅ Session {self.current_session_id} ended successfully")
                self.current_session_id = None
            else:
                print("❌ Failed to end session")
        else:
            print("⚠️ No active session to end")
    
    def run_interactive_mode(self):
        """Run interactive command-line interface"""
        print("\n🎮 INTERACTIVE MODE")
        print("=" * 30)
        print("Available commands:")
        print("  1. Create session")
        print("  2. Start camera")
        print("  3. Show statistics")
        print("  4. Show session summary")  
        print("  5. End session")
        print("  6. Exit")
        print()
        
        while True:
            try:
                choice = input("Enter command (1-6): ").strip()
                
                if choice == '1':
                    class_name = input("Enter class name (e.g., 10A): ").strip()
                    subject = input("Enter subject (e.g., Mathematics): ").strip()
                    duration = input("Enter duration in minutes (default 60): ").strip()
                    
                    duration = int(duration) if duration else 60
                    self.create_session(class_name, subject, duration)
                
                elif choice == '2':
                    if not self.current_session_id:
                        print("⚠️ Please create a session first!")
                        continue
                    
                    if self.start_camera():
                        self.process_video_feed()
                        self.stop_camera()
                
                elif choice == '3':
                    self.show_statistics()
                
                elif choice == '4':
                    self.show_session_summary()
                
                elif choice == '5':
                    self.end_session()
                
                elif choice == '6':
                    print("👋 Exiting...")
                    break
                
                else:
                    print("❌ Invalid choice. Please enter 1-6.")
            
            except KeyboardInterrupt:
                print("\n\n🛑 Interrupted by user")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
        
        # Cleanup
        if self.camera_active:
            self.stop_camera()
        if self.current_session_id:
            self.end_session()

def main():
    """Main function"""
    print("🚀 SMART ATTENDANCE SYSTEM - REAL-TIME CORE")
    print("=" * 50)
    print("Day 3 Step 2A: Real-Time Integration")
    print()
    
    try:
        # Create system instance
        system = RealTimeAttendanceCore()
        
        # Check if we have the necessary data
        db_stats = system.db.get_database_stats()
        face_stats = system.face_detector.get_system_stats()
        
        if db_stats['total_students'] == 0:
            print("\n⚠️ NO STUDENTS REGISTERED!")
            print("Please run 'python student_registration.py' first to register students")
            return
        
        if face_stats['known_faces'] == 0:
            print("\n⚠️ NO FACE ENCODINGS FOUND!")
            print("Please register students with photos using the registration system")
            return
        
        # Run interactive mode
        system.run_interactive_mode()
        
    except Exception as e:
        print(f"❌ System error: {e}")
    
    print("\n✅ System shutdown complete")

if __name__ == "__main__":
    main()
