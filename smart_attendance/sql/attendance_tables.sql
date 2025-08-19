-- Classes table for storing class session information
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
);

-- Attendance table for tracking student attendance
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    date DATE NOT NULL,
    time_in TIME NOT NULL,
    time_out TIME,
    status TEXT CHECK(status IN ('present', 'late', 'early_exit')) NOT NULL,
    duration_minutes INTEGER,
    confidence REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(student_id) REFERENCES students(student_id)
);

-- Index for faster attendance queries
CREATE INDEX IF NOT EXISTS idx_attendance_student_date 
ON attendance(student_id, date);

-- Index for faster class queries
CREATE INDEX IF NOT EXISTS idx_classes_class_name 
ON classes(class_name);
