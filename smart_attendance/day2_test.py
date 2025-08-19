#!/usr/bin/env python3
"""
Smart Attendance System - Day 2 Integration Test
Complete test of all Day 2 components working together
"""

import cv2
import os
import sys
from datetime import datetime
from smart_attendance.database_manager import DatabaseManager
from smart_attendance.face_detection import FaceDetectionSystem

class Day2IntegrationTest:
    def __init__(self):
        """Initialize the integration test"""
        self.db = DatabaseManager()
        self.face_detector = FaceDetectionSystem(self.db)
        
    def test_database(self):
        """Test database functionality"""
        print("🗄️ Testing Database...")
        
        # Test student creation
        test_student = {
            'student_id': 'TEST001',
            'first_name': 'Test',
            'last_name': 'Student',
            'class_name': '10A',
            'roll_number': '999',
            'email': 'test@school.com',
            'phone': '9999999999'
        }
        
        # Add test student
        success = self.db.add_student(test_student)
        if success:
            print("  ✅ Student creation: PASS")
        else:
            print("  ❌ Student creation: FAIL")
            
        # Get student back
        retrieved = self.db.get_student('TEST001')
        if retrieved:
            print("  ✅ Student retrieval: PASS")
        else:
            print("  ❌ Student retrieval: FAIL")
            
        # Get stats
        stats = self.db.get_database_stats()
        if stats:
            print(f"  📊 Database stats: {stats['total_students']} students")
            
    def test_face_encoding_generation(self):
        """Test face encoding generation"""
        print("\n👁️ Testing Face Encoding...")
        
        # Test if we can generate encodings from test images
        test_images_dir = "data/students"
        
        if not os.path.exists(test_images_dir):
            os.makedirs(test_images_dir, exist_ok=True)
            
        # List available test images
        image_files = [f for f in os.listdir(test_images_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        if image_files:
            for image_file in image_files[:3]:  # Test first 3 images
                image_path = os.path.join(test_images_dir, image_file)
                encoding = self.face_detector.generate_face_encoding(image_path)
                
                if encoding is not None:
                    print(f"  ✅ Face encoding for {image_file}: PASS")
                else:
                    print(f"  ❌ Face encoding for {image_file}: FAIL")
        else:
            print("  ⚠️ No test images found. Please capture some photos first.")
            
    def test_camera_access(self):
        """Test camera access and basic detection"""
        print("\n📹 Testing Camera Access...")
        
        try:
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    print("  ✅ Camera access: PASS")
                    print(f"  📏 Frame size: {frame.shape}")
                    
                    # Test face detection on one frame
                    face_locations = self.face_detector.detect_faces_haar(frame)
                    print(f"  👀 Faces detected: {len(face_locations)}")
                    
                    cap.release()
                    return True
                else:
                    print("  ❌ Camera access: No frame captured")
            else:
                print("  ❌ Camera access: Could not open camera")
                
        except Exception as e:
            print(f"  ❌ Camera access: Error - {e}")
            
        return False
        
    def test_live_recognition(self):
        """Test live face recognition"""
        print("\n🔍 Testing Live Face Recognition...")
        print("Starting camera... Press 'q' to quit, 'space' to capture test frame")
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("  ❌ Cannot access camera for live test")
            return
            
        frame_count = 0
        faces_detected = 0
        faces_recognized = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            frame_count += 1
            
            # Process every 5th frame for performance
            if frame_count % 5 == 0:
                processed_frame, locations, names, student_ids = self.face_detector.process_frame(frame)
                
                if len(locations) > 0:
                    faces_detected += len(locations)
                    for name in names:
                        if name != "Unknown":
                            faces_recognized += 1
                            
                    print(f"  👀 Frame {frame_count}: {len(locations)} faces, {len([n for n in names if n != 'Unknown'])} recognized")
            else:
                processed_frame = frame
                
            # Display frame
            cv2.imshow('Live Face Recognition Test', processed_frame)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord(' '):
                # Capture test frame
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                save_dir = os.path.join("data", "temp")
                os.makedirs(save_dir, exist_ok=True)
                test_frame_path = os.path.join(save_dir, f"test_capture_{timestamp}.jpg")
                cv2.imwrite(test_frame_path, processed_frame)
                print(f"  📸 Test frame saved: {test_frame_path}")
                
        cap.release()
        cv2.destroyAllWindows()
        
        print(f"\n  📊 Test Results:")
        print(f"    Frames processed: {frame_count // 5}")
        print(f"    Faces detected: {faces_detected}")
        print(f"    Faces recognized: {faces_recognized}")
        
    def run_quick_test(self):
        """Run quick integration test without camera"""
        print("🚀 SMART ATTENDANCE SYSTEM - DAY 2 INTEGRATION TEST")
        print("=" * 60)
        print(f"📅 Date: {datetime.now().strftime('%B %d, %Y %H:%M:%S')}")
        print()
        
        # Test database
        self.test_database()
        
        # Test face encoding
        self.test_face_encoding_generation()
        
        # Test camera
        camera_ok = self.test_camera_access()
        
        print("\n" + "=" * 60)
        print("📊 INTEGRATION TEST SUMMARY")
        print("=" * 60)
        
        # Check system readiness
        stats = self.db.get_database_stats()
        face_stats = self.face_detector.get_system_stats()
        
        print(f"✅ Database: {stats['total_students']} students registered")
        print(f"✅ Face Recognition: {face_stats['known_faces']} face encodings loaded")
        print(f"{'✅' if camera_ok else '❌'} Camera: {'Working' if camera_ok else 'Not accessible'}")
        
        # Overall status
        if stats['total_students'] > 0 and camera_ok:
            print("\n🎉 SYSTEM STATUS: READY FOR LIVE TESTING!")
            print("👉 Run with --live flag to test live recognition")
        elif stats['total_students'] == 0:
            print("\n⚠️ SYSTEM STATUS: NEEDS STUDENT REGISTRATION")
            print("👉 Please register students using student_registration.py")
        else:
            print("\n⚠️ SYSTEM STATUS: CAMERA ISSUES")
            print("👉 Please check camera connection and permissions")
            
    def run_full_test(self):
        """Run complete integration test with live camera"""
        self.run_quick_test()
        
        if input("\nProceed with live camera test? (y/N): ").lower() == 'y':
            self.test_live_recognition()
            
    def create_sample_data(self):
        """Create sample data for testing"""
        print("\n📝 Creating sample test data...")
        
        sample_students = [
            {
                'student_id': 'STU001',
                'first_name': 'John',
                'last_name': 'Doe',
                'class_name': '10A',
                'roll_number': '001',
                'email': 'john.doe@school.com',
                'phone': '9876543210'
            },
            {
                'student_id': 'STU002', 
                'first_name': 'Jane',
                'last_name': 'Smith',
                'class_name': '10A',
                'roll_number': '002',
                'email': 'jane.smith@school.com',
                'phone': '9876543211'
            },
            {
                'student_id': 'STU003',
                'first_name': 'Mike',
                'last_name': 'Johnson',
                'class_name': '10B', 
                'roll_number': '003',
                'email': 'mike.johnson@school.com',
                'phone': '9876543212'
            }
        ]
        
        created_count = 0
        for student in sample_students:
            if self.db.add_student(student):
                created_count += 1
                
        print(f"✅ Created {created_count} sample students")

def main():
    """Main function"""
    test_runner = Day2IntegrationTest()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--live":
            test_runner.run_full_test()
        elif sys.argv[1] == "--sample":
            test_runner.create_sample_data()
        elif sys.argv[1] == "--help":
            print("Usage:")
            print("  python day2_test.py           # Quick test (no live camera)")
            print("  python day2_test.py --live    # Full test with live camera")
            print("  python day2_test.py --sample  # Create sample test data")
            print("  python day2_test.py --help    # Show this help")
    else:
        test_runner.run_quick_test()

if __name__ == "__main__":
    main()
