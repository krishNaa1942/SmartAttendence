#!/usr/bin/env python3
"""
Smart Attendance System - Real-Time Attendance System
Day 3: Live attendance monitoring with camera integration
"""

import cv2
import tkinter as tk
from tkinter import ttk, messagebox
import threading
from datetime import datetime, timedelta
import time
from PIL import Image, ImageTk
from smart_attendance.face_detection import FaceDetectionSystem
from smart_attendance.attendance_manager import AttendanceManager
from smart_attendance.database_manager import DatabaseManager  # Changed from db_manager to database_manager

class RealTimeAttendanceSystem:
    def __init__(self):
        """Initialize the real-time attendance system"""
        # Initialize core components
        self.db = DatabaseManager()
        self.face_detector = FaceDetectionSystem(self.db)
        self.attendance_manager = AttendanceManager(self.db)
        
        # Camera settings
        self.camera = None
        self.camera_active = False
        self.current_frame = None
        self.processing_active = True
        
        # Attendance tracking
        self.active_session_id = None
        self.attendance_stats = {
            'total_detections': 0,
            'successful_recognitions': 0,
            'attendance_marked': 0
        }
        
        # GUI components
        self.root = None
        self.setup_gui()
        
        # Processing thread
        self.processing_thread = None
        
    def setup_gui(self):
        """Set up the main GUI interface"""
        self.root = tk.Tk()
        self.root.title("Smart Attendance System - Real-Time Monitoring")
        self.root.geometry("1200x800")
        
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Real-Time Attendance Monitoring", 
                               font=("Arial", 18, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Left panel - Camera feed
        self.setup_camera_panel(main_frame)
        
        # Center panel - Session management
        self.setup_session_panel(main_frame)
        
        # Right panel - Live attendance
        self.setup_attendance_panel(main_frame)
        
        # Bottom panel - Controls and stats
        self.setup_control_panel(main_frame)
        
    def setup_camera_panel(self, parent):
        """Set up camera feed panel"""
        camera_frame = ttk.LabelFrame(parent, text="Live Camera Feed", padding="10")
        camera_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        # Camera display
        self.camera_label = ttk.Label(camera_frame, text="Camera feed will appear here\nClick 'Start Camera' to begin")
        self.camera_label.grid(row=0, column=0, pady=(0, 10))
        
        # Camera controls
        control_frame = ttk.Frame(camera_frame)
        control_frame.grid(row=1, column=0, pady=(10, 0))
        
        self.start_camera_btn = ttk.Button(control_frame, text="Start Camera", 
                                         command=self.start_camera)
        self.start_camera_btn.grid(row=0, column=0, padx=(0, 5))
        
        self.stop_camera_btn = ttk.Button(control_frame, text="Stop Camera", 
                                        command=self.stop_camera, state='disabled')
        self.stop_camera_btn.grid(row=0, column=1, padx=5)
        
        # Detection settings
        settings_frame = ttk.LabelFrame(camera_frame, text="Detection Settings", padding="5")
        settings_frame.grid(row=2, column=0, pady=(10, 0), sticky=(tk.W, tk.E))
        
        ttk.Label(settings_frame, text="Recognition Threshold:").grid(row=0, column=0, sticky=tk.W)
        self.threshold_var = tk.DoubleVar(value=0.6)
        threshold_scale = ttk.Scale(settings_frame, from_=0.3, to=0.9, 
                                  variable=self.threshold_var, orient=tk.HORIZONTAL)
        threshold_scale.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 0))
        
        ttk.Label(settings_frame, text="Processing Frequency:").grid(row=1, column=0, sticky=tk.W)
        self.frequency_var = tk.IntVar(value=3)
        frequency_scale = ttk.Scale(settings_frame, from_=1, to=10, 
                                   variable=self.frequency_var, orient=tk.HORIZONTAL)
        frequency_scale.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(5, 0))
        
    def setup_session_panel(self, parent):
        """Set up session management panel"""
        session_frame = ttk.LabelFrame(parent, text="Session Management", padding="10")
        session_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        # Session creation
        create_frame = ttk.LabelFrame(session_frame, text="Create New Session", padding="10")
        create_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Session form
        ttk.Label(create_frame, text="Class:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.class_var = tk.StringVar()
        class_combo = ttk.Combobox(create_frame, textvariable=self.class_var, width=15)
        class_combo['values'] = ('9A', '9B', '10A', '10B', '11A', '11B', '12A', '12B')
        class_combo.grid(row=0, column=1, pady=2, padx=(5, 0))
        
        ttk.Label(create_frame, text="Subject:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.subject_var = tk.StringVar()
        subject_combo = ttk.Combobox(create_frame, textvariable=self.subject_var, width=15)
        subject_combo['values'] = ('Mathematics', 'Science', 'English', 'History', 'Geography')
        subject_combo.grid(row=1, column=1, pady=2, padx=(5, 0))
        
        ttk.Label(create_frame, text="Duration (min):").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.duration_var = tk.IntVar(value=60)
        duration_spin = ttk.Spinbox(create_frame, from_=30, to=120, textvariable=self.duration_var, width=15)
        duration_spin.grid(row=2, column=1, pady=2, padx=(5, 0))
        
        ttk.Button(create_frame, text="Start Session", 
                  command=self.start_session).grid(row=3, column=0, columnspan=2, pady=(10, 0))
        
        # Active session display
        active_frame = ttk.LabelFrame(session_frame, text="Active Session", padding="10")
        active_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.session_info_label = ttk.Label(active_frame, text="No active session")
        self.session_info_label.grid(row=0, column=0, sticky=tk.W)
        
        self.end_session_btn = ttk.Button(active_frame, text="End Session", 
                                        command=self.end_session, state='disabled')
        self.end_session_btn.grid(row=1, column=0, pady=(10, 0))
        
        # Session statistics
        stats_frame = ttk.LabelFrame(session_frame, text="Session Statistics", padding="10")
        stats_frame.grid(row=2, column=0, sticky=(tk.W, tk.E))
        
        self.stats_text = tk.Text(stats_frame, height=8, width=30)
        self.stats_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Scrollbar for stats
        stats_scroll = ttk.Scrollbar(stats_frame, orient=tk.VERTICAL, command=self.stats_text.yview)
        stats_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.stats_text.configure(yscrollcommand=stats_scroll.set)
        
    def setup_attendance_panel(self, parent):
        """Set up live attendance panel"""
        attendance_frame = ttk.LabelFrame(parent, text="Live Attendance", padding="10")
        attendance_frame.grid(row=1, column=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(10, 0))
        
        # Attendance list
        self.attendance_tree = ttk.Treeview(attendance_frame, columns=('Time', 'Status', 'Confidence'), 
                                           show='tree headings', height=15)
        
        self.attendance_tree.heading('#0', text='Student', anchor=tk.W)
        self.attendance_tree.heading('Time', text='Time', anchor=tk.W)
        self.attendance_tree.heading('Status', text='Status', anchor=tk.W)
        self.attendance_tree.heading('Confidence', text='Confidence', anchor=tk.W)
        
        self.attendance_tree.column('#0', width=120)
        self.attendance_tree.column('Time', width=80)
        self.attendance_tree.column('Status', width=80)
        self.attendance_tree.column('Confidence', width=80)
        
        self.attendance_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar for attendance list
        attendance_scroll = ttk.Scrollbar(attendance_frame, orient=tk.VERTICAL, 
                                        command=self.attendance_tree.yview)
        attendance_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.attendance_tree.configure(yscrollcommand=attendance_scroll.set)
        
        # Refresh button
        ttk.Button(attendance_frame, text="Refresh Attendance", 
                  command=self.refresh_attendance).grid(row=1, column=0, pady=(10, 0))
        
    def setup_control_panel(self, parent):
        """Set up control and status panel"""
        control_frame = ttk.Frame(parent)
        control_frame.grid(row=2, column=0, columnspan=3, pady=(20, 0), sticky=(tk.W, tk.E))
        
        # Status indicators
        status_frame = ttk.LabelFrame(control_frame, text="System Status", padding="10")
        status_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        self.camera_status = ttk.Label(status_frame, text="📹 Camera: Stopped", foreground="red")
        self.camera_status.grid(row=0, column=0, sticky=tk.W, padx=5)
        
        self.session_status = ttk.Label(status_frame, text="📚 Session: None", foreground="red")
        self.session_status.grid(row=0, column=1, sticky=tk.W, padx=5)
        
        self.processing_status = ttk.Label(status_frame, text="🔄 Processing: Ready", foreground="green")
        self.processing_status.grid(row=0, column=2, sticky=tk.W, padx=5)
        
        # Performance stats
        perf_frame = ttk.LabelFrame(control_frame, text="Performance", padding="10")
        perf_frame.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        self.detection_count_label = ttk.Label(perf_frame, text="Detections: 0")
        self.detection_count_label.grid(row=0, column=0, padx=5)
        
        self.recognition_count_label = ttk.Label(perf_frame, text="Recognitions: 0")
        self.recognition_count_label.grid(row=0, column=1, padx=5)
        
        self.attendance_count_label = ttk.Label(perf_frame, text="Attendance: 0")
        self.attendance_count_label.grid(row=0, column=2, padx=5)
        
    def start_camera(self):
        """Start camera and begin processing"""
        try:
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                messagebox.showerror("Error", "Could not access camera")
                return
            
            self.camera_active = True
            self.start_camera_btn.configure(state='disabled')
            self.stop_camera_btn.configure(state='normal')
            
            # Update status
            self.camera_status.configure(text="📹 Camera: Active", foreground="green")
            
            # Start processing thread
            self.processing_active = True
            self.processing_thread = threading.Thread(target=self.process_camera_feed, daemon=True)
            self.processing_thread.start()
            
            # Start GUI update loop
            self.update_camera_display()
            
            print("✅ Camera started and processing began")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start camera: {str(e)}")
    
    def stop_camera(self):
        """Stop camera and processing"""
        self.camera_active = False
        self.processing_active = False
        
        if self.camera:
            self.camera.release()
            self.camera = None
            
        self.start_camera_btn.configure(state='normal')
        self.stop_camera_btn.configure(state='disabled')
        
        # Update status
        self.camera_status.configure(text="📹 Camera: Stopped", foreground="red")
        self.camera_label.configure(image='', text="Camera stopped")
        
        print("✅ Camera stopped")
    
    def process_camera_feed(self):
        """Process camera feed for face detection and attendance"""
        frame_count = 0
        
        while self.processing_active and self.camera_active:
            try:
                if self.camera is None:
                    break
                    
                ret, frame = self.camera.read()
                if not ret:
                    continue
                
                frame_count += 1
                
                # Process every Nth frame based on frequency setting
                frequency = max(1, int(self.frequency_var.get()))
                
                if frame_count % frequency == 0 and self.active_session_id:
                    # Update recognition threshold
                    self.face_detector.recognition_threshold = self.threshold_var.get()
                    
                    # Process frame for face recognition
                    processed_frame, locations, names, student_ids = self.face_detector.process_frame(frame)
                    
                    # Update stats
                    self.attendance_stats['total_detections'] += len(locations)
                    
                    # Mark attendance for recognized students
                    for student_id, name in zip(student_ids, names):
                        if student_id and name != "Unknown":
                            self.attendance_stats['successful_recognitions'] += 1
                            
                            # Calculate confidence (simplified)
                            confidence = min(0.95, self.threshold_var.get() + 0.2)
                            
                            # Mark attendance
                            success = self.attendance_manager.mark_attendance(
                                student_id, 
                                self.active_session_id, 
                                confidence=confidence
                            )
                            
                            if success:
                                self.attendance_stats['attendance_marked'] += 1
                                
                                # Update GUI on main thread
                                self.root.after(0, self.on_attendance_marked, student_id, name)
                    
                    # Store processed frame for display
                    self.current_frame = processed_frame
                else:
                    self.current_frame = frame
                
                # Small delay to prevent excessive CPU usage
                time.sleep(0.1)
                
            except Exception as e:
                print(f"❌ Error in camera processing: {e}")
                time.sleep(1)  # Wait before retrying
    
    def update_camera_display(self):
        """Update camera display in GUI"""
        if self.camera_active and self.current_frame is not None:
            try:
                # Resize frame for display
                display_frame = cv2.resize(self.current_frame, (480, 360))
                
                # Convert BGR to RGB
                rgb_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
                
                # Convert to PIL Image and then PhotoImage
                pil_image = Image.fromarray(rgb_frame)
                photo = ImageTk.PhotoImage(pil_image)
                
                # Update label
                self.camera_label.configure(image=photo, text="")
                self.camera_label.image = photo  # Keep a reference
                
                # Update performance stats
                self.update_performance_display()
                
            except Exception as e:
                print(f"❌ Error updating camera display: {e}")
        
        # Schedule next update
        if self.camera_active:
            self.root.after(100, self.update_camera_display)
    
    def update_performance_display(self):
        """Update performance statistics display"""
        self.detection_count_label.configure(text=f"Detections: {self.attendance_stats['total_detections']}")
        self.recognition_count_label.configure(text=f"Recognitions: {self.attendance_stats['successful_recognitions']}")
        self.attendance_count_label.configure(text=f"Attendance: {self.attendance_stats['attendance_marked']}")
    
    def start_session(self):
        """Start a new attendance session"""
        if not self.class_var.get() or not self.subject_var.get():
            messagebox.showerror("Error", "Please fill in class and subject")
            return
        
        # Create new session
        current_time = datetime.now().strftime("%H:%M:%S")
        session_id = self.attendance_manager.create_class_session(
            class_name=self.class_var.get(),
            subject=self.subject_var.get(),
            start_time=current_time,
            duration_minutes=self.duration_var.get()
        )
        
        if session_id:
            self.active_session_id = session_id
            
            # Update GUI
            session_info = f"Class: {self.class_var.get()}\nSubject: {self.subject_var.get()}\nDuration: {self.duration_var.get()} min\nStarted: {datetime.now().strftime('%H:%M:%S')}"
            self.session_info_label.configure(text=session_info)
            self.end_session_btn.configure(state='normal')
            self.session_status.configure(text="📚 Session: Active", foreground="green")
            
            # Clear previous stats
            self.attendance_stats = {
                'total_detections': 0,
                'successful_recognitions': 0,
                'attendance_marked': 0
            }
            
            # Refresh attendance display
            self.refresh_attendance()
            
            messagebox.showinfo("Success", f"Session started for {self.class_var.get()} - {self.subject_var.get()}")
    
    def end_session(self):
        """End the current session"""
        if self.active_session_id:
            success = self.attendance_manager.end_session(self.active_session_id)
            
            if success:
                self.active_session_id = None
                self.session_info_label.configure(text="No active session")
                self.end_session_btn.configure(state='disabled')
                self.session_status.configure(text="📚 Session: None", foreground="red")
                
                messagebox.showinfo("Success", "Session ended successfully")
    
    def on_attendance_marked(self, student_id, student_name):
        """Handle attendance marking in GUI thread"""
        # Add to attendance tree
        current_time = datetime.now().strftime("%H:%M:%S")
        self.attendance_tree.insert('', 0, text=student_name, values=(current_time, 'Present', '95%'))
        
        # Update session stats
        self.update_session_stats()
    
    def update_session_stats(self):
        """Update session statistics display"""
        if self.active_session_id:
            summary = self.attendance_manager.get_session_attendance_summary(self.active_session_id)
            
            if summary:
                stats_text = f"""Session: {summary['class_name']} - {summary['subject']}
Total Students: {summary['total_students']}
Present: {summary['present_count']}
Late: {summary['late_count']}
Absent: {summary['absent_count']}
Attendance: {summary['attendance_percentage']}%

Detection Stats:
Total Detections: {self.attendance_stats['total_detections']}
Successful Recognitions: {self.attendance_stats['successful_recognitions']}
Attendance Marked: {self.attendance_stats['attendance_marked']}
"""
                
                self.stats_text.delete(1.0, tk.END)
                self.stats_text.insert(1.0, stats_text)
    
    def refresh_attendance(self):
        """Refresh the attendance display"""
        # Clear existing items
        for item in self.attendance_tree.get_children():
            self.attendance_tree.delete(item)
        
        if self.active_session_id:
            summary = self.attendance_manager.get_session_attendance_summary(self.active_session_id)
            
            if summary and summary['records']:
                for record in summary['records']:
                    if record['time_in']:
                        student_name = f"{record['first_name']} {record['last_name']}"
                        time_in = record['time_in']
                        status = record['status'] or 'Present'
                        confidence = f"{int((record['confidence'] or 0.95) * 100)}%"
                        
                        self.attendance_tree.insert('', tk.END, text=student_name, 
                                                   values=(time_in, status, confidence))
    
    def run(self):
        """Run the application"""
        # Set up window closing handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Start the main loop
        self.root.mainloop()
    
    def on_closing(self):
        """Handle window closing"""
        self.processing_active = False
        
        if self.camera_active:
            self.stop_camera()
        
        if self.active_session_id:
            self.attendance_manager.end_session(self.active_session_id)
        
        self.root.destroy()

def main():
    """Main function"""
    print("🚀 STARTING REAL-TIME ATTENDANCE SYSTEM")
    print("=" * 50)
    
    # Create and run the application
    app = RealTimeAttendanceSystem()
    app.run()

if __name__ == "__main__":
    main()
