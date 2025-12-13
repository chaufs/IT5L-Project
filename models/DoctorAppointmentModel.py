import mysql.connector
from datetime import datetime


class DoctorAppointmentModel:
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

    def get_pending_appointments(self, doctor_id):
        """
        Get all pending appointments for a specific doctor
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
                    a.end_time,
                    a.concern,
                    a.created_at,
                    p.patient_id,
                    p.patient_code,
                    CONCAT(p.first_name, ' ', 
                           IFNULL(CONCAT(p.middle_name, ' '), ''), 
                           p.last_name) as patient_name,
                    p.age,
                    p.gender,
                    p.phone_number,
                    p.email,
                    p.address,
                    at.type_name,
                    at.estimated_duration
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                JOIN appointment_types at ON a.appointment_type_id = at.type_id
                WHERE a.doctor_id = %s 
                AND a.status = 'pending'
                ORDER BY a.appointment_date ASC, a.start_time ASC
            """

            self.cursor.execute(query, (doctor_id,))
            results = self.cursor.fetchall()

            appointments = []
            for row in results:
                appointment = {
                    'appointment_id': row[0],
                    'appointment_code': row[1],
                    'appointment_date': row[2],
                    'start_time': str(row[3]),
                    'end_time': str(row[4]),
                    'concern': row[5],
                    'created_at': row[6],
                    'patient_id': row[7],
                    'patient_code': row[8],
                    'patient_name': row[9],
                    'age': row[10],
                    'gender': row[11],
                    'phone_number': row[12],
                    'email': row[13],
                    'address': row[14],
                    'appointment_type': row[15],
                    'estimated_duration': row[16]
                }
                appointments.append(appointment)

            print(f"Retrieved {len(appointments)} pending appointments")
            return appointments

        except mysql.connector.Error as e:
            print("ERROR retrieving pending appointments:", e)
            return []

    def get_all_appointments(self, doctor_id, status=None):
        """
        Get all appointments for a specific doctor
        If status is provided, filter by that status
        """
        if not self.connect():
            return []

        try:
            if status:
                query = """
                    SELECT 
                        a.appointment_id,
                        a.appointment_code,
                        a.appointment_date,
                        a.start_time,
                        a.end_time,
                        a.concern,
                        a.status,
                        a.remarks,
                        a.created_at,
                        p.patient_code,
                        CONCAT(p.first_name, ' ', 
                               IFNULL(CONCAT(p.middle_name, ' '), ''), 
                               p.last_name) as patient_name,
                        p.age,
                        p.gender,
                        p.phone_number,
                        at.type_name
                    FROM appointments a
                    JOIN patients p ON a.patient_id = p.patient_id
                    JOIN appointment_types at ON a.appointment_type_id = at.type_id
                    WHERE a.doctor_id = %s AND a.status = %s
                    ORDER BY a.appointment_date DESC, a.start_time DESC
                """
                self.cursor.execute(query, (doctor_id, status))
            else:
                query = """
                    SELECT 
                        a.appointment_id,
                        a.appointment_code,
                        a.appointment_date,
                        a.start_time,
                        a.end_time,
                        a.concern,
                        a.status,
                        a.remarks,
                        a.created_at,
                        p.patient_code,
                        CONCAT(p.first_name, ' ', 
                               IFNULL(CONCAT(p.middle_name, ' '), ''), 
                               p.last_name) as patient_name,
                        p.age,
                        p.gender,
                        p.phone_number,
                        at.type_name
                    FROM appointments a
                    JOIN patients p ON a.patient_id = p.patient_id
                    JOIN appointment_types at ON a.appointment_type_id = at.type_id
                    WHERE a.doctor_id = %s
                    ORDER BY a.appointment_date DESC, a.start_time DESC
                """
                self.cursor.execute(query, (doctor_id,))

            results = self.cursor.fetchall()

            appointments = []
            for row in results:
                appointment = {
                    'appointment_id': row[0],
                    'appointment_code': row[1],
                    'appointment_date': row[2],
                    'start_time': str(row[3]),
                    'end_time': str(row[4]),
                    'concern': row[5],
                    'status': row[6],
                    'remarks': row[7],
                    'created_at': row[8],
                    'patient_code': row[9],
                    'patient_name': row[10],
                    'age': row[11],
                    'gender': row[12],
                    'phone_number': row[13],
                    'appointment_type': row[14]
                }
                appointments.append(appointment)

            return appointments

        except mysql.connector.Error as e:
            print("ERROR retrieving appointments:", e)
            return []

    def approve_appointment(self, appointment_id, remarks=None):
        """
        Approve an appointment
        Returns True if successful, False otherwise
        """
        if not self.connect():
            return False

        try:
            query = """
                UPDATE appointments 
                SET status = 'approved',
                    remarks = %s,
                    updated_at = NOW()
                WHERE appointment_id = %s
            """

            self.cursor.execute(query, (remarks, appointment_id))
            self.conn.commit()

            if self.cursor.rowcount > 0:
                print(f"Appointment {appointment_id} approved successfully")
                return True
            else:
                print(f"No appointment found with ID {appointment_id}")
                return False

        except mysql.connector.Error as e:
            print(f"ERROR approving appointment: {e}")
            self.conn.rollback()
            return False

    def reject_appointment(self, appointment_id, reason):
        """
        Reject an appointment with a reason
        Returns True if successful, False otherwise
        """
        if not self.connect():
            return False

        try:
            query = """
                UPDATE appointments 
                SET status = 'rejected',
                    remarks = %s,
                    updated_at = NOW()
                WHERE appointment_id = %s
            """

            self.cursor.execute(query, (reason, appointment_id))
            self.conn.commit()

            if self.cursor.rowcount > 0:
                print(f"Appointment {appointment_id} rejected successfully")
                return True
            else:
                print(f"No appointment found with ID {appointment_id}")
                return False

        except mysql.connector.Error as e:
            print(f"ERROR rejecting appointment: {e}")
            self.conn.rollback()
            return False

    def get_appointment_details(self, appointment_id):
        """
        Get full details of a specific appointment
        Returns appointment dictionary or None
        """
        if not self.connect():
            return None

        try:
            query = """
                SELECT 
                    a.appointment_id,
                    a.appointment_code,
                    a.appointment_date,
                    a.start_time,
                    a.end_time,
                    a.concern,
                    a.status,
                    a.remarks,
                    a.created_at,
                    p.patient_id,
                    p.patient_code,
                    p.first_name,
                    p.middle_name,
                    p.last_name,
                    p.birthdate,
                    p.age,
                    p.gender,
                    p.phone_number,
                    p.email,
                    p.address,
                    at.type_name,
                    at.description,
                    at.estimated_duration
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                JOIN appointment_types at ON a.appointment_type_id = at.type_id
                WHERE a.appointment_id = %s
            """

            self.cursor.execute(query, (appointment_id,))
            row = self.cursor.fetchone()

            if row:
                appointment = {
                    'appointment_id': row[0],
                    'appointment_code': row[1],
                    'appointment_date': row[2],
                    'start_time': str(row[3]),
                    'end_time': str(row[4]),
                    'concern': row[5],
                    'status': row[6],
                    'remarks': row[7],
                    'created_at': row[8],
                    'patient_id': row[9],
                    'patient_code': row[10],
                    'patient_first_name': row[11],
                    'patient_middle_name': row[12],
                    'patient_last_name': row[13],
                    'patient_full_name': f"{row[11]} {row[12] or ''} {row[13]}".strip(),
                    'patient_birthdate': row[14],
                    'patient_age': row[15],
                    'patient_gender': row[16],
                    'patient_phone': row[17],
                    'patient_email': row[18],
                    'patient_address': row[19],
                    'appointment_type': row[20],
                    'appointment_type_description': row[21],
                    'estimated_duration': row[22]
                }
                return appointment
            else:
                return None

        except mysql.connector.Error as e:
            print("ERROR retrieving appointment details:", e)
            return None

    def get_appointment_statistics(self, doctor_id):
        """
        Get appointment statistics for doctor dashboard
        """
        if not self.connect():
            return {
                'pending': 0,
                'approved': 0,
                'rejected': 0,
                'today_appointments': 0
            }

        try:
            stats = {}

            # Pending appointments
            self.cursor.execute(
                "SELECT COUNT(*) FROM appointments WHERE doctor_id = %s AND status = 'pending'",
                (doctor_id,)
            )
            stats['pending'] = self.cursor.fetchone()[0]

            # Approved appointments
            self.cursor.execute(
                "SELECT COUNT(*) FROM appointments WHERE doctor_id = %s AND status = 'approved'",
                (doctor_id,)
            )
            stats['approved'] = self.cursor.fetchone()[0]

            # Rejected appointments
            self.cursor.execute(
                "SELECT COUNT(*) FROM appointments WHERE doctor_id = %s AND status = 'rejected'",
                (doctor_id,)
            )
            stats['rejected'] = self.cursor.fetchone()[0]

            # Today's approved appointments
            today = datetime.now().strftime('%Y-%m-%d')
            self.cursor.execute(
                """SELECT COUNT(*) FROM appointments 
                   WHERE doctor_id = %s 
                   AND appointment_date = %s 
                   AND status = 'approved'""",
                (doctor_id, today)
            )
            stats['today_appointments'] = self.cursor.fetchone()[0]

            return stats

        except mysql.connector.Error as e:
            print("ERROR getting statistics:", e)
            return {
                'pending': 0,
                'approved': 0,
                'rejected': 0,
                'today_appointments': 0
            }

    def close(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.conn and self.conn.is_connected():
            self.conn.close()
            print("Database connection closed")