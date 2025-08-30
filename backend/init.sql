-- Database initialization script for HouRglass HR System

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    role VARCHAR(50) DEFAULT 'employee' NOT NULL,
    permissions TEXT DEFAULT '[]' NOT NULL,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    is_verified BOOLEAN DEFAULT FALSE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    last_login TIMESTAMP WITH TIME ZONE
);

-- Create employees table
CREATE TABLE IF NOT EXISTS employees (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) NOT NULL,
    employee_id VARCHAR(50) UNIQUE NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20),
    department VARCHAR(100) NOT NULL,
    position VARCHAR(100) NOT NULL,
    manager_id INTEGER REFERENCES employees(id),
    hire_date DATE NOT NULL,
    termination_date DATE,
    salary DECIMAL(10,2) NOT NULL,
    hourly_rate DECIMAL(8,2),
    employment_status VARCHAR(50) DEFAULT 'active' NOT NULL,
    is_full_time BOOLEAN DEFAULT TRUE NOT NULL,
    date_of_birth DATE,
    address TEXT,
    emergency_contact VARCHAR(255),
    emergency_phone VARCHAR(20),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
);

-- Create job_postings table
CREATE TABLE IF NOT EXISTS job_postings (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    department VARCHAR(100) NOT NULL,
    location VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    requirements TEXT NOT NULL,
    responsibilities TEXT NOT NULL,
    employment_type VARCHAR(50) DEFAULT 'full-time' NOT NULL,
    salary_range_min INTEGER,
    salary_range_max INTEGER,
    status VARCHAR(50) DEFAULT 'active' NOT NULL,
    posted_date DATE NOT NULL,
    closing_date DATE,
    hiring_manager_id INTEGER REFERENCES employees(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
);

-- Create candidates table
CREATE TABLE IF NOT EXISTS candidates (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20),
    job_posting_id INTEGER REFERENCES job_postings(id),
    resume_path VARCHAR(500),
    cover_letter TEXT,
    status VARCHAR(50) DEFAULT 'applied' NOT NULL,
    application_date DATE NOT NULL,
    last_contact_date DATE,
    interview_notes TEXT,
    interview_score INTEGER,
    offer_salary INTEGER,
    offer_date DATE,
    offer_accepted BOOLEAN,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
);

-- Create interviews table
CREATE TABLE IF NOT EXISTS interviews (
    id SERIAL PRIMARY KEY,
    candidate_id INTEGER REFERENCES candidates(id) NOT NULL,
    interviewer_id INTEGER REFERENCES employees(id) NOT NULL,
    interview_type VARCHAR(50) DEFAULT 'phone' NOT NULL,
    scheduled_date TIMESTAMP WITH TIME ZONE NOT NULL,
    duration_minutes INTEGER DEFAULT 60 NOT NULL,
    status VARCHAR(50) DEFAULT 'scheduled' NOT NULL,
    notes TEXT,
    score INTEGER,
    recommendation VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
);

-- Create offers table
CREATE TABLE IF NOT EXISTS offers (
    id SERIAL PRIMARY KEY,
    candidate_id INTEGER REFERENCES candidates(id) NOT NULL,
    position VARCHAR(200) NOT NULL,
    department VARCHAR(100) NOT NULL,
    salary INTEGER NOT NULL,
    bonus INTEGER,
    equity VARCHAR(100),
    benefits_summary TEXT,
    start_date DATE NOT NULL,
    status VARCHAR(50) DEFAULT 'pending' NOT NULL,
    offer_date DATE NOT NULL,
    response_deadline DATE,
    response_date DATE,
    offer_letter_path VARCHAR(500),
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
);

-- Create payroll table
CREATE TABLE IF NOT EXISTS payroll (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER REFERENCES employees(id) NOT NULL,
    pay_period_start DATE NOT NULL,
    pay_period_end DATE NOT NULL,
    pay_date DATE NOT NULL,
    base_salary DECIMAL(10,2) NOT NULL,
    overtime_hours DECIMAL(5,2) DEFAULT 0 NOT NULL,
    overtime_rate DECIMAL(5,2) NOT NULL,
    bonus DECIMAL(10,2) DEFAULT 0 NOT NULL,
    commission DECIMAL(10,2) DEFAULT 0 NOT NULL,
    federal_tax DECIMAL(10,2) DEFAULT 0 NOT NULL,
    state_tax DECIMAL(10,2) DEFAULT 0 NOT NULL,
    social_security DECIMAL(10,2) DEFAULT 0 NOT NULL,
    medicare DECIMAL(10,2) DEFAULT 0 NOT NULL,
    health_insurance DECIMAL(10,2) DEFAULT 0 NOT NULL,
    retirement DECIMAL(10,2) DEFAULT 0 NOT NULL,
    other_deductions DECIMAL(10,2) DEFAULT 0 NOT NULL,
    gross_pay DECIMAL(10,2) NOT NULL,
    total_deductions DECIMAL(10,2) NOT NULL,
    net_pay DECIMAL(10,2) NOT NULL,
    status VARCHAR(50) DEFAULT 'pending' NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
);

-- Create audit_logs table
CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(50) NOT NULL,
    resource_id INTEGER,
    details TEXT,
    ip_address VARCHAR(45),
    user_agent VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_employees_employee_id ON employees(employee_id);
CREATE INDEX IF NOT EXISTS idx_employees_email ON employees(email);
CREATE INDEX IF NOT EXISTS idx_employees_department ON employees(department);
CREATE INDEX IF NOT EXISTS idx_candidates_email ON candidates(email);
CREATE INDEX IF NOT EXISTS idx_candidates_status ON candidates(status);
CREATE INDEX IF NOT EXISTS idx_job_postings_status ON job_postings(status);
CREATE INDEX IF NOT EXISTS idx_payroll_employee_id ON payroll(employee_id);
CREATE INDEX IF NOT EXISTS idx_payroll_pay_date ON payroll(pay_date);
CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_action ON audit_logs(action);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);

-- Enable Row Level Security (RLS)
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE employees ENABLE ROW LEVEL SECURITY;
ALTER TABLE job_postings ENABLE ROW LEVEL SECURITY;
ALTER TABLE candidates ENABLE ROW LEVEL SECURITY;
ALTER TABLE interviews ENABLE ROW LEVEL SECURITY;
ALTER TABLE offers ENABLE ROW LEVEL SECURITY;
ALTER TABLE payroll ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;

-- Insert sample data
INSERT INTO users (email, username, hashed_password, first_name, last_name, role, permissions) VALUES
('admin@hourglass.com', 'admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj3bp.gS.Oi', 'Admin', 'User', 'admin', '["read:all", "write:all", "delete:all"]'),
('hr@hourglass.com', 'hr_manager', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj3bp.gS.Oi', 'HR', 'Manager', 'hr_manager', '["read:employees", "write:employees", "read:payroll", "write:payroll"]'),
('employee@hourglass.com', 'employee', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj3bp.gS.Oi', 'John', 'Doe', 'employee', '["read:own"]');

INSERT INTO employees (user_id, employee_id, first_name, last_name, email, department, position, hire_date, salary) VALUES
(2, 'EMP001', 'HR', 'Manager', 'hr@hourglass.com', 'Human Resources', 'HR Manager', '2024-01-15', 75000.00),
(3, 'EMP002', 'John', 'Doe', 'employee@hourglass.com', 'Engineering', 'Software Engineer', '2024-02-01', 85000.00);

-- Sample job posting
INSERT INTO job_postings (title, department, location, description, requirements, responsibilities, employment_type, salary_range_min, salary_range_max, status, posted_date) VALUES
('Senior Software Engineer', 'Engineering', 'Remote', 'We are looking for a senior software engineer to join our team.', '5+ years experience, Python, JavaScript', 'Develop features, mentor junior developers, code reviews', 'full-time', 80000, 120000, 'active', '2024-08-01');

-- Sample candidate
INSERT INTO candidates (first_name, last_name, email, job_posting_id, status, application_date) VALUES
('Jane', 'Smith', 'jane.smith@email.com', 1, 'applied', '2024-08-05');

