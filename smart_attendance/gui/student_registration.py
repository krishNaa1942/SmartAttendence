#!/usr/bin/env python3
"""
Smart Attendance System - Student Registration GUI
Day 2: Simple interface for registering students
"""

import tkinter as tk
from tkinter import ttk, messagebox
import cv2
import os
from PIL import Image, ImageTk
import sys
import os.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database_manager import DatabaseManager

class StudentRegistrationApp:
    def __init__(self, root):
        print("Initializing GUI components...")
        self.root = root
        self.root.title("Smart Attendance System - Student Registration")
        self.root.geometry("800x600")
        
        # Initialize database
        print("Connecting to database...")
        self.db = DatabaseManager()
        
        # Camera variables
        self.camera = None
        self.camera_active = False
        self.current_frame = None
        
        print("Setting up GUI layout...")
        
        # Setup GUI
        self.setup_gui()
        
    def setup_gui(self):
        """Set up the GUI layout"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Student Registration System", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Left side - Form
        form_frame = ttk.LabelFrame(main_frame, text="Student Information", padding="10")
        form_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        # Form fields
        self.create_form_fields(form_frame)
        
        # Right side - Camera
        camera_frame = ttk.LabelFrame(main_frame, text="Photo Capture", padding="10")
        camera_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.create_camera_interface(camera_frame)
        
        # Bottom - Buttons and Status
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=(20, 0), sticky=(tk.W, tk.E))
        
        self.create_buttons(button_frame)
        
        # Configure column weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
    def create_form_fields(self, parent):
        """Create form input fields"""
        # Student ID
        ttk.Label(parent, text="Student ID:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.student_id_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.student_id_var, width=20).grid(row=0, column=1, pady=2, padx=(5, 0))
        
        # First Name
        ttk.Label(parent, text="First Name:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.first_name_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.first_name_var, width=20).grid(row=1, column=1, pady=2, padx=(5, 0))
        
        # Last Name
        ttk.Label(parent, text="Last Name:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.last_name_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.last_name_var, width=20).grid(row=2, column=1, pady=2, padx=(5, 0))
        
        # Class
        ttk.Label(parent, text="Class:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.class_var = tk.StringVar()
        class_combo = ttk.Combobox(parent, textvariable=self.class_var, width=18)
        class_combo['values'] = ('9A', '9B', '10A', '10B', '11A', '11B', '12A', '12B')
        class_combo.grid(row=3, column=1, pady=2, padx=(5, 0))
        
        # Roll Number
        ttk.Label(parent, text="Roll Number:").grid(row=4, column=0, sticky=tk.W, pady=2)
        self.roll_number_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.roll_number_var, width=20).grid(row=4, column=1, pady=2, padx=(5, 0))
        
        # Email
        ttk.Label(parent, text="Email:").grid(row=5, column=0, sticky=tk.W, pady=2)
        self.email_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.email_var, width=20).grid(row=5, column=1, pady=2, padx=(5, 0))
        
        # Phone
        ttk.Label(parent, text="Phone:").grid(row=6, column=0, sticky=tk.W, pady=2)
        self.phone_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.phone_var, width=20).grid(row=6, column=1, pady=2, padx=(5, 0))
        
    def create_camera_interface(self, parent):
        """Create camera interface"""
        # Camera display
        self.camera_label = ttk.Label(parent, text="Camera feed will appear here")
        self.camera_label.grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        # Camera controls
        self.start_camera_btn = ttk.Button(parent, text="Start Camera", command=self.start_camera)
        self.start_camera_btn.grid(row=1, column=0, padx=(0, 5))
        
        self.capture_btn = ttk.Button(parent, text="Capture Photo", command=self.capture_photo, state='disabled')
        self.capture_btn.grid(row=1, column=1, padx=(5, 0))
        
        # Photo status
        self.photo_status = ttk.Label(parent, text="No photo captured")
        self.photo_status.grid(row=2, column=0, columnspan=2, pady=(10, 0))
        
    def create_buttons(self, parent):
        """Create action buttons"""
        # Register button
        self.register_btn = ttk.Button(parent, text="Register Student", 
                                     command=self.register_student, state='disabled')
        self.register_btn.grid(row=0, column=0, padx=(0, 10))
        
        # Clear button
        ttk.Button(parent, text="Clear Form", command=self.clear_form).grid(row=0, column=1, padx=(0, 10))
        
        # View Students button
        ttk.Button(parent, text="View Students", command=self.view_students).grid(row=0, column=2)
        
        # Status label
        self.status_label = ttk.Label(parent, text="Ready to register students")
        self.status_label.grid(row=1, column=0, columnspan=3, pady=(10, 0))
        
    def start_camera(self):
        """Start camera feed"""
        try:
            if not self.camera_active:
                # Try different camera indices
                for camera_index in range(2):  # Try first two camera indices
                    try:
                        self.camera = cv2.VideoCapture(camera_index)
                        if self.camera.isOpened():
                            self.camera_active = True
                            self.start_camera_btn.configure(text="Stop Camera", command=self.stop_camera)
                            self.capture_btn.configure(state='normal')
                            self.update_camera_feed()
                            self.status_label.configure(text=f"Camera {camera_index} started successfully")
                            return
                    except Exception as camera_error:
                        if self.camera:
                            self.camera.release()
                        print(f"Failed to open camera {camera_index}: {camera_error}")
                
                # If we get here, no camera was successfully opened
                messagebox.showerror("Error", "Could not access any camera. Please check your camera connection.")
                self.status_label.configure(text="Camera access failed")
            
        except Exception as e:
            messagebox.showerror("Error", f"Camera error: {str(e)}")
            self.status_label.configure(text="Camera error occurred")
            
    def stop_camera(self):
        """Stop camera feed"""
        self.camera_active = False
        if self.camera:
            self.camera.release()
            self.camera = None
        
        self.start_camera_btn.configure(text="Start Camera", command=self.start_camera)
        self.capture_btn.configure(state='disabled')
        self.camera_label.configure(image='', text="Camera stopped")
        self.status_label.configure(text="Camera stopped")
        
    def update_camera_feed(self):
        """Update camera feed display"""
        if self.camera_active and self.camera:
            ret, frame = self.camera.read()
            if ret:
                # Resize frame for display
                frame = cv2.resize(frame, (320, 240))
                
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Convert to PIL Image and then to PhotoImage
                pil_image = Image.fromarray(frame_rgb)
                photo = ImageTk.PhotoImage(pil_image)
                
                # Update label
                self.camera_label.configure(image=photo, text="")
                self.camera_label.image = photo  # Keep a reference
                
                # Store current frame
                self.current_frame = frame
                
                # Schedule next update
                self.root.after(30, self.update_camera_feed)
            
    def capture_photo(self):
        """Capture photo from camera"""
        if self.current_frame is not None and self.student_id_var.get():
            try:
                student_id = self.student_id_var.get()
                
                # Create student images directory
                os.makedirs("data/students", exist_ok=True)
                
                # Save photo
                photo_path = f"data/students/{student_id}.jpg"
                cv2.imwrite(photo_path, self.current_frame)
                
                self.photo_status.configure(text=f"Photo saved: {student_id}.jpg")
                self.register_btn.configure(state='normal')
                self.status_label.configure(text="Photo captured successfully - ready to register")
                
                # Store photo path for registration
                self.captured_photo_path = photo_path
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to capture photo: {str(e)}")
        else:
            messagebox.showwarning("Warning", "Please enter Student ID and ensure camera is running")
            
    def register_student(self):
        """Register student in database"""
        # Validate form
        if not self.validate_form():
            return
            
        try:
            # Prepare student data
            student_data = {
                'student_id': self.student_id_var.get(),
                'first_name': self.first_name_var.get(),
                'last_name': self.last_name_var.get(),
                'class_name': self.class_var.get(),
                'roll_number': self.roll_number_var.get(),
                'email': self.email_var.get(),
                'phone': self.phone_var.get(),
                'image_path': getattr(self, 'captured_photo_path', '')
            }
            
            # Add to database
            if self.db.add_student(student_data):
                messagebox.showinfo("Success", 
                    f"Student {student_data['first_name']} {student_data['last_name']} registered successfully!")
                
                # Log the event
                self.db.log_event('registration', 
                    f"Student registered: {student_data['student_id']}", 
                    student_data)
                
                # Clear form
                self.clear_form()
                self.status_label.configure(text="Student registered successfully")
                
            else:
                messagebox.showerror("Error", "Failed to register student. Student ID may already exist.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Registration failed: {str(e)}")
            
    def validate_form(self):
        """Validate form data"""
        required_fields = [
            (self.student_id_var.get(), "Student ID"),
            (self.first_name_var.get(), "First Name"),
            (self.last_name_var.get(), "Last Name"),
            (self.class_var.get(), "Class"),
            (self.roll_number_var.get(), "Roll Number")
        ]
        
        for value, field_name in required_fields:
            if not value.strip():
                messagebox.showerror("Validation Error", f"{field_name} is required")
                return False
                
        return True
        
    def clear_form(self):
        """Clear all form fields"""
        self.student_id_var.set("")
        self.first_name_var.set("")
        self.last_name_var.set("")
        self.class_var.set("")
        self.roll_number_var.set("")
        self.email_var.set("")
        self.phone_var.set("")
        
        self.photo_status.configure(text="No photo captured")
        self.register_btn.configure(state='disabled')
        
        # Reset photo path
        if hasattr(self, 'captured_photo_path'):
            delattr(self, 'captured_photo_path')
            
    def view_students(self):
        """Show registered students in a new window"""
        students = self.db.get_all_students()
        
        # Create new window
        student_window = tk.Toplevel(self.root)
        student_window.title("Registered Students")
        student_window.geometry("600x400")
        
        # Create treeview
        tree = ttk.Treeview(student_window, columns=('ID', 'Name', 'Class', 'Roll'), show='headings')
        tree.heading('ID', text='Student ID', anchor=tk.W)
        tree.heading('Name', text='Name', anchor=tk.W)
        tree.heading('Class', text='Class', anchor=tk.W)
        tree.heading('Roll', text='Roll No', anchor=tk.W)
        
        # Configure column widths
        tree.column('ID', width=100)
        tree.column('Name', width=200)
        tree.column('Class', width=80)
        tree.column('Roll', width=80)
        
        # Add students to tree
        for student in students:
            tree.insert('', tk.END, values=(
                student['student_id'],
                f"{student['first_name']} {student['last_name']}",
                student['class_name'],
                student['roll_number']
            ))
        
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Add stats
        stats_frame = ttk.Frame(student_window)
        stats_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        stats = self.db.get_database_stats()
        if stats:
            ttk.Label(stats_frame, 
                     text=f"Total Students: {stats['total_students']} | " +
                          f"With Photos: {stats['students_with_encodings']}").pack()
        
    def on_closing(self):
        """Handle window closing"""
        if self.camera_active:
            self.stop_camera()
        self.root.destroy()

def main():
    """Run the application"""
    try:
        # Initialize Tkinter
        root = tk.Tk()
        
        # Create the application instance
        print("Initializing Student Registration App...")
        app = StudentRegistrationApp(root)
        
        # Handle window closing
        root.protocol("WM_DELETE_WINDOW", app.on_closing)
        
        # Center the window on screen
        window_width = 800
        window_height = 600
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        center_x = int((screen_width - window_width) / 2)
        center_y = int((screen_height - window_height) / 2)
        root.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')
        
        print("Starting GUI main loop...")
        # Force an update of the window
        root.update_idletasks()
        root.deiconify()
        
        # Start the GUI event loop
        root.mainloop()
        print("GUI closed normally")
        
    except Exception as e:
        print(f"Error starting application: {str(e)}")
        raise

if __name__ == "__main__":
    main()
