#!/usr/bin/env python3
"""
Smart Attendance System - Day 1 Installation Test
This file tests if all required libraries are properly installed
"""

import sys
import cv2
import numpy as np
from datetime import datetime

def test_opencv():
    """Test OpenCV installation and basic functionality"""
    print("🔍 Testing OpenCV...")
    print(f"   OpenCV Version: {cv2.__version__}")
    
    # Create a test image
    test_img = np.zeros((200, 400, 3), dtype=np.uint8)
    test_img[50:150, 50:350] = (0, 255, 0)  # Green rectangle
    
    # Add text
    cv2.putText(test_img, "OpenCV Working!", (80, 100), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    print("   ✅ OpenCV is working correctly!")
    return True

def test_face_recognition():
    """Test face_recognition library"""
    print("🔍 Testing face_recognition library...")
    try:
        import face_recognition
        print("   ✅ face_recognition library imported successfully!")
        
        # Test version
        print(f"   Using face_recognition version: {face_recognition.__version__}")
        
        # Test core functionality
        try:
            # Create a small test image
            import numpy as np
            test_img = np.zeros((100, 100, 3), dtype=np.uint8)
            # Test face detection (this uses the HOG face detector)
            face_recognition.face_locations(test_img)
            print("   ✅ Face detection is working")
        except Exception as e:
            print(f"   ❌ Error testing face detection: {str(e)}")
            return False
            
        return True
    except ImportError as e:
        print(f"   ❌ Error: {str(e)}")
        print("   Make sure face_recognition is installed:")
        print("   pip install face_recognition")
        return False

def test_other_libraries():
    """Test other required libraries"""
    print("🔍 Testing other libraries...")
    
    all_good = True
    
    # Test NumPy
    try:
        import numpy as np
        print(f"   ✅ numpy {np.__version__}")
    except ImportError as e:
        print(f"   ❌ numpy import failed: {e}")
        all_good = False
    
    # Test Pandas
    try:
        import pandas as pd
        print(f"   ✅ pandas {pd.__version__}")
    except ImportError as e:
        print(f"   ❌ pandas import failed: {e}")
        all_good = False
    
    # Test PIL
    try:
        import PIL
        PIL.Image.new('RGB', (100, 100))  # Test image creation
        print(f"   ✅ Pillow {PIL.__version__}")
    except ImportError as e:
        print(f"   ❌ Pillow import failed: {e}")
        all_good = False
    
    # Test Flask
    try:
        import flask
        import importlib.metadata
        flask_version = importlib.metadata.version('flask')
        print(f"   ✅ Flask {flask_version}")
    except ImportError as e:
        print(f"   ❌ Flask import failed: {e}")
        all_good = False
    
    # Test MySQL Connector
    try:
        import mysql.connector
        version = mysql.connector.__version__
        print(f"   ✅ MySQL Connector {version}")
    except ImportError as e:
        print(f"   ❌ MySQL Connector import failed: {e}")
        all_good = False
    
    return all_good

def test_camera_access():
    """Test camera access (optional)"""
    print("🔍 Testing camera access...")
    try:
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("   ✅ Camera is accessible!")
            cap.release()
            return True
        else:
            print("   ⚠️ Camera not accessible (this is OK for now)")
            return False
    except Exception as e:
        print(f"   ⚠️ Camera test failed: {e} (this is OK for now)")
        return False

def main():
    """Run all tests"""
    print("🚀 SMART ATTENDANCE SYSTEM - DAY 1 SETUP TEST")
    print("=" * 55)
    print(f"📅 Date: {datetime.now().strftime('%B %d, %Y')}")
    print(f"🕐 Time: {datetime.now().strftime('%I:%M %p')}")
    print()
    
    # Run all tests
    opencv_ok = test_opencv()
    face_rec_ok = test_face_recognition()
    other_libs_ok = test_other_libraries()
    camera_ok = test_camera_access()
    
    print("\n" + "=" * 55)
    print("📋 Summary:")
    print(f"   OpenCV: {'✅' if opencv_ok else '❌'}")
    print(f"   Face Recognition: {'✅' if face_rec_ok else '❌'}")
    print(f"   Other Libraries: {'✅' if other_libs_ok else '❌'}")
    print(f"   Camera Access: {'✅' if camera_ok else '⚠️'}")
    
    if opencv_ok and face_rec_ok and other_libs_ok:
        print("\n✨ All required components are installed correctly!")
        sys.exit(0)
    else:
        print("\n❌ Some components need attention. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
