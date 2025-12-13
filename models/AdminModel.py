import mysql.connector
from mysql.connector import Error
from datetime import datetime


class AdminModel:
    def __init__(self):
        """Initialize with database connection parameters"""
        self.host = "localhost"
        self.user = "root"
        self.password = ""
        self.database = "DALLSys"

        self.connection = None
        self.connected = False

        # Establish connection on initialization
        self.connect()

    def connect(self):
        """Establish database connection"""
        try:
            if self.connection and self.connection.is_connected():
                return True

            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            self.connected = True
            print("Admin Model: Database connected successfully")
            return True

        except Error as e:
            print(f"Admin Model: Database connection error - {e}")
            self.connected = False
            return False

    def ensure_connection(self):
        """Ensure database connection is active"""
        try:
            if not self.connection or not self.connection.is_connected():
                return self.connect()
            return True
        except Error:
            return self.connect()

    # Dashboard Statistics Methods
    def get_total_users(self):
        """Get total number of users"""
        if not self.ensure_connection():
            return 0

        try:
            cursor = self.connection.cursor()
            query = "SELECT COUNT(*) FROM users"
            cursor.execute(query)
            result = cursor.fetchone()
            cursor.close()
            return result[0] if result else 0
        except Error as e:
            print(f"Error getting total users: {e}")
            return 0

    def get_active_users(self):
        """Get number of active users"""
        if not self.ensure_connection():
            return 0

        try:
            cursor = self.connection.cursor()
            query = "SELECT COUNT(*) FROM users WHERE status = 'Active'"
            cursor.execute(query)
            result = cursor.fetchone()
            cursor.close()
            return result[0] if result else 0
        except Error as e:
            print(f"Error getting active users: {e}")
            return 0

    def get_total_appointments(self):
        """Get total number of appointments"""
        if not self.ensure_connection():
            return 0

        try:
            cursor = self.connection.cursor()
            query = "SELECT COUNT(*) FROM appointments"
            cursor.execute(query)
            result = cursor.fetchone()
            cursor.close()
            return result[0] if result else 0
        except Error as e:
            print(f"Error getting total appointments: {e}")
            return 0

    def get_pending_appointments(self):
        """Get number of pending appointments"""
        if not self.ensure_connection():
            return 0

        try:
            cursor = self.connection.cursor()
            query = "SELECT COUNT(*) FROM appointments WHERE status = 'pending'"
            cursor.execute(query)
            result = cursor.fetchone()
            cursor.close()
            return result[0] if result else 0
        except Error as e:
            print(f"Error getting pending appointments: {e}")
            return 0

    # Activity Logging Methods
    def get_recent_activity(self, limit=20):
        """Get recent system activity"""
        if not self.ensure_connection():
            return []

        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT 
                    al.timestamp,
                    CONCAT(IFNULL(ui.first_name, ''), ' ', IFNULL(ui.last_name, '')) as username,
                    al.action,
                    al.details
                FROM activity_log al
                LEFT JOIN users u ON al.user_id = u.id
                LEFT JOIN user_info ui ON u.id = ui.user_id
                ORDER BY al.timestamp DESC
                LIMIT %s
            """
            cursor.execute(query, (limit,))
            activities = cursor.fetchall()
            cursor.close()
            return activities
        except Error as e:
            print(f"Error getting activity log: {e}")
            return []

    def log_activity(self, user_id, action, details):
        """Log a system activity"""
        if not self.ensure_connection():
            return False

        try:
            cursor = self.connection.cursor()
            query = """
                INSERT INTO activity_log (user_id, action, details, timestamp)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (user_id, action, details, datetime.now()))
            self.connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error logging activity: {e}")
            return False

    # User Management Methods
    def get_all_users(self):
        """Get all users from database"""
        if not self.ensure_connection():
            return []

        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT 
                    u.id as user_id,
                    u.username,
                    u.email,
                    u.role,
                    u.status,
                    u.created_at,
                    ui.first_name as firstname,
                    ui.last_name as lastname
                FROM users u
                LEFT JOIN user_info ui ON u.id = ui.user_id
                ORDER BY u.created_at DESC
            """
            cursor.execute(query)
            users = cursor.fetchall()
            cursor.close()
            return users
        except Error as e:
            print(f"Error getting users: {e}")
            return []

    def get_user_by_id(self, user_id):
        """Get a specific user by ID"""
        if not self.ensure_connection():
            return None

        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT 
                    u.id as user_id,
                    u.username,
                    u.email,
                    u.role,
                    u.status,
                    u.created_at,
                    ui.first_name as firstname,
                    ui.last_name as lastname,
                    ui.phone_number
                FROM users u
                LEFT JOIN user_info ui ON u.id = ui.user_id
                WHERE u.id = %s
            """
            cursor.execute(query, (user_id,))
            user = cursor.fetchone()
            cursor.close()
            return user
        except Error as e:
            print(f"Error getting user: {e}")
            return None

    def create_user(self, user_data):
        """Create a new user"""
        if not self.ensure_connection():
            return None

        try:
            cursor = self.connection.cursor()

            # Check if username already exists
            check_query = "SELECT id FROM users WHERE username = %s"
            cursor.execute(check_query, (user_data['username'],))
            if cursor.fetchone():
                cursor.close()
                print("Username already exists")
                return None

            # Check if email already exists (if provided)
            if user_data.get('email'):
                check_query = "SELECT id FROM users WHERE email = %s"
                cursor.execute(check_query, (user_data['email'],))
                if cursor.fetchone():
                    cursor.close()
                    print("Email already exists")
                    return None

            # Insert new user
            query = """
                INSERT INTO users (username, email, passwordd, role, status, created_at)
                VALUES (%s, %s, %s, %s, 'Active', %s)
            """
            values = (
                user_data['username'],
                user_data.get('email'),
                user_data['password'],  # In production, hash this!
                user_data['role'],
                datetime.now()
            )

            cursor.execute(query, values)
            user_id = cursor.lastrowid

            # Insert user info
            info_query = """
                INSERT INTO user_info (user_id, first_name, last_name, phone_number)
                VALUES (%s, %s, %s, %s)
            """
            info_values = (
                user_id,
                user_data.get('firstname', ''),
                user_data.get('lastname', ''),
                user_data.get('phone_number')
            )
            cursor.execute(info_query, info_values)

            self.connection.commit()
            cursor.close()

            print(f"User created successfully with ID: {user_id}")
            return user_id

        except Error as e:
            print(f"Error creating user: {e}")
            self.connection.rollback()
            return None

    def update_user(self, user_id, user_data):
        """Update existing user"""
        if not self.ensure_connection():
            return False

        try:
            cursor = self.connection.cursor()

            # Update users table
            query = """
                UPDATE users
                SET username = %s,
                    email = %s,
                    role = %s
                WHERE id = %s
            """
            values = (
                user_data['username'],
                user_data.get('email'),
                user_data['role'],
                user_id
            )
            cursor.execute(query, values)

            # Update user_info table
            info_query = """
                UPDATE user_info
                SET first_name = %s,
                    last_name = %s,
                    phone_number = %s
                WHERE user_id = %s
            """
            info_values = (
                user_data.get('firstname', ''),
                user_data.get('lastname', ''),
                user_data.get('phone_number'),
                user_id
            )
            cursor.execute(info_query, info_values)

            self.connection.commit()
            cursor.close()
            return True

        except Error as e:
            print(f"Error updating user: {e}")
            self.connection.rollback()
            return False

    def deactivate_user(self, user_id):
        """Set user status to Inactive"""
        if not self.ensure_connection():
            return False

        try:
            cursor = self.connection.cursor()
            query = "UPDATE users SET status = 'Inactive' WHERE id = %s"
            cursor.execute(query, (user_id,))
            self.connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error deactivating user: {e}")
            self.connection.rollback()
            return False

    def activate_user(self, user_id):
        """Set user status to Active"""
        if not self.ensure_connection():
            return False

        try:
            cursor = self.connection.cursor()
            query = "UPDATE users SET status = 'Active' WHERE id = %s"
            cursor.execute(query, (user_id,))
            self.connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error activating user: {e}")
            self.connection.rollback()
            return False

    def delete_user(self, user_id):
        """Permanently delete a user (use with caution)"""
        if not self.ensure_connection():
            return False

        try:
            cursor = self.connection.cursor()
            query = "DELETE FROM users WHERE id = %s"
            cursor.execute(query, (user_id,))
            self.connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error deleting user: {e}")
            self.connection.rollback()
            return False

    # Appointment Management Methods
    def get_all_appointments(self):
        """Get all appointments with related information"""
        if not self.ensure_connection():
            return []

        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT 
                    a.appointment_id,
                    a.appointment_code,
                    CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                    CONCAT(ui.first_name, ' ', ui.last_name) as doctor_name,
                    at.type_name as appointment_type,
                    a.appointment_date,
                    a.start_time,
                    a.end_time,
                    a.status,
                    d.specialization
                FROM appointments a
                LEFT JOIN patients p ON a.patient_id = p.patient_id
                LEFT JOIN users u ON a.doctor_id = u.id
                LEFT JOIN user_info ui ON u.id = ui.user_id
                LEFT JOIN doctors d ON u.id = d.user_id
                LEFT JOIN appointment_types at ON a.appointment_type_id = at.type_id
                ORDER BY a.appointment_date DESC, a.start_time DESC
            """
            cursor.execute(query)
            appointments = cursor.fetchall()
            cursor.close()
            return appointments
        except Error as e:
            print(f"Error getting appointments: {e}")
            return []

    def get_appointment_by_id(self, appointment_id):
        """Get a specific appointment by ID"""
        if not self.ensure_connection():
            return None

        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT 
                    a.*,
                    CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                    CONCAT(ui.first_name, ' ', ui.last_name) as doctor_name,
                    at.type_name as appointment_type,
                    d.specialization
                FROM appointments a
                LEFT JOIN patients p ON a.patient_id = p.patient_id
                LEFT JOIN users u ON a.doctor_id = u.id
                LEFT JOIN user_info ui ON u.id = ui.user_id
                LEFT JOIN doctors d ON u.id = d.user_id
                LEFT JOIN appointment_types at ON a.appointment_type_id = at.type_id
                WHERE a.appointment_id = %s
            """
            cursor.execute(query, (appointment_id,))
            appointment = cursor.fetchone()
            cursor.close()
            return appointment
        except Error as e:
            print(f"Error getting appointment: {e}")
            return None

    def update_appointment_status(self, appointment_id, status):
        """Update appointment status"""
        if not self.ensure_connection():
            return False

        try:
            cursor = self.connection.cursor()
            query = "UPDATE appointments SET status = %s WHERE appointment_id = %s"
            cursor.execute(query, (status, appointment_id))
            self.connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error updating appointment status: {e}")
            self.connection.rollback()
            return False

    def close(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            self.connected = False
            print("Admin Model: Database connection closed")