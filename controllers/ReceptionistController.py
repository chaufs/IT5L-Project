from models.AppointmentModel import AppointmentModel
from PyQt6.QtWidgets import QMessageBox
from datetime import datetime


class ReceptionistController:
    def __init__(self, view):
        self.view = view
        self.model = AppointmentModel()
        self.setup_connections()

    def setup_connections(self):
        """Setup signal connections"""
        pass

    def load_doctors(self):
        """Load doctors from database and populate dropdown"""
        try:
            doctors = self.model.get_doctors_list()

            if not hasattr(self.view, 'input_doctor'):
                print("Warning: input_doctor not initialized yet")
                return

            if doctors:
                self.view.input_doctor.clear()
                self.view.input_doctor.addItem("Select Doctor", None)

                for doctor_id, doctor_name, specialization in doctors:
                    display_text = f"Dr. {doctor_name}"
                    if specialization:
                        display_text += f" - {specialization}"
                    self.view.input_doctor.addItem(display_text, doctor_id)

                print(f"Loaded {len(doctors)} doctors into dropdown")
            else:
                print("No doctors found in database")
                self.view.input_doctor.clear()
                self.view.input_doctor.addItem("No doctors available", None)
        except Exception as e:
            print(f"Error in load_doctors: {e}")
            import traceback
            traceback.print_exc()

    def load_appointment_types(self):
        """Load appointment types from database and populate dropdown"""
        try:
            types = self.model.get_appointment_types()

            if not hasattr(self.view, 'input_appt_type'):
                print("Warning: input_appt_type not initialized yet")
                return

            if types:
                self.view.input_appt_type.clear()
                self.view.input_appt_type.addItem("Select Type", None)

                for type_id, type_name, description, duration in types:
                    display_text = type_name
                    if duration:
                        display_text += f" ({duration} mins)"

                    type_data = {
                        'id': type_id,
                        'duration': duration if duration else 60
                    }
                    self.view.input_appt_type.addItem(display_text, type_data)

                print(f"Loaded {len(types)} appointment types into dropdown")
            else:
                print("No appointment types found in database")
        except Exception as e:
            print(f"Error in load_appointment_types: {e}")
            import traceback
            traceback.print_exc()

    @property
    def submit_appointment(self):
        """Handle appointment submission"""
        try:
            firstname = self.view.input_firstname.text().strip()
            middlename = self.view.input_middlename.text().strip()
            lastname = self.view.input_lastname.text().strip()
            age = self.view.input_age.text().strip()
            birthdate = self.view.input_birthdate.date().toString("yyyy-MM-dd")
            gender = self.view.input_gender.currentText()
            phone = self.view.input_phone.text().strip()
            email = self.view.input_email.text().strip()
            address = self.view.input_address.text().strip()

            appt_date = self.view.input_appt_date.date().toString("yyyy-MM-dd")
            start_time = self.view.input_appt_time_start.time().toString("HH:mm:ss")
            end_time = self.view.input_appt_time_end.time().toString("HH:mm:ss")

            doctor_id = self.view.input_doctor.currentData()
            doctor_name = self.view.input_doctor.currentText()

            appt_type_data = self.view.input_appt_type.currentData()
            if appt_type_data and isinstance(appt_type_data, dict):
                appt_type_id = appt_type_data.get('id')
            else:
                appt_type_id = None
            appt_type_name = self.view.input_appt_type.currentText()

            concern = self.view.input_concern.toPlainText().strip()

            if not self.validate_form(firstname, lastname, age, phone, address,
                                      gender, doctor_id, appt_type_id, concern,
                                      start_time, end_time):
                return False

            conflict = self.model.check_appointment_conflict(
                doctor_id, appt_date, start_time, end_time
            )

            if conflict:
                conflict_time = f"{conflict['start_time']} - {conflict['end_time']}"
                QMessageBox.warning(
                    self.view,
                    "Time Conflict",
                    f"This time slot is already booked!\n\n"
                    f"Doctor: {doctor_name}\n"
                    f"Date: {appt_date}\n"
                    f"Conflicting appointment: {conflict_time}\n"
                    f"Patient: {conflict['patient_name']}\n\n"
                    f"Please choose a different time slot."
                )
                return False

            existing_patient_id = self.model.check_patient_exists(
                firstname, lastname, phone
            )

            if existing_patient_id:
                print(f"Patient already exists with ID: {existing_patient_id}")
                patient_id = existing_patient_id
            else:
                patient_data = {
                    'first_name': firstname,
                    'middle_name': middlename if middlename else None,
                    'last_name': lastname,
                    'birthdate': birthdate,
                    'age': int(age),
                    'gender': gender,
                    'phone_number': phone,
                    'email': email if email else None,
                    'address': address
                }

                patient_id = self.model.create_patient(patient_data)

                if not patient_id:
                    QMessageBox.critical(
                        self.view,
                        "Database Error",
                        "Failed to create patient record. Please try again."
                    )
                    return False

            appointment_data = {
                'patient_id': patient_id,
                'doctor_id': doctor_id,
                'appointment_date': appt_date,
                'start_time': start_time,
                'end_time': end_time,
                'appointment_type_id': appt_type_id,
                'concern': concern
            }

            print(f"DEBUG - Submitting appointment data: {appointment_data}")

            appointment_id = self.model.create_appointment(appointment_data)

            if appointment_id:
                time_range = f"{self.view.input_appt_time_start.time().toString('hh:mm AP')} - {self.view.input_appt_time_end.time().toString('hh:mm AP')}"
                msg_box = QMessageBox(self.view)
                msg_box.setWindowTitle("Success")
                msg_box.setText(
                    f"Appointment created successfully!\n\n"
                    f"Appointment ID: {appointment_id}\n"
                    f"Patient: {firstname} {lastname}\n"
                    f"Doctor: {doctor_name}\n"
                    f"Type: {appt_type_name}\n"
                    f"Date: {self.view.input_appt_date.date().toString('MM/dd/yyyy')}\n"
                    f"Time: {time_range}\n"
                    f"Status: Pending"
                )
                msg_box.setStyleSheet("""
                       QMessageBox {
                           background-color: #ffffff;
                       }
                       QMessageBox QLabel {
                           color: #333333;
                           font-size: 13px;
                           min-width: 350px;
                       }
                       QPushButton {
                           background-color: #0d7377;
                           color: white;
                           border: none;
                           padding: 8px 20px;
                           border-radius: 4px;
                           min-width: 80px;
                       }
                       QPushButton:hover {
                           background-color: #14a085;
                       }
                   """)

                msg_box.exec()
                self.view.clear_form()
                self.load_dashboard_stats()
                return True
            else:
                QMessageBox.critical(
                    self.view,
                    "Database Error",
                    "Failed to create appointment. Please check:\n"
                    "1. The selected doctor exists\n"
                    "2. The appointment type is valid\n"
                    "3. Database connection is working\n\n"
                    "Check console for detailed error messages."
                )
                return False

        except Exception as e:
            print(f"ERROR in submit_appointment: {e}")
            import traceback
            traceback.print_exc()

            QMessageBox.critical(
                self.view,
                "Error",
                f"An error occurred: {str(e)}\n\nPlease check the console for details."
            )
            return False

    def validate_form(self, firstname, lastname, age, phone, address,
                      gender, doctor_id, appt_type_id, concern, start_time, end_time):
        """Validate all form fields"""

        if not firstname or not lastname:
            QMessageBox.warning(
                self.view,
                "Validation Error",
                "First name and last name are required!"
            )
            return False

        if not age or not age.isdigit() or int(age) <= 0:
            QMessageBox.warning(
                self.view,
                "Validation Error",
                "Please enter a valid age!"
            )
            return False

        if not phone:
            QMessageBox.warning(
                self.view,
                "Validation Error",
                "Phone number is required!"
            )
            return False

        if not address:
            QMessageBox.warning(
                self.view,
                "Validation Error",
                "Address is required!"
            )
            return False

        if gender == "Select Gender":
            QMessageBox.warning(
                self.view,
                "Validation Error",
                "Please select a gender!"
            )
            return False

        if not doctor_id:
            QMessageBox.warning(
                self.view,
                "Validation Error",
                "Please select a doctor!"
            )
            return False

        if not appt_type_id:
            QMessageBox.warning(
                self.view,
                "Validation Error",
                "Please select an appointment type!"
            )
            return False

        if not concern:
            QMessageBox.warning(
                self.view,
                "Validation Error",
                "Please describe the reason for visit!"
            )
            return False

        if start_time >= end_time:
            QMessageBox.warning(
                self.view,
                "Validation Error",
                "End time must be after start time!"
            )
            return False

        return True

    def load_dashboard_stats(self):
        """Load statistics for dashboard"""
        try:
            stats = self.model.get_appointment_stats()

            if hasattr(self.view, 'update_dashboard_stats'):
                self.view.update_dashboard_stats(stats)
                print(f"Dashboard Stats: {stats}")

            # Also update the clickable cards directly
            if hasattr(self.view, 'total_card'):
                self.view.total_card.update_value(stats.get('total_appointments', 0))
            if hasattr(self.view, 'pending_card'):
                self.view.pending_card.update_value(stats.get('pending_appointments', 0))
            if hasattr(self.view, 'today_card'):
                self.view.today_card.update_value(stats.get('today_appointments', 0))

            return stats
        except Exception as e:
            print(f"Error loading dashboard stats: {e}")
            import traceback
            traceback.print_exc()
            return {
                'total_appointments': 0,
                'pending_appointments': 0,
                'today_appointments': 0
            }

    def load_appointments(self, filter_type='all'):
        """Load appointments based on filter"""
        try:
            if filter_type == 'pending':
                appointments = self.get_filtered_appointments('pending')
            elif filter_type == 'today':
                appointments = self.get_today_appointments()
            else:
                appointments = self.get_all_appointments()

            if hasattr(self.view, 'display_appointments'):
                self.view.display_appointments(appointments, filter_type)

            return appointments
        except Exception as e:
            print(f"Error loading appointments: {e}")
            import traceback
            traceback.print_exc()
            return []

    def get_all_appointments(self):
        """Get all appointments from database"""
        if not self.model.connect():
            return []

        try:
            query = """
                SELECT 
                    a.appointment_id,
                    a.appointment_code,
                    a.appointment_date,
                    a.start_time,
                    a.end_time,
                    a.status,
                    CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                    p.patient_code,
                    p.age,
                    p.gender,
                    p.phone_number,
                    CONCAT(ui.first_name, ' ', ui.last_name) as doctor_name,
                    at.type_name
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                JOIN users u ON a.doctor_id = u.id
                JOIN user_info ui ON u.id = ui.user_id
                JOIN appointment_types at ON a.appointment_type_id = at.type_id
                ORDER BY a.appointment_date DESC, a.start_time DESC
            """

            self.model.cursor.execute(query)
            results = self.model.cursor.fetchall()

            appointments = []
            for row in results:
                appointment = {
                    'appointment_id': row[0],
                    'appointment_code': row[1],
                    'appointment_date': row[2],
                    'start_time': str(row[3]),
                    'end_time': str(row[4]),
                    'status': row[5],
                    'patient_name': row[6],
                    'patient_code': row[7],
                    'age': row[8],
                    'gender': row[9],
                    'phone_number': row[10],
                    'doctor_name': row[11],
                    'type_name': row[12]
                }
                appointments.append(appointment)

            return appointments

        except Exception as e:
            print(f"Error getting all appointments: {e}")
            return []

    def get_filtered_appointments(self, status):
        """Get appointments filtered by status"""
        if not self.model.connect():
            return []

        try:
            query = """
                SELECT 
                    a.appointment_id,
                    a.appointment_code,
                    a.appointment_date,
                    a.start_time,
                    a.end_time,
                    a.status,
                    CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                    p.patient_code,
                    p.age,
                    p.gender,
                    p.phone_number,
                    CONCAT(ui.first_name, ' ', ui.last_name) as doctor_name,
                    at.type_name
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                JOIN users u ON a.doctor_id = u.id
                JOIN user_info ui ON u.id = ui.user_id
                JOIN appointment_types at ON a.appointment_type_id = at.type_id
                WHERE a.status = %s
                ORDER BY a.appointment_date DESC, a.start_time DESC
            """

            self.model.cursor.execute(query, (status,))
            results = self.model.cursor.fetchall()

            appointments = []
            for row in results:
                appointment = {
                    'appointment_id': row[0],
                    'appointment_code': row[1],
                    'appointment_date': row[2],
                    'start_time': str(row[3]),
                    'end_time': str(row[4]),
                    'status': row[5],
                    'patient_name': row[6],
                    'patient_code': row[7],
                    'age': row[8],
                    'gender': row[9],
                    'phone_number': row[10],
                    'doctor_name': row[11],
                    'type_name': row[12]
                }
                appointments.append(appointment)

            return appointments

        except Exception as e:
            print(f"Error getting filtered appointments: {e}")
            return []

    def get_today_appointments(self):
        """Get today's appointments"""
        if not self.model.connect():
            return []

        try:
            today = datetime.now().strftime('%Y-%m-%d')

            query = """
                SELECT 
                    a.appointment_id,
                    a.appointment_code,
                    a.appointment_date,
                    a.start_time,
                    a.end_time,
                    a.status,
                    CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                    p.patient_code,
                    p.age,
                    p.gender,
                    p.phone_number,
                    CONCAT(ui.first_name, ' ', ui.last_name) as doctor_name,
                    at.type_name
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                JOIN users u ON a.doctor_id = u.id
                JOIN user_info ui ON u.id = ui.user_id
                JOIN appointment_types at ON a.appointment_type_id = at.type_id
                WHERE a.appointment_date = %s
                ORDER BY a.start_time ASC
            """

            self.model.cursor.execute(query, (today,))
            results = self.model.cursor.fetchall()

            appointments = []
            for row in results:
                appointment = {
                    'appointment_id': row[0],
                    'appointment_code': row[1],
                    'appointment_date': row[2],
                    'start_time': str(row[3]),
                    'end_time': str(row[4]),
                    'status': row[5],
                    'patient_name': row[6],
                    'patient_code': row[7],
                    'age': row[8],
                    'gender': row[9],
                    'phone_number': row[10],
                    'doctor_name': row[11],
                    'type_name': row[12]
                }
                appointments.append(appointment)

            return appointments

        except Exception as e:
            print(f"Error getting today's appointments: {e}")
            return []

    def filter_all_appointments(self):
        """Load all appointments"""
        self.load_appointments('all')

    def filter_pending_appointments(self):
        """Load pending appointments only"""
        self.load_appointments('pending')

    def filter_today_appointments(self):
        """Load today's appointments only"""
        self.load_appointments('today')