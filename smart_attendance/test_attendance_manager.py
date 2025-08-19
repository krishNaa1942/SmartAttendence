#!/usr/bin/env python3
"""
Day 3 Step 1 Test - Attendance Manager Core Testing
Test the attendance_manager.py functionality independently
"""

from datetime import datetime, timedelta
import sys
import os

# Add current directory to path to import our modules
sys.path.append(os.getcwd())

try:
    from smart_attendance.database_manager import DatabaseManager
    from smart_attendance.attendance_manager import AttendanceManager
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("Make sure you have database_manager.py and attendance_manager.py in the current directory")
    exit(1)

class AttendanceManagerTest:
    def __init__(self):
        """Initialize test"""
        print("🧪 ATTENDANCE MANAGER - STEP 1 TEST")
        print("=" * 45)
        
        # Initialize components
        self.db = DatabaseManager()
        self.attendance_mgr = AttendanceManager(self.db)
        
    def test_database_connection(self):
        """Test database connection and basic operations"""
        print("\n🗄️ Testing database connection...")
        
        try:
            stats = self.db.get_database_stats()
            if stats:
                print(f"  ✅ Database connected successfully")
                print(f"  📊 Students in database: {stats['total_students']}")
                print(f"  📊 Students with encodings: {stats['students_with_encodings']}")
                print(f"  📊 Attendance records: {stats['attendance_records']}")
                return True
            else:
                print("  ❌ Database connection failed")
                return False
        except Exception as e:
            print(f"  ❌ Database error: {e}")
            return False
    
    def test_session_creation(self):
        """Test creating a class session"""
        print("\n📚 Testing session creation...")
        
        try:
            # Create test session
            session_id = self.attendance_mgr.create_class_session(
                class_name="10A",
                subject="Mathematics Test",
                start_time="10:00:00",
                duration_minutes=60,
                room_number="101"
            )
            
            if session_id:
                print(f"  ✅ Session created successfully (ID: {session_id})")
                
                # Check active sessions
                active_sessions = self.attendance_mgr.get_active_sessions()
                print(f"  📊 Active sessions: {len(active_sessions)}")
                
                # Store for other tests
                self.test_session_id = session_id
                return True
            else:
                print("  ❌ Session creation failed")
                return False
                
        except Exception as e:
            print(f"  ❌ Session creation error: {e}")
            return False
    
    def test_attendance_marking(self):
        """Test attendance marking functionality"""
        print("\n✍ Testing attendance marking...")
        
        # Get a student from database for testing
        students = self.db.get_all_students()
        
        if not students:
            print("  ⚠️  No students in database - creating test student")
            
            # Create test student
            test_student = {
                'student_id': 'TEST_STEP1',
                'first_name': 'Test',
                'last_name': 'Student',
                'class_name': '10A',
                'roll_number': '999',
                'email': 'test@step1.com'
            }
            
            if self.db.add_student(test_student):
                print("  ✅ Test student created")
                test_student_id = 'TEST_STEP1'
            else:
                print("  ❌ Could not create test student")
                return False
        else:
            # Use first student
            test_student_id = students[0]['student_id']
            print(f"  📝 Using existing student: {test_student_id}")
        
        try:
            # Test attendance marking
            if hasattr(self, 'test_session_id'):
                success = self.attendance_mgr.mark_attendance(
                    student_id=test_student_id,
                    session_id=self.test_session_id,
                    confidence=0.95
                )
                
                if success:
                    print("  ✅ Attendance marked successfully")
                    return True
                else:
                    print("  ❌ Attendance marking failed")
                    return False
            else:
                print("  ⚠️  No active session - skipping attendance marking")
                return False
                
        except Exception as e:
            print(f"  ❌ Attendance marking error: {e}")
            return False
    
    def test_attendance_summary(self):
        """Test getting attendance summary"""
        print("\n📊 Testing attendance summary...")
        
        try:
            if hasattr(self, 'test_session_id'):
                summary = self.attendance_mgr.get_session_attendance_summary(self.test_session_id)
                
                if summary:
                    print("  ✅ Attendance summary generated successfully")
                    print(f"     Class: {summary['class_name']} - {summary['subject']}")
                    print(f"     Total Students: {summary['total_students']}")
                    print(f"     Present: {summary['present_count']}")
                    print(f"     Absent: {summary['absent_count']}")
                    print(f"     Attendance Rate: {summary['attendance_percentage']}%")
                    return True
                else:
                    print("  ❌ Could not generate attendance summary")
                    return False
            else:
                print("  ⚠️  No active session - skipping summary test")
                return False
                
        except Exception as e:
            print(f"  ❌ Attendance summary error: {e}")
            return False
    
    def test_session_ending(self):
        """Test ending a session"""
        print("\n📚 Testing session ending...")
        
        try:
            if hasattr(self, 'test_session_id'):
                success = self.attendance_mgr.end_session(self.test_session_id)
                
                if success:
                    print("  ✅ Session ended successfully")
                    
                    # Check active sessions
                    active_sessions = self.attendance_mgr.get_active_sessions()
                    print(f"  📊 Active sessions after ending: {len(active_sessions)}")
                    return True
                else:
                    print("  ❌ Session ending failed")
                    return False
            else:
                print("  ⚠️  No session to end")
                return False
                
        except Exception as e:
            print(f"  ❌ Session ending error: {e}")
            return False
    
    def run_all_tests(self):
        """Run all tests"""
        print(f"🚀 Starting comprehensive Step 1 test...")
        print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Test results
        test_results = []
        
        # Run tests in sequence
        test_results.append(("Database Connection", self.test_database_connection()))
        test_results.append(("Session Creation", self.test_session_creation()))
        test_results.append(("Attendance Marking", self.test_attendance_marking()))
        test_results.append(("Attendance Summary", self.test_attendance_summary()))
        test_results.append(("Session Ending", self.test_session_ending()))
        
        # Show results summary
        print("\n" + "=" * 45)
        print("📋 TEST RESULTS SUMMARY")
        print("=" * 45)
        
        passed = 0
        total = len(test_results)
        
        for test_name, result in test_results:
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"  {test_name:<20}: {status}")
            if result:
                passed += 1
        
        print("-" * 45)
        print(f"  TOTAL: {passed}/{total} tests passed")
        print(f"  SUCCESS RATE: {(passed/total)*100:.1f}%")
        
        if passed == total:
            print("\n🎉 ALL TESTS PASSED!")
            print("✅ Step 1 (Attendance Manager) is working correctly!")
            print("👉 You can proceed to Step 2 (Real-time Integration)")
        else:
            print("\n⚠️  SOME TESTS FAILED!")
            print("Please fix the issues before proceeding to Step 2")
            print("Check the error messages above for details")
        
        return passed == total

def main():
    """Main test function"""
    tester = AttendanceManagerTest()
    success = tester.run_all_tests()
    
    if success:
        print("\n🔧 NEXT STEPS:")
        print("1. Step 1 is complete and working!")
        print("2. You can now run: python realtime_attendance.py")
        print("3. Or continue with Day 3 Step 2 development")
    else:
        print("\n🔧 TROUBLESHOOTING:")
        print("1. Make sure database_manager.py is in the same directory")
        print("2. Ensure the database exists: data/smart_attendance.db")
        print("3. Check that you have at least one student registered")
        print("4. Verify virtual environment is activated")

if __name__ == "__main__":
    main()
