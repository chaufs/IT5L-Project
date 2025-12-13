import mysql.connector
from datetime import datetime


class AppointmentModel:
    def __init__(self):
        self.host = "localhost"
        self.user = "root"
        self.password = ""
        self.database = "DALLSys"

        self.conn = None
        self.cursor = None
        self.connected = False

    def connect(self):
        """Establish database connection"""
        try:
            if self.conn and self.conn.is_connected():
                return True

            self.conn = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            self.cursor = self.conn.cursor()
            self.connected = True
            print("Database connected successfully")
            return True

        except mysql.connector.Error as e:
            print("DB CONNECTION ERROR:", e)
            self.connected = False
            return False

    def create_patient(self, patient_data):
        """
        Insert patient information into patients table
        Returns patient_id if successful, None if failed
        """
        if not self.connect():
            print("Failed to connect to database")
            return None

        try:
            query = """
                INSERT INTO patients 
                (first_name, middle_name, last_name, birthdate, age, gender, 
                 phone_number, email, address, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
            """

            values = (
                patient_data['first_name'],
                patient_data['middle_name'],
                patient_data['last_name'],
                patient_data['birthdate'],
                patient_data['age'],
                patient_data['gender'],
                patient_data['phone_number'],
                patient_data['email'],
                patient_data['address']
            )

            self.cursor.execute(query, values)
            self.conn.commit()

            patient_id = self.cursor.lastrowid
            print(f"Patient created successfully with ID: {patient_id}")
            return patient_id

        except mysql.connector.Error as e:
            print("ERROR creating patient:", e)
            self.conn.rollback()
            return None

    def create_appointment(self, appointment_data):
        """
        Insert appointment into appointments table
        Status is automatically set to 'pending'
        Returns appointment_id if successful, None if failed
        """
        if not self.connect():
            print("Failed to connect to database")
            return None

        try:
            query = """
                INSERT INTO appointments 
                (patient_id, doctor_id, appointment_date, start_time, end_time, 
                 appointment_type_id, concern, status, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'pending', NOW())
            """

            values = (
                appointment_data['patient_id'],
                appointment_data['doctor_id'],
                appointment_data['appointment_date'],
                appointment_data['start_time'],
                appointment_data['end_time'],
                appointment_data['appointment_type_id'],
                appointment_data['concern']
            )

            print(f"DEBUG - Attempting to insert appointment with values: {values}")

            self.cursor.execute(query, values)
            self.conn.commit()

            appointment_id = self.cursor.lastrowid
            print(f"Appointment created successfully with ID: {appointment_id}")
            return appointment_id

        except mysql.connector.Error as e:
            print(f"ERROR creating appointment: {e}")
            print(f"Error Code: {e.errno}")
            print(f"SQL State: {e.sqlstate}")
            print(f"Error Message: {e.msg}")
            self.conn.rollback()
            return None
        except Exception as e:
            print(f"UNEXPECTED ERROR creating appointment: {e}")
            import traceback
            traceback.print_exc()
            self.conn.rollback()
            return None

    def check_patient_exists(self, first_name, last_name, phone_number):
        """
        Check if patient already exists based on name and phone
        Returns patient_id if found, None otherwise
        """
        if not self.connect():
            return None

        try:
            query = """
                SELECT patient_id FROM patients 
                WHERE first_name = %s AND last_name = %s AND phone_number = %s
            """

            self.cursor.execute(query, (first_name, last_name, phone_number))
            result = self.cursor.fetchone()

            if result:
                return result[0]
            return None

        except mysql.connector.Error as e:
            print("ERROR checking patient:", e)
            return None

    def get_doctors_list(self):
        """
        Retrieve list of all doctors from the database with their specialization
        Returns list of tuples (doctor_id, full_name, specialization)
        """
        if not self.connect():
            return []

        try:
            query = """
                SELECT u.id, 
                       CONCAT(ui.first_name, ' ', ui.last_name) as full_name,
                       d.specialization
                FROM users u
                JOIN user_info ui ON u.id = ui.user_id
                LEFT JOIN doctors d ON u.id = d.user_id
                WHERE u.role = 'doctor'
                ORDER BY ui.last_name
            """

            self.cursor.execute(query)
            doctors = self.cursor.fetchall()

            print(f"Retrieved {len(doctors)} doctors from database")
            return doctors

        except mysql.connector.Error as e:
            print("ERROR retrieving doctors:", e)
            return []

    def get_appointment_types(self):
        """
        Retrieve list of active appointment types
        Returns list of tuples (type_id, type_name, description, estimated_duration)
        """
        if not self.connect():
            return []

        try:
            query = """
                SELECT type_id, type_name, description, estimated_duration
                FROM appointment_types
                WHERE is_active = TRUE
                ORDER BY type_name
            """

            self.cursor.execute(query)
            types = self.cursor.fetchall()

            print(f"Retrieved {len(types)} appointment types from database")
            return types

        except mysql.connector.Error as e:
            print("ERROR retrieving appointment types:", e)
            return []

    def get_appointment_stats(self):
        """
        Get statistics for dashboard
        Returns dict with counts
        """
        if not self.connect():
            return {
                'total_appointments': 0,
                'pending_appointments': 0,
                'today_appointments': 0
            }

        try:
            stats = {}

            # Total appointments
            self.cursor.execute("SELECT COUNT(*) FROM appointments")
            stats['total_appointments'] = self.cursor.fetchone()[0]

            # Pending appointments
            self.cursor.execute("SELECT COUNT(*) FROM appointments WHERE status = 'pending'")
            stats['pending_appointments'] = self.cursor.fetchone()[0]

            # Today's appointments
            today = datetime.now().strftime('%Y-%m-%d')
            self.cursor.execute(
                "SELECT COUNT(*) FROM appointments WHERE appointment_date = %s",
                (today,)
            )
            stats['today_appointments'] = self.cursor.fetchone()[0]

            return stats

        except mysql.connector.Error as e:
            print("ERROR getting stats:", e)
            return {
                'total_appointments': 0,
                'pending_appointments': 0,
                'today_appointments': 0
            }

    def get_recent_appointments(self, limit=10):
        """
        Get recent appointments for dashboard activity
        Returns list of appointment dictionaries
        """
        if not self.connect():
            return []

        try:
            query = """
                SELECT 
                    a.appointment_id,
                    a.appointment_code,
                    a.appointment_date,
                    a.start_time,
                    a.status,
                    a.created_at,
                    CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                    CONCAT(ui.first_name, ' ', ui.last_name) as doctor_name,
                    at.type_name
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                JOIN users u ON a.doctor_id = u.id
                JOIN user_info ui ON u.id = ui.user_id
                LEFT JOIN appointment_types at ON a.appointment_type_id = at.type_id
                ORDER BY a.created_at DESC
                LIMIT %s
            """

            self.cursor.execute(query, (limit,))
            results = self.cursor.fetchall()

            appointments = []
            for row in results:
                appointment = {
                    'appointment_id': row[0],
                    'appointment_code': row[1],
                    'appointment_date': row[2],
                    'start_time': str(row[3]),
                    'status': row[4],
                    'created_at': row[5],
                    'patient_name': row[6],
                    'doctor_name': row[7],
                    'type_name': row[8]
                }
                appointments.append(appointment)

            return appointments

        except mysql.connector.Error as e:
            print("ERROR retrieving recent appointments:", e)
            return []

    def check_appointment_conflict(self, doctor_id, appointment_date, start_time, end_time):
        """
        Check if there's a conflicting appointment for the doctor at the given time
        Returns conflict details if found, None otherwise
        """
        if not self.connect():
            return None

        try:
            query = """
                SELECT 
                    a.appointment_id,
                    a.start_time,
                    a.end_time,
                    CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                    at.type_name
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                JOIN appointment_types at ON a.appointment_type_id = at.type_id
                WHERE a.doctor_id = %s 
                AND a.appointment_date = %s
                AND a.status NOT IN ('cancelled', 'rejected')
                AND (
                    (a.start_time < %s AND a.end_time > %s) OR
                    (a.start_time < %s AND a.end_time > %s) OR
                    (a.start_time >= %s AND a.end_time <= %s)
                )
                LIMIT 1
            """

            self.cursor.execute(query, (
                doctor_id, appointment_date,
                end_time, start_time,  # New appointment overlaps existing start
                end_time, end_time,  # New appointment overlaps existing end
                start_time, end_time  # New appointment is within existing
            ))

            result = self.cursor.fetchone()

            if result:
                conflict = {
                    'appointment_id': result[0],
                    'start_time': str(result[1]),
                    'end_time': str(result[2]),
                    'patient_name': result[3],
                    'type_name': result[4]
                }
                print(f"Conflict found: {conflict}")
                return conflict

            return None

        except mysql.connector.Error as e:
            print("ERROR checking appointment conflict:", e)
            return None

    def close(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.conn and self.conn.is_connected():
            self.conn.close()
            print("Database connection closed")