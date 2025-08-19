#!/usr/bin/env python3
"""
Smart Attendance System Configuration
Day 1 Setup - Basic configurationif __name__ == "__main__":
    print("🔧 SMART ATTENDANCE SYSTEM - CONFIGURATION")
    print("=" * 45)
    
    # Create necessary directories
    create_directories()
    
    # Validate configuration
    errors = validate_config()
    if errors:
        print("\n❌ Configuration Errors:")
        for error in errors:
            print(f"   • {error}")
        exit(1)
    else:
        print("\n✨ Configuration is valid!")
        print("\n📁 Project Structure:")
        for name, path in PATHS.items():
            print(f"   • {name}: {path}")
        
        print("\n🎯 System Ready!")
        exit(0)ettings
"""

from pathlib import Path

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Database Configuration
DATABASE_CONFIG = {
    'type': 'sqlite',  # We'll start with SQLite for simplicity
    'name': 'smart_attendance.db',
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'port': 3306
}

# Camera Configuration
CAMERA_CONFIG = {
    'camera_index': 0,  # Default camera (usually built-in webcam)
    'resolution': (1280, 720),  # HD resolution
    'fps': 30,
    'detection_confidence': 0.6
}

# Face Recognition Configuration  
FACE_RECOGNITION_CONFIG = {
    'tolerance': 0.6,  # Lower = more strict recognition
    'model': 'hog',    # 'hog' for CPU, 'cnn' for GPU
    'num_jitters': 1,  # Number of times to re-sample for encoding
    'face_detection_method': 'hog'
}

# Application Configuration
APP_CONFIG = {
    'debug': True,  # Set to False in production
    'host': '127.0.0.1',
    'port': 5000,
    'secret_key': 'change-this-secret-key-in-production'
}

# File Paths (relative to project root)
PATHS = {
    'student_images': PROJECT_ROOT / 'data' / 'students',
    'encodings': PROJECT_ROOT / 'data' / 'encodings', 
    'reports': PROJECT_ROOT / 'data' / 'reports',
    'temp': PROJECT_ROOT / 'data' / 'temp',
    'database': PROJECT_ROOT / 'data' / DATABASE_CONFIG['name']
}

# Performance Settings
PERFORMANCE = {
    'max_students_per_frame': 30,  # Reasonable for classroom size
    'processing_scale': 0.25,      # Scale down for faster processing
    'recognition_frequency': 3,     # Process every 3rd frame
    'save_debug_images': True       # Save images with detected faces
}

# Attendance Settings
ATTENDANCE_CONFIG = {
    'minimum_confidence': 0.7,      # Minimum confidence for attendance marking
    'duplicate_prevention_minutes': 5,  # Prevent duplicate attendance within 5 minutes
    'late_threshold_minutes': 15,   # Mark as late if arrived after 15 minutes
    'class_duration_minutes': 60    # Standard class duration
}

# Create directories if they don't exist
def create_directories():
    """Create all necessary directories"""
    for path in PATHS.values():
        if isinstance(path, Path):
            path.mkdir(parents=True, exist_ok=True)
            print(f"âœ… Created directory: {path}")

# Validation function
def validate_config():
    """Validate configuration settings"""
    errors = []
    
    # Check if camera index is valid
    if not isinstance(CAMERA_CONFIG['camera_index'], int):
        errors.append("Camera index must be an integer")
    
    # Check tolerance range
    if not 0.0 <= FACE_RECOGNITION_CONFIG['tolerance'] <= 1.0:
        errors.append("Face recognition tolerance must be between 0.0 and 1.0")
    
    # Check port range
    if not 1024 <= APP_CONFIG['port'] <= 65535:
        errors.append("Port must be between 1024 and 65535")
    
    return errors

if __name__ == "__main__":
    print("ðŸ”§ SMART ATTENDANCE SYSTEM - CONFIGURATION")
    print("=" * 50)
    
    # Create directories
    create_directories()
    
    # Validate configuration
    errors = validate_config()
    if errors:
        print("âŒ Configuration errors found:")
        for error in errors:
            print(f"   - {error}")
    else:
        print("âœ… Configuration validation passed!")
    
    # Display key settings
    print(f"\nðŸ“Š KEY SETTINGS:")
    print(f"   Database: {DATABASE_CONFIG['type']} - {DATABASE_CONFIG['name']}")
    print(f"   Camera Resolution: {CAMERA_CONFIG['resolution']}")
    print(f"   Recognition Tolerance: {FACE_RECOGNITION_CONFIG['tolerance']}")
    print(f"   Web Server Port: {APP_CONFIG['port']}")
    print(f"   Max Students per Frame: {PERFORMANCE['max_students_per_frame']}")
    
    print("\nðŸŽ¯ Configuration setup complete!")
    print("You can now start building the attendance system!")