#!/usr/bin/env python3
"""
Smart Attendance System - Face Detection Module
Day 2: Core face detection and recognition functionality
"""

import cv2
import face_recognition
import numpy as np
import json
import os
from datetime import datetime
import sys
import os.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from smart_attendance.database_manager import DatabaseManager

class FaceDetectionSystem:
    def __init__(self, db_manager=None):
        """Initialize face detection system"""
        self.db = db_manager or DatabaseManager()
        
        # Face recognition settings
        self.face_encodings = []
        self.face_names = []
        self.known_student_ids = []
        
        # Detection parameters
        self.scale_factor = 0.25  # Scale down for faster processing
        self.recognition_threshold = 0.6
        
        # Load known faces from database
        self.load_known_faces()
        
        # Initialize Haar cascade classifier
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        if not os.path.exists(cascade_path):
            raise FileNotFoundError(f"Haar cascade file not found at {cascade_path}")
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
    def load_known_faces(self):
        """Load all students with face encodings from database"""
        try:
            students = self.db.get_all_students()
            self.face_encodings = []
            self.face_names = []
            self.known_student_ids = []
            
            loaded_count = 0
            for student in students:
                if student['face_encoding'] and student['face_encoding'] != '':
                    try:
                        # Parse face encoding from JSON
                        encoding_list = json.loads(student['face_encoding'])
                        encoding_array = np.array(encoding_list)
                        
                        self.face_encodings.append(encoding_array)
                        self.face_names.append(f"{student['first_name']} {student['last_name']}")
                        self.known_student_ids.append(student['student_id'])
                        loaded_count += 1
                        
                    except json.JSONDecodeError:
                        print(f"Warning: Invalid encoding for student {student['student_id']}")
            
            print(f"✅ Loaded {loaded_count} face encodings from database")
            return loaded_count > 0
            
        except Exception as e:
            print(f"❌ Error loading known faces: {e}")
            return False
    
    def detect_faces_haar(self, frame):
        """Detect faces using Haar Cascade (fast but less accurate)"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )
            
            # Convert to list of tuples
            face_locations = []
            for (x, y, w, h) in faces:
                # Convert to (top, right, bottom, left) format used by face_recognition
                face_locations.append((y, x + w, y + h, x))
            
            return face_locations
            
        except Exception as e:
            print(f"❌ Error in Haar face detection: {e}")
            return []
    
    def detect_faces_dlib(self, frame):
        """Detect faces using dlib/face_recognition (more accurate but slower)"""
        try:
            # Scale down frame for faster processing
            small_frame = cv2.resize(frame, (0, 0), fx=self.scale_factor, fy=self.scale_factor)
            
            # Convert BGR to RGB
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            # Find face locations
            face_locations = face_recognition.face_locations(rgb_small_frame)
            
            # Scale back up face locations
            scaled_locations = []
            for (top, right, bottom, left) in face_locations:
                scaled_top = int(top / self.scale_factor)
                scaled_right = int(right / self.scale_factor)
                scaled_bottom = int(bottom / self.scale_factor)
                scaled_left = int(left / self.scale_factor)
                scaled_locations.append((scaled_top, scaled_right, scaled_bottom, scaled_left))
            
            return scaled_locations
            
        except Exception as e:
            print(f"❌ Error in dlib face detection: {e}")
            return []
    
    def recognize_faces(self, frame, face_locations):
        """Recognize faces in the given frame"""
        try:
            if not self.face_encodings:
                return [], []
            
            # Scale down for encoding
            small_frame = cv2.resize(frame, (0, 0), fx=self.scale_factor, fy=self.scale_factor)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            # Scale down face locations
            scaled_locations = []
            for (top, right, bottom, left) in face_locations:
                scaled_top = int(top * self.scale_factor)
                scaled_right = int(right * self.scale_factor)
                scaled_bottom = int(bottom * self.scale_factor)
                scaled_left = int(left * self.scale_factor)
                scaled_locations.append((scaled_top, scaled_right, scaled_bottom, scaled_left))
            
            # Get face encodings
            face_encodings = face_recognition.face_encodings(rgb_small_frame, scaled_locations)
            
            # Recognize faces
            recognized_names = []
            recognized_ids = []
            
            for face_encoding in face_encodings:
                # Compare with known faces
                matches = face_recognition.compare_faces(self.face_encodings, face_encoding, 
                                                       tolerance=self.recognition_threshold)
                
                name = "Unknown"
                student_id = None
                
                # Find the best match
                if self.face_encodings:
                    face_distances = face_recognition.face_distance(self.face_encodings, face_encoding)
                    if len(face_distances) > 0:
                        best_match_index = np.argmin(face_distances)
                        if matches[best_match_index] and face_distances[best_match_index] < self.recognition_threshold:
                            name = self.face_names[best_match_index]
                            student_id = self.known_student_ids[best_match_index]
                
                recognized_names.append(name)
                recognized_ids.append(student_id)
            
            return recognized_names, recognized_ids
            
        except Exception as e:
            print(f"❌ Error in face recognition: {e}")
            return [], []
    
    def process_frame(self, frame, use_dlib=True):
        """Process a single frame for face detection and recognition"""
        try:
            # Detect faces
            if use_dlib:
                face_locations = self.detect_faces_dlib(frame)
            else:
                face_locations = self.detect_faces_haar(frame)
            
            # Recognize faces
            names, student_ids = self.recognize_faces(frame, face_locations)
            
            # Draw results on frame
            processed_frame = self.draw_results(frame, face_locations, names)
            
            return processed_frame, face_locations, names, student_ids
            
        except Exception as e:
            print(f"❌ Error processing frame: {e}")
            return frame, [], [], []
    
    def draw_results(self, frame, face_locations, names):
        """Draw bounding boxes and names on the frame"""
        try:
            for (top, right, bottom, left), name in zip(face_locations, names):
                # Draw rectangle around face
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)  # Green for known, red for unknown
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                
                # Draw label
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                font = cv2.FONT_HERSHEY_DUPLEX
                cv2.putText(frame, name, (left + 6, bottom - 6), font, 0.6, (255, 255, 255), 1)
            
            return frame
            
        except Exception as e:
            print(f"❌ Error drawing results: {e}")
            return frame
    
    def generate_face_encoding(self, image_path):
        """Generate face encoding for a student image"""
        try:
            # Load image
            image = face_recognition.load_image_file(image_path)
            
            # Get face encodings
            face_encodings = face_recognition.face_encodings(image)
            
            if len(face_encodings) > 0:
                # Return the first (and hopefully only) face encoding
                return face_encodings[0]
            else:
                print(f"❌ No faces found in {image_path}")
                return None
                
        except Exception as e:
            print(f"❌ Error generating face encoding: {e}")
            return None
    
    def add_student_encoding(self, student_id, image_path):
        """Add or update face encoding for a student"""
        try:
            # Generate face encoding
            encoding = self.generate_face_encoding(image_path)
            
            if encoding is not None:
                # Convert numpy array to list for JSON serialization
                encoding_list = encoding.tolist()
                
                # Update in database
                success = self.db.update_student_encoding(student_id, json.dumps(encoding_list), image_path)
                
                if success:
                    # Reload known faces
                    self.load_known_faces()
                    print(f"✅ Face encoding added for student {student_id}")
                    return True
                
            return False
            
        except Exception as e:
            print(f"❌ Error adding student encoding: {e}")
            return False
    
    def get_system_stats(self):
        """Get face recognition system statistics"""
        return {
            'known_faces': len(self.face_encodings),
            'recognition_threshold': self.recognition_threshold,
            'scale_factor': self.scale_factor
        }

# Test the face detection system
if __name__ == "__main__":
    print("👁️ TESTING FACE DETECTION SYSTEM")
    print("=" * 40)
    
    # Initialize system
    detector = FaceDetectionSystem()
    
    # Show stats
    stats = detector.get_system_stats()
    print(f"📊 System Stats:")
    print(f"   Known faces: {stats['known_faces']}")
    print(f"   Recognition threshold: {stats['recognition_threshold']}")
    print(f"   Scale factor: {stats['scale_factor']}")
    
    # Test with camera
    print("\n📹 Testing with camera (press 'q' to quit, 's' to save frame)...")
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Could not access camera")
        exit()
    
    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Process every 3rd frame for better performance
        if frame_count % 3 == 0:
            processed_frame, locations, names, ids = detector.process_frame(frame)
            
            # Show detection results
            if len(names) > 0:
                print(f"👀 Frame {frame_count}: Detected {len(names)} faces: {names}")
        else:
            processed_frame = frame
        
        # Display frame
        cv2.imshow('Face Detection Test', processed_frame)
        
        # Handle key presses
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            # Save current frame
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            save_path = os.path.join('data', 'temp', f'test_frame_{timestamp}.jpg')
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            cv2.imwrite(save_path, processed_frame)
            print(f"📸 Frame saved to {save_path}")
    
    cap.release()
    cv2.destroyAllWindows()
    print("\n✅ Face detection test completed!")
