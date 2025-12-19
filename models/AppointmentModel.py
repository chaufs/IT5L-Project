import mysql.connector
from datetime import datetime
import random  # <--- Added for code generation


class AppointmentModel:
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
            self.conn = mysql.connector.connect(host=self.host, user=self.user, password=self.password,
                                                database=self.database)
            return True
        except:
            return False

    # --- NEW HELPER METHODS ---
    def generate_patient_code(self):
        """Generates PAT-XXXXX"""
        try:
            while True:
                code = f"PAT{random.randint(10000, 99999)}"
                cursor = self.conn.cursor()
                cursor.execute("SELECT patient_id FROM patients WHERE patient_code = %s", (code,))
                if not cursor.fetchone():
                    return code
        except:
            return "PAT-ERROR"

    def generate_appointment_code(self):
        """Generates APT-XXXXX"""
        try:
            while True:
                code = f"APT{random.randint(10000, 99999)}"
                cursor = self.conn.cursor()
                cursor.execute("SELECT appointment_id FROM appointments WHERE appointment_code = %s", (code,))
                if not cursor.fetchone():
                    return code
        except:
            return "APT-ERROR"

    # ---------------------------

    def get_doctors_list(self):
        if not self.connect(): return []
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT d.doctor_id, s.first_name, s.last_name, d.specialization FROM doctors d JOIN staff s ON d.staff_id = s.staff_id WHERE s.status = 'Active' ORDER BY s.last_name")
        return cursor.fetchall()

    def get_appointment_types(self):
        if not self.connect(): return []
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute("SELECT type_id, type_name FROM appointment_types")
        return cursor.fetchall()

    def get_time_slots(self):
        if not self.connect(): return []
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute("SELECT slot_id, slot_name, start_time, end_time FROM time_slots ORDER BY start_time")
        return cursor.fetchall()

    def get_booked_time_slots(self, doctor_id, appointment_date):
        if not self.connect(): return []
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT time_slot_id FROM appointments WHERE doctor_id = %s AND appointment_date = %s AND status NOT IN ('cancelled', 'no_show', 'rejected')",
            (doctor_id, appointment_date))
        return cursor.fetchall()

    def create_patient(self, data):
        if not self.connect(): return None
        try:
            # Clean up previous transactions to avoid "Transaction in progress" error
            try:
                self.conn.rollback()
            except:
                pass

            self.conn.start_transaction()
            cursor = self.conn.cursor()

            # Generate Code
            patient_code = self.generate_patient_code()

            # Updated Query with patient_code
            q = "INSERT INTO patients (patient_code, first_name, middle_name, last_name, birthdate, age, gender, phone_number, email, address, created_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())"
            v = (patient_code, data['first_name'], data['middle_name'], data['last_name'], data['birthdate'],
                 data['age'],
                 data['gender'], data['phone_number'], data['email'], data['address'])
            cursor.execute(q, v)

            self.conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Create Patient Error: {e}")
            if self.conn: self.conn.rollback()
            return None

    def create_appointment(self, data):
        if not self.connect(): return None
        try:
            # Clean up previous transactions
            try:
                self.conn.rollback()
            except:
                pass

            self.conn.start_transaction()
            cursor = self.conn.cursor()

            # Generate Code
            appt_code = self.generate_appointment_code()

            # Updated Query with appointment_code
            q = """
                INSERT INTO appointments 
                (appointment_code, patient_id, doctor_id, receptionist_id, appointment_date, time_slot_id, start_time, end_time, appointment_type_id, concern, status) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'pending')
            """
            v = (appt_code, data['patient_id'], data['doctor_id'], data.get('receptionist_id'),data['appointment_date'], data['time_slot_id'],
                 data['start_time'], data['end_time'], data['appointment_type_id'], data['concern'])
            cursor.execute(q, v)

            self.conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Create Appointment Error: {e}")
            if self.conn: self.conn.rollback()
            return None

    def check_patient_exists(self, first, last, phone):
        if not self.connect(): return None
        cursor = self.conn.cursor()
        cursor.execute("SELECT patient_id FROM patients WHERE first_name=%s AND last_name=%s AND phone_number=%s",
                       (first, last, phone))
        res = cursor.fetchone()
        return res[0] if res else None

    def fetch_appointments_by_query(self, where="", params=None):
        if not self.connect(): return []
        cursor = self.conn.cursor(dictionary=True)
        q = f"""
            SELECT a.appointment_id, a.appointment_code, a.appointment_date, a.created_at, COALESCE(ts.slot_name, 'No Slot') as time_slot, a.start_time, a.end_time, a.status,
            COALESCE(CONCAT(p.first_name, ' ', p.last_name), 'Unknown') as patient_name, p.patient_code, p.age, p.gender, p.phone_number,
            COALESCE(CONCAT(s.first_name, ' ', s.last_name), 'Unassigned') as doctor_name, COALESCE(at.type_name, 'General') as type_name
            FROM appointments a 
            LEFT JOIN patients p ON a.patient_id = p.patient_id 
            LEFT JOIN doctors d ON a.doctor_id = d.doctor_id 
            LEFT JOIN staff s ON d.staff_id = s.staff_id
            LEFT JOIN time_slots ts ON a.time_slot_id = ts.slot_id 
            LEFT JOIN appointment_types at ON a.appointment_type_id = at.type_id
            {where} ORDER BY a.appointment_date DESC, a.start_time ASC
        """
        cursor.execute(q, params or ())
        return cursor.fetchall()

    def get_all_appointments(self):
        return self.fetch_appointments_by_query()

    def get_filtered_appointments(self, status):
        return self.fetch_appointments_by_query("WHERE a.status = %s", (status,))

    def get_today_appointments(self):
        return self.fetch_appointments_by_query("WHERE a.appointment_date = CURDATE()")

    def get_appointment_stats(self):
        if not self.connect(): return {}
        c = self.conn.cursor()
        stats = {}
        c.execute("SELECT COUNT(*) FROM appointments")
        stats['total_appointments'] = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM appointments WHERE status='pending'")
        stats['pending_appointments'] = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM appointments WHERE appointment_date=CURDATE()")
        stats['today_appointments'] = c.fetchone()[0]
        return stats

    def mark_expired_appointments_as_noshow(self):
        if not self.connect(): return
        c = self.conn.cursor()
        c.execute(
            "UPDATE appointments SET status='no_show' WHERE status='pending' AND CONCAT(appointment_date, ' ', end_time) < NOW()")
        self.conn.commit()

    def mark_appointment_completed(self, id):
        if not self.connect(): return False
        c = self.conn.cursor()
        c.execute("UPDATE appointments SET status='completed' WHERE appointment_id=%s", (id,))
        self.conn.commit()
        return True

    def cancel_appointment(self, id, reason):
        if not self.connect(): return False
        c = self.conn.cursor()
        c.execute(
            "UPDATE appointments SET status='cancelled', concern=CONCAT(concern, ' [Cancelled: ', %s, ']') WHERE appointment_id=%s",
            (reason, id))
        self.conn.commit()
        return True

    def get_appointment_details(self, id):
        res = self.fetch_appointments_by_query("WHERE a.appointment_id=%s", (id,))
        return res[0] if res else None
