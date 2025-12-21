import mysql.connector
from datetime import datetime
import calendar
import random
import hashlib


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
    # SECURITY & UTILITIES
    # ==========================
    def hash_password(self, password):
        """Generates a secure SHA-256 hash for password storage."""
        return hashlib.sha256(password.encode()).hexdigest()

    def generate_staff_code(self):
        """Generates a random unique staff code STF-XXXXX to ensure 100% uniqueness."""
        if not self.connect(): return "STF-ERROR"
        try:
            while True:
                code = f"STF-{random.randint(10000, 99999)}"
                cursor = self.conn.cursor()
                cursor.execute("SELECT staff_id FROM staff WHERE staff_code = %s", (code,))
                if not cursor.fetchone():
                    cursor.close()
                    return code
        except Exception as e:
            print(f"Error generating code: {e}")
            return "STF-RETRY"

    # ==========================
    # STAFF MANAGEMENT
    # ==========================
    def get_all_doctors_detailed(self):
        if not self.connect(): return []
        try:
            cursor = self.conn.cursor(dictionary=True)
            query = """
                SELECT s.staff_id, s.staff_code, 
                       CONCAT('DOC', LPAD(d.doctor_id, 3, '0')) as doctor_code,
                       s.first_name, s.middle_name, s.last_name, 
                       s.phone_number, s.email, s.status, s.created_at,
                       d.specialization, d.license_number
                FROM doctors d 
                JOIN staff s ON d.staff_id = s.staff_id
                ORDER BY s.staff_code
            """
            cursor.execute(query)
            result = cursor.fetchall()
            cursor.close()
            return result
        except Exception as e:
            print(f"Error fetching doctors: {e}")
            return []

    def get_all_receptionists(self):
        if not self.connect(): return []
        try:
            cursor = self.conn.cursor(dictionary=True)
            query = """
                SELECT s.staff_id, s.staff_code, 
                       CONCAT('REC', LPAD(u.id, 3, '0')) as recep_code,
                       s.first_name, s.middle_name, s.last_name, 
                       s.email, s.phone_number, s.status, s.created_at, u.username
                FROM users u 
                JOIN staff s ON u.staff_id = s.staff_id
                WHERE u.role = 'receptionist' 
                ORDER BY s.staff_code
            """
            cursor.execute(query)
            result = cursor.fetchall()
            cursor.close()
            return result
        except Exception as e:
            print(f"Error fetching receptionists: {e}")
            return []

    def create_doctor_only(self, data):
        if not self.connect(): return False

        # CLEAR STUCK TRANSACTIONS
        try:
            self.conn.rollback()
        except:
            pass

        try:
            self.conn.start_transaction()
            cursor = self.conn.cursor()

            staff_code = self.generate_staff_code()

            q_staff = """
                INSERT INTO staff (staff_code, first_name, middle_name, last_name, position, phone_number, email, status) 
                VALUES (%s, %s, %s, %s, 'Doctor', %s, %s, 'Active')
            """
            vals = (staff_code, data['firstname'], data.get('middlename', ''), data['lastname'], data['phone'],
                    data['email'])
            cursor.execute(q_staff, vals)
            staff_id = cursor.lastrowid

            q_doc = "INSERT INTO doctors (staff_id, specialization, license_number) VALUES (%s, %s, %s)"
            cursor.execute(q_doc, (staff_id, data['specialization'], data['license']))

            self.conn.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Error creating doctor: {e}")
            if self.conn: self.conn.rollback()
            return False

    def create_receptionist_user(self, data):
        if not self.connect(): return False

        # CLEAR STUCK TRANSACTIONS
        try:
            self.conn.rollback()
        except:
            pass

        try:
            self.conn.start_transaction()
            cursor = self.conn.cursor()

            # Check if username exists
            cursor.execute("SELECT id FROM users WHERE username = %s", (data['username'],))
            if cursor.fetchone():
                return False

            staff_code = self.generate_staff_code()

            # Insert Staff
            q_staff = """
                INSERT INTO staff (staff_code, first_name, middle_name, last_name, position, phone_number, email, status) 
                VALUES (%s, %s, %s, %s, 'Receptionist', %s, %s, 'Active')
            """
            vals = (staff_code, data['firstname'], data.get('middlename', ''), data['lastname'], data['phone_number'],
                    data['email'])
            cursor.execute(q_staff, vals)
            staff_id = cursor.lastrowid

            # HASH THE PASSWORD BEFORE INSERTING
            hashed_pw = self.hash_password(data.get('password', '123'))

            # Insert User with Hashed Password
            q_user = "INSERT INTO users (staff_id, username, passwordd, role) VALUES (%s, %s, %s, 'receptionist')"
            cursor.execute(q_user, (staff_id, data['username'], hashed_pw))

            # Insert into RECEPTIONISTS table
            q_rec = "INSERT INTO receptionists (staff_id, desk_number) VALUES (%s, 'Front Desk')"
            cursor.execute(q_rec, (staff_id,))

            self.conn.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Error creating receptionist: {e}")
            if self.conn: self.conn.rollback()
            return False

    def toggle_staff_status(self, staff_id, new_status):
        if not self.connect(): return False
        try:
            cursor = self.conn.cursor()
            cursor.execute("UPDATE staff SET status = %s WHERE staff_id = %s", (new_status, staff_id))
            self.conn.commit()
            cursor.close()
            return True
        except:
            return False

    # ==========================
    # DASHBOARD STATS
    # ==========================
    def get_total_users(self):
        if not self.connect(): return 0
        try:
            c = self.conn.cursor()
            c.execute("SELECT COUNT(*) FROM staff")
            res = c.fetchone()[0]
            c.close()
            return res
        except:
            return 0

    def get_active_users(self):
        if not self.connect(): return 0
        try:
            c = self.conn.cursor()
            c.execute("SELECT COUNT(*) FROM staff WHERE status='Active'")
            res = c.fetchone()[0]
            c.close()
            return res
        except:
            return 0

    def get_total_appointments(self):
        if not self.connect(): return 0
        try:
            c = self.conn.cursor()
            c.execute("SELECT COUNT(*) FROM appointments")
            res = c.fetchone()[0]
            c.close()
            return res
        except:
            return 0

    def get_pending_appointments(self):
        if not self.connect(): return 0
        try:
            c = self.conn.cursor()
            c.execute("SELECT COUNT(*) FROM appointments WHERE status='pending'")
            res = c.fetchone()[0]
            c.close()
            return res
        except:
            return 0

    # ==========================
    # EXTRAS & ANALYTICS
    # ==========================
    def get_recent_activity(self):
        if not self.connect(): return []
        try:
            c = self.conn.cursor(dictionary=True)
            q = """
                SELECT a.timestamp, a.action, a.details, COALESCE(u.username, 'System') as username 
                FROM activity_log a LEFT JOIN users u ON a.user_id = u.id 
                ORDER BY a.timestamp DESC LIMIT 20
            """
            c.execute(q)
            res = c.fetchall()
            c.close()
            return res
        except:
            return []

    def log_activity(self, user_id, action, details):
        if not self.connect(): return
        try:
            c = self.conn.cursor()
            c.execute("INSERT INTO activity_log (user_id, action, details, timestamp) VALUES (%s, %s, %s, NOW())",
                      (user_id, action, details))
            self.conn.commit()
            c.close()
        except:
            pass

    def get_all_appointments(self):
        if not self.connect(): return []
        try:
            c = self.conn.cursor(dictionary=True)
            q = """
                SELECT a.*, a.appointment_code, a.created_at,
                       CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                       p.phone_number, p.age, p.gender,
                       CONCAT(s.first_name, ' ', s.last_name) as doctor_name, 
                       
                       -- NEW FIELD: Receptionist Name
                       COALESCE(CONCAT(s_rec.first_name, ' ', s_rec.last_name), 'System/Self') as receptionist_name,
                       
                       COALESCE(at.type_name, 'General') as type_name
                FROM appointments a 
                LEFT JOIN patients p ON a.patient_id = p.patient_id
                LEFT JOIN doctors d ON a.doctor_id = d.doctor_id
                LEFT JOIN staff s ON d.staff_id = s.staff_id
                
                -- NEW JOINS
                LEFT JOIN users u_rec ON a.receptionist_id = u_rec.id
                LEFT JOIN staff s_rec ON u_rec.staff_id = s_rec.staff_id
                
                LEFT JOIN appointment_types at ON a.appointment_type_id = at.type_id
                ORDER BY a.appointment_date DESC, a.start_time DESC
            """
            c.execute(q)
            res = c.fetchall()
            c.close()
            return res
        except:
            return []

    def get_distinct_years(self):
        if not self.connect(): return []
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "SELECT DISTINCT YEAR(appointment_date) FROM appointments ORDER BY YEAR(appointment_date) DESC")
            years = [str(row[0]) for row in cursor.fetchall()]
            cursor.close()
            return years
        except:
            return []

    def get_busiest_month_of_year(self, year):
        if not self.connect(): return None
        try:
            c = self.conn.cursor(dictionary=True)
            q = """
                SELECT MONTH(appointment_date) as month_num, COUNT(*) as count 
                FROM appointments WHERE YEAR(appointment_date) = %s 
                GROUP BY month_num ORDER BY count DESC LIMIT 1
            """
            c.execute(q, (year,))
            result = c.fetchone()
            c.close()
            if result:
                return {'month_name': calendar.month_name[result['month_num']], 'count': result['count']}
            return None
        except:
            return None

    def get_appointments_by_doctor_stats(self, year):
        if not self.connect(): return []
        try:
            c = self.conn.cursor(dictionary=True)
            q = """
                SELECT CONCAT(s.first_name, ' ', s.last_name) as doctor_name, 
                       COUNT(CASE WHEN YEAR(a.appointment_date) = %s THEN 1 END) as count
                FROM doctors d 
                JOIN staff s ON d.staff_id = s.staff_id
                LEFT JOIN appointments a ON d.doctor_id = a.doctor_id
                GROUP BY d.doctor_id ORDER BY count DESC LIMIT 5
            """
            c.execute(q, (year,))
            res = c.fetchall()
            c.close()
            return res
        except:
            return []

    def get_monthly_appointments_stats(self, year):
        if not self.connect(): return []
        try:
            c = self.conn.cursor(dictionary=True)
            q = "SELECT MONTH(appointment_date) as month_num, COUNT(*) as count FROM appointments WHERE YEAR(appointment_date) = %s GROUP BY month_num"
            c.execute(q, (year,))
            res = c.fetchall()
            c.close()
            return res
        except:
            return []

    def get_status_statistics_bar(self, year):
        if not self.connect(): return []
        try:
            c = self.conn.cursor(dictionary=True)
            q = "SELECT status, COUNT(*) as count FROM appointments WHERE YEAR(appointment_date) = %s GROUP BY status"
            c.execute(q, (year,))
            res = c.fetchall()
            c.close()
            return res
        except:
            return []

    def get_all_appointments_by_year(self, year):
        if not self.connect(): return []
        try:
            c = self.conn.cursor(dictionary=True)
            q = """
                SELECT a.*, 
                       CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                       CONCAT(s.first_name, ' ', s.last_name) as doctor_name, 

                       -- NEW FIELD: Receptionist Name (Fix for PDF)
                       COALESCE(CONCAT(s_rec.first_name, ' ', s_rec.last_name), 'System/Self') as receptionist_name,

                       COALESCE(at.type_name, 'General') as type_name
                FROM appointments a 
                LEFT JOIN patients p ON a.patient_id = p.patient_id
                LEFT JOIN doctors d ON a.doctor_id = d.doctor_id
                LEFT JOIN staff s ON d.staff_id = s.staff_id

                -- NEW JOINS ADDED HERE
                LEFT JOIN users u_rec ON a.receptionist_id = u_rec.id
                LEFT JOIN staff s_rec ON u_rec.staff_id = s_rec.staff_id

                LEFT JOIN appointment_types at ON a.appointment_type_id = at.type_id
                WHERE YEAR(a.appointment_date) = %s
                ORDER BY a.appointment_date DESC
            """
            c.execute(q, (year,))
            res = c.fetchall()
            c.close()
            return res
        except:
            return []


    def search_appointments(self, search_text):
            if not self.connect(): return []
            try:
                cursor = self.conn.cursor(dictionary=True)
                pattern = f"%{search_text}%"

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
                    WHERE (a.appointment_code LIKE %s 
                       OR CONCAT(p.first_name, ' ', p.last_name) LIKE %s
                       OR CONCAT(s.first_name, ' ', s.last_name) LIKE %s)
                    ORDER BY a.appointment_date DESC
                """
                cursor.execute(q, (pattern, pattern, pattern))
                return cursor.fetchall()
            except:
                return []