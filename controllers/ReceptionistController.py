from models.AppointmentModel import AppointmentModel
from PyQt6.QtWidgets import QMessageBox, QDialog, QVBoxLayout, QLabel, QTextEdit, QDialogButtonBox
from PyQt6.QtCore import QDate, QTime, Qt
import traceback


class ReceptionistController:
    def __init__(self, view, user_id=None):
        self.view = view
        self.user_id = user_id
        self.model = AppointmentModel()
        self.setup_connections()

    def setup_connections(self):
        if hasattr(self.view, 'input_doctor'):
            self.view.input_doctor.currentIndexChanged.connect(self.update_available_time_slots)
        if hasattr(self.view, 'input_appt_date'):
            self.view.input_appt_date.dateChanged.connect(self.update_available_time_slots)
        if hasattr(self.view, 'input_birthdate') and hasattr(self.view, 'input_age'):
            self.view.input_birthdate.dateChanged.connect(self.sync_age_from_birthdate)
            self.view.input_age.valueChanged.connect(self.sync_birthdate_from_age)

    def sync_age_from_birthdate(self):
        try:
            birth_date = self.view.input_birthdate.date()
            current_date = QDate.currentDate()
            age = current_date.year() - birth_date.year()
            if (current_date.month(), current_date.day()) < (birth_date.month(), birth_date.day()): age -= 1
            self.view.input_age.blockSignals(True)
            self.view.input_age.setValue(max(0, age))
            self.view.input_age.blockSignals(False)
        except:
            pass

    def sync_birthdate_from_age(self):
        try:
            age = self.view.input_age.value()
            current_date = QDate.currentDate()
            new_date = QDate(current_date.year() - age, self.view.input_birthdate.date().month(),
                             self.view.input_birthdate.date().day())
            self.view.input_birthdate.blockSignals(True)
            self.view.input_birthdate.setDate(new_date)
            self.view.input_birthdate.blockSignals(False)
        except:
            pass

    def load_doctors(self):
        try:
            doctors = self.model.get_doctors_list()
            self.view.input_doctor.clear()
            self.view.input_doctor.addItem("Select Doctor", None)
            for doctor in doctors:
                self.view.input_doctor.addItem(
                    f"Dr. {doctor['first_name']} {doctor['last_name']} - {doctor['specialization']}",
                    doctor['doctor_id'])
            self.update_available_time_slots()
        except:
            pass

    def load_appointment_types(self):
        try:
            types = self.model.get_appointment_types()
            self.view.input_appt_type.clear()
            self.view.input_appt_type.addItem("Select Type", None)
            for t in types: self.view.input_appt_type.addItem(t['type_name'], t)
        except:
            pass

    def update_available_time_slots(self):
        try:
            doctor_id = self.view.input_doctor.currentData()
            q_date = self.view.input_appt_date.date()
            selected_date_str = q_date.toString("yyyy-MM-dd")
            self.view.input_time_slot.clear()
            self.view.input_time_slot.addItem("Select Time Slot", None)

            all_slots = self.model.get_time_slots()
            booked_slots = self.model.get_booked_time_slots(doctor_id, selected_date_str) if doctor_id else []
            booked_ids = [b['time_slot_id'] for b in booked_slots]

            current_date, current_time = QDate.currentDate(), QTime.currentTime()
            is_today = (q_date == current_date)

            for slot in all_slots:
                if slot['slot_id'] in booked_ids: continue
                if is_today:
                    t_str = str(slot['start_time'])
                    slot_qtime = QTime.fromString(t_str, "HH:mm:ss")
                    if not slot_qtime.isValid(): slot_qtime = QTime.fromString(t_str, "HH:mm")
                    if slot_qtime.isValid() and slot_qtime <= current_time: continue
                self.view.input_time_slot.addItem(slot['slot_name'], slot)
        except:
            traceback.print_exc()

    def load_appointments(self, filter_type='all'):
        try:
            self.model.mark_expired_appointments_as_noshow()
            if filter_type == 'pending':
                appts = self.model.get_filtered_appointments('pending')
            elif filter_type == 'today':
                appts = self.model.get_today_appointments()
            else:
                appts = self.model.get_all_appointments()
            self.view.display_appointments(appts, filter_type)
        except:
            pass

    def filter_all_appointments(self):
        self.load_appointments('all')

    def filter_pending_appointments(self):
        self.load_appointments('pending')

    def filter_today_appointments(self):
        self.load_appointments('today')

    def load_dashboard_stats(self):
        try:
            self.view.update_dashboard_stats(self.model.get_appointment_stats())
        except:
            pass

    def complete_appointment(self, appointment_id):
        if self.show_confirm("Mark as COMPLETED?"):
            if self.model.mark_appointment_completed(appointment_id):
                self.show_message("Success", "Completed!", False)
                self.load_dashboard_stats()
                self.load_appointments('all')

    def cancel_appointment(self, appointment_id):
        appt = self.model.get_appointment_details(appointment_id)
        if not appt: return
        dialog = QDialog(self.view)
        dialog.setWindowTitle("Cancel Appointment")
        dialog.setFixedWidth(400)
        dialog.setStyleSheet("background-color: white; color: #1A535C;")
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel(f"Cancelling appointment for: {appt['patient_name']}"))
        reason_input = QTextEdit()
        reason_input.setPlaceholderText("Reason...")
        reason_input.setFixedHeight(80)
        layout.addWidget(reason_input)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Yes | QDialogButtonBox.StandardButton.No)
        buttons.setStyleSheet("background-color:#1A535C;color:white;")
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            reason = reason_input.toPlainText().strip() or "Receptionist cancelled"
            if self.model.cancel_appointment(appointment_id, reason):
                self.show_message("Success", "Cancelled!", False)
                self.load_dashboard_stats()
                self.load_appointments('all')

    def submit_appointment(self):
        try:
            print("Save button clicked!")
            firstname = self.view.input_firstname.text().strip()
            middlename = self.view.input_middlename.text().strip()  # CAPTURED HERE
            lastname = self.view.input_lastname.text().strip()
            phone = self.view.input_phone.text().strip()
            doctor_id = self.view.input_doctor.currentData()
            time_slot_data = self.view.input_time_slot.currentData()
            appt_type_data = self.view.input_appt_type.currentData()

            if not firstname or not lastname or not phone or not doctor_id or not time_slot_data:
                self.show_message("Error", "Missing required fields.", True)
                return

            patient_id = self.model.check_patient_exists(firstname, lastname, phone)
            if not patient_id:
                p_data = {
                    'first_name': firstname, 'middle_name': middlename,
                    'last_name': lastname, 'birthdate': self.view.input_birthdate.date().toString("yyyy-MM-dd"),
                    'age': self.view.input_age.value(), 'gender': self.view.input_gender.currentText(),
                    'phone_number': phone, 'email': self.view.input_email.text(),
                    'address': self.view.input_address.text()
                }
                patient_id = self.model.create_patient(p_data)
                if not patient_id:
                    self.show_message("Error", "Failed to create patient.", True)
                    return

            appt_data = {
                'patient_id': patient_id, 'doctor_id': doctor_id, 'receptionist_id': self.user_id,
                'appointment_date': self.view.input_appt_date.date().toString("yyyy-MM-dd"),
                'time_slot_id': time_slot_data['slot_id'],
                'start_time': time_slot_data['start_time'], 'end_time': time_slot_data['end_time'],
                'appointment_type_id': appt_type_data['type_id'], 'concern': self.view.input_concern.toPlainText()
            }

            if self.model.create_appointment(appt_data):
                self.show_message("Success", "Appointment Created!", False)
                self.view.clear_form()
                self.load_dashboard_stats()
                self.load_appointments('all')
        except:
            traceback.print_exc()

    def show_message(self, title, text, is_error):
        msg = QMessageBox(self.view)
        msg.setWindowTitle(title)
        msg.setText(text)

        # === APPLIED STYLESHEET ===
        msg.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            QMessageBox QLabel {
                background-color: white;
                color: black;
                font-weight: bold;
                font-size: 13px;
                min-width: 250px;
            }
            QMessageBox QPushButton {
                background-color: #1A535C;
                color: white;
                border: none;
                padding: 6px 20px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
                min-width: 80px;
            }
            QMessageBox QPushButton:hover {
                background-color: #48757D;
            }
            QMessageBox QPushButton:pressed {
                background-color: #0d3338;
            }
        """)
        msg.exec()


        # === APPLIED STYLESHEET ===
        msg.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            /* Style the Text */
            QMessageBox QLabel {
                background-color: white;
                color: #333333;
                font-weight: bold;
                font-size: 13px;
                min-width: 250px; /* Ensures the box isn't too squished */
            }
            /* Style the Buttons (OK, Yes, No, etc.) */
            QMessageBox QPushButton {
                background-color: #1A535C;
                color: white;
                border: none;
                padding: 6px 20px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
                min-width: 80px;
            }
            /* Hover Effect */
            QMessageBox QPushButton:hover {
                background-color: #14434a;
            }
            /* Pressed Effect */
            QMessageBox QPushButton:pressed {
                background-color: #0d3338;
            }
        """)

        msg.exec()

    def show_confirm(self, text):
        msg = QMessageBox(self.view)
        msg.setWindowTitle("Confirmation")
        msg.setText(text)
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        msg.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            QMessageBox QLabel {
                background-color: white;
                color: black;
                font-weight: bold;
                font-size: 13px;
                min-width: 250px;
            }
            QMessageBox QPushButton {
                background-color: #1A535C;
                color: white;
                border: none;
                padding: 6px 20px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
                min-width: 60px;
            }
            QMessageBox QPushButton:hover {
                background-color: #48757D;
            }
            QMessageBox QPushButton:pressed {
                background-color: #0d3338;
            }
        """)
        return msg.exec() == QMessageBox.StandardButton.Yes

        msg.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            /* Style the Text */
            QMessageBox QLabel {
                background-color: white;
                color: #333333;
                font-weight: bold;
                font-size: 13px;
                min-width: 250px;
            }
            /* Style the Buttons (Yes / No) */
            QMessageBox QPushButton {
                background-color: #1A535C;  /* <--- YOUR COLOR */
                color: white;
                border: none;
                padding: 6px 20px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
                min-width: 60px;
            }
            /* Button Hover Effect */
            QMessageBox QPushButton:hover {
                background-color: #14434a;
            }
            /* Button Pressed Effect */
            QMessageBox QPushButton:pressed {
                background-color: #0d3338;
            }
        """)
        return msg.exec() == QMessageBox.StandardButton.Yes