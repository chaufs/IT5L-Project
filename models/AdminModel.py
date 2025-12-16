import mysql.connector
from datetime import datetime


class AdminModel:
    def __init__(self):
        self.host = "localhost"
        self.user = "root"
        self.password = ""
        self.database = "DALLSys"
        self.conn = None

    def connect(self):
        try:
            if self.conn and self.conn.is_connected():
                self.conn.ping(reconnect=True, attempts=3, delay=5)
                return True
            self.conn = mysql.connector.connect(
                host=self.host, user=self.user, password=self.password, database=self.database
            )
            return True
        except Exception as e:
            print(f"DB Connection Error: {e}")
            return False

    # ==========================
    # STAFF MANAGEMENT
    # ==========================
    def get_all_doctors_detailed(self):
        if not self.connect(): return []
        cursor = self.conn.cursor(dictionary=True)
        query = """
            SELECT s.staff_id, s.staff_code, 
                   CONCAT('DOC', LPAD(d.doctor_id, 3, '0')) as doctor_code,
                   s.first_name, s.middle_name, s.last_name, 
                   s.phone_number, s.email, s.status,
                   d.specialization, d.license_number
            FROM doctors d 
            JOIN staff s ON d.staff_id = s.staff_id
            ORDER BY s.staff_code
        """
        cursor.execute(query)
        return cursor.fetchall()

    def get_all_receptionists(self):
        if not self.connect(): return []
        cursor = self.conn.cursor(dictionary=True)
        query = """
            SELECT s.staff_id, s.staff_code, 
                   CONCAT('REC', LPAD(u.id, 3, '0')) as recep_code,
                   s.first_name, s.middle_name, s.last_name, 
                   s.email, s.phone_number, s.status, u.username
            FROM users u 
            JOIN staff s ON u.staff_id = s.staff_id
            WHERE u.role = 'receptionist' 
            ORDER BY s.staff_code
        """
        cursor.execute(query)
        return cursor.fetchall()

    def create_doctor_only(self, data):
        if not self.connect(): return False
        try:
            self.conn.start_transaction()
            cursor = self.conn.cursor()

            # Insert Staff with Middle Name
            q_staff = """
                INSERT INTO staff (first_name, middle_name, last_name, position, phone_number, email, status) 
                VALUES (%s, %s, %s, 'Doctor', %s, %s, 'Active')
            """
            vals = (data['firstname'], data.get('middlename', ''), data['lastname'], data['phone'], data['email'])
            cursor.execute(q_staff, vals)
            staff_id = cursor.lastrowid

            # Insert Doctor Details
            q_doc = "INSERT INTO doctors (staff_id, specialization, license_number) VALUES (%s, %s, %s)"
            cursor.execute(q_doc, (staff_id, data['specialization'], data['license']))

            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error creating doctor: {e}")
            self.conn.rollback()
            return False

    def create_receptionist_user(self, data):
        if not self.connect(): return False

        # === FIX: FORCE CLEAN STATE ===
        # If a previous transaction got stuck, this resets it.
        try:
            self.conn.rollback()
        except:
            pass

        try:
            self.conn.start_transaction()
            cursor = self.conn.cursor()

            # 1. Check if username exists
            cursor.execute("SELECT id FROM users WHERE username = %s", (data['username'],))
            if cursor.fetchone():
                print("Username already exists.")
                return False

            # 2. Insert Staff with Middle Name
            q_staff = """
                INSERT INTO staff (first_name, middle_name, last_name, position, phone_number, email, status) 
                VALUES (%s, %s, %s, 'Receptionist', %s, %s, 'Active')
            """
            vals = (data['firstname'], data.get('middlename', ''), data['lastname'], data['phone_number'],
                    data['email'])
            cursor.execute(q_staff, vals)
            staff_id = cursor.lastrowid

            # 3. Insert User
            q_user = "INSERT INTO users (staff_id, username, passwordd, role) VALUES (%s, %s, %s, 'receptionist')"
            cursor.execute(q_user, (staff_id, data['username'], data['password']))

            # 4. Insert into RECEPTIONISTS table (Crucial for the new table structure)
            q_rec = "INSERT INTO receptionists (staff_id, desk_number) VALUES (%s, 'Front Desk')"
            cursor.execute(q_rec, (staff_id,))

            self.conn.commit()
            return True

        except Exception as e:
            print(f"Error creating receptionist: {e}")
            if self.conn:
                try:
                    self.conn.rollback()
                except:
                    pass
            return False

    def toggle_staff_status(self, staff_id, new_status):
        if not self.connect(): return False
        try:
            cursor = self.conn.cursor()
            cursor.execute("UPDATE staff SET status = %s WHERE staff_id = %s", (new_status, staff_id))
            self.conn.commit()
            return True
        except:
            return False

    # ==========================
    # DASHBOARD STATS
    # ==========================
    def get_total_users(self):
        if not self.connect(): return 0
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) FROM staff")
        return c.fetchone()[0]

    def get_active_users(self):
        if not self.connect(): return 0
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) FROM staff WHERE status='Active'")
        return c.fetchone()[0]

    def get_total_appointments(self):
        if not self.connect(): return 0
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) FROM appointments")
        return c.fetchone()[0]

    def get_pending_appointments(self):
        if not self.connect(): return 0
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) FROM appointments WHERE status='pending'")
        return c.fetchone()[0]

    # ==========================
    # EXTRAS
    # ==========================
    def get_recent_activity(self):
        if not self.connect(): return []
        c = self.conn.cursor(dictionary=True)
        q = """
            SELECT a.timestamp, a.action, a.details, COALESCE(u.username, 'System') as username 
            FROM activity_log a LEFT JOIN users u ON a.user_id = u.id 
            ORDER BY a.timestamp DESC LIMIT 20
        """
        c.execute(q)
        return c.fetchall()

    def log_activity(self, user_id, action, details):
        if not self.connect(): return
        try:
            c = self.conn.cursor()
            c.execute("INSERT INTO activity_log (user_id, action, details, timestamp) VALUES (%s, %s, %s, NOW())",
                      (user_id, action, details))
            self.conn.commit()
        except:
            pass

        # ... inside AdminModel class ...

    def get_all_appointments(self):
        if not self.connect(): return []
        c = self.conn.cursor(dictionary=True)

        # FIXED TYPO: 'appointment_code' instead of 'appo2intment_code'
        q = """
            SELECT a.*, a.appointment_code, a.created_at,
                   CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                   p.phone_number, 
                   p.age, 
                   p.gender,
                   CONCAT(s.first_name, ' ', s.last_name) as doctor_name, 
                   COALESCE(at.type_name, 'General') as type_name
            FROM appointments a 
            LEFT JOIN patients p ON a.patient_id = p.patient_id
            LEFT JOIN doctors d ON a.doctor_id = d.doctor_id
            LEFT JOIN staff s ON d.staff_id = s.staff_id
            LEFT JOIN appointment_types at ON a.appointment_type_id = at.type_id
            ORDER BY a.appointment_date DESC, a.start_time DESC
        """
        c.execute(q)
        return c.fetchall()

    def get_distinct_years(self):
        """Fetches all unique years from appointments to populate the filter"""
        if not self.connect(): return []
        cursor = self.conn.cursor()
        query = "SELECT DISTINCT YEAR(appointment_date) FROM appointments ORDER BY YEAR(appointment_date) DESC"
        cursor.execute(query)
        # Returns a list of strings like ['2025', '2024']
        years = [str(row[0]) for row in cursor.fetchall()]
        return years
    # --- CHART DATA METHODS ---
    def get_appointments_by_doctor_stats(self, year):
        if not self.connect(): return []
        c = self.conn.cursor(dictionary=True)
        # Using LEFT JOIN ensures doctors with 0 appointments still show up if we want,
        # but here we filter the count by year.
        q = """
            SELECT CONCAT(s.first_name, ' ', s.last_name) as doctor_name, 
                   COUNT(CASE WHEN YEAR(a.appointment_date) = %s THEN 1 END) as count
            FROM doctors d 
            JOIN staff s ON d.staff_id = s.staff_id
            LEFT JOIN appointments a ON d.doctor_id = a.doctor_id
            GROUP BY d.doctor_id 
            ORDER BY count DESC 
            LIMIT 5
        """
        c.execute(q, (year,))
        return c.fetchall()

    def get_monthly_appointments_stats(self, year):
        if not self.connect(): return []
        c = self.conn.cursor(dictionary=True)
        q = """
            SELECT MONTH(appointment_date) as month_num, COUNT(*) as count 
            FROM appointments 
            WHERE YEAR(appointment_date) = %s 
            GROUP BY month_num ORDER BY month_num
        """
        c.execute(q, (year,))
        return c.fetchall()

    def get_status_statistics_bar(self, year):
        if not self.connect(): return []
        c = self.conn.cursor(dictionary=True)
        q = "SELECT status, COUNT(*) as count FROM appointments WHERE YEAR(appointment_date) = %s GROUP BY status"
        c.execute(q, (year,))
        return c.fetchall()

    def get_all_appointments_by_year(self, year):
        if not self.connect(): return []
        c = self.conn.cursor(dictionary=True)
        q = """
            SELECT a.*, a.appointment_code, 
                   CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                   CONCAT(s.first_name, ' ', s.last_name) as doctor_name, 
                   COALESCE(at.type_name, 'General') as type_name
            FROM appointments a 
            LEFT JOIN patients p ON a.patient_id = p.patient_id
            LEFT JOIN doctors d ON a.doctor_id = d.doctor_id
            LEFT JOIN staff s ON d.staff_id = s.staff_id
            LEFT JOIN appointment_types at ON a.appointment_type_id = at.type_id
            WHERE YEAR(a.appointment_date) = %s
            ORDER BY a.appointment_date DESC, a.start_time DESC
        """
        c.execute(q, (year,))
        return c.fetchall()