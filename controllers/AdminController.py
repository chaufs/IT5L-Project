from PyQt6.QtWidgets import (QMessageBox, QPushButton, QTableWidgetItem,
                             QWidget, QHBoxLayout, QLabel, QDialog,
                             QVBoxLayout, QFileDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from view.AdminDashboard import AdminWindow, DoctorDialog, AdminUserDialog
from datetime import datetime
import traceback

# PDF Imports
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet


class AdminController:
    def __init__(self, user_id, username):
        self.user_id = user_id
        self.username = username
        self.view = AdminWindow()
        self.model = None
        self.connect_signals()
        self.view.user_label.setText(f" Admin: {username}")

    def show(self):
        self.view.show()

    def set_model(self, model):
        self.model = model
        self.load_all_data()

    def load_all_data(self):
        try:
            self.load_dashboard_stats()
            self.load_staff_data()
            self.load_appointments()
            self.load_activity()

            # 1. First, populate the years
            self.populate_year_filter()

            # 2. Then load reports (defaults to current/first year)
            self.load_reports()
        except:
            traceback.print_exc()

    def connect_signals(self):
        self.view.btn_logout.clicked.connect(self.logout)
        self.view.btn_add_doctor.clicked.connect(self.add_doctor_flow)
        self.view.btn_add_receptionist.clicked.connect(self.add_receptionist_flow)
        if hasattr(self.view, 'btn_refresh_appointments'):
            self.view.btn_refresh_appointments.clicked.connect(self.load_appointments)
        if hasattr(self.view, 'combo_appt_status_filter'):
            self.view.combo_appt_status_filter.currentTextChanged.connect(self.filter_appointments)
        if hasattr(self.view, 'btn_export_report'):
            self.view.btn_export_report.clicked.connect(self.export_report_to_pdf)
        self.view.tabs.currentChanged.connect(self.on_tab_changed)
        if hasattr(self.view, 'combo_year_filter'):
            self.view.combo_year_filter.currentTextChanged.connect(self.load_reports)

    def populate_year_filter(self):
        try:
            years = self.model.get_distinct_years()
            self.view.combo_year_filter.blockSignals(True)  # Prevent spamming reload while adding
            self.view.combo_year_filter.clear()

            if not years:
                # Fallback if no data exists yet
                current_year = str(datetime.now().year)
                self.view.combo_year_filter.addItem(current_year)
            else:
                self.view.combo_year_filter.addItems(years)

            self.view.combo_year_filter.blockSignals(False)
        except:
            pass
    def on_tab_changed(self, index):
        if index == 0:
            self.load_dashboard_stats();
            self.load_activity()
        elif index == 1:
            self.load_staff_data()
        elif index == 2:
            self.load_appointments()
        elif index == 3:
            self.load_reports()

    # --- DASHBOARD ---
    def load_dashboard_stats(self):
        try:
            self.update_card(self.view.card_total_users, str(self.model.get_total_users()))
            self.update_card(self.view.card_active_users, str(self.model.get_active_users()))
            self.update_card(self.view.card_total_appointments, str(self.model.get_total_appointments()))
            self.update_card(self.view.card_pending_appointments, str(self.model.get_pending_appointments()))
        except:
            pass

    def update_card(self, card, value):
        for child in card.findChildren(QLabel):
            if child.objectName().startswith("value_"): child.setText(value)

    def load_activity(self):
        try:
            acts = self.model.get_recent_activity()
            self.view.table_activity.setRowCount(0)
            for row, act in enumerate(acts):
                self.view.table_activity.insertRow(row)
                self.view.table_activity.setItem(row, 0, QTableWidgetItem(str(act['timestamp'])))
                self.view.table_activity.setItem(row, 1, QTableWidgetItem(str(act['username'])))
                self.view.table_activity.setItem(row, 2, QTableWidgetItem(str(act['action'])))
                self.view.table_activity.setItem(row, 3, QTableWidgetItem(str(act['details'])))
        except:
            pass

    # --- STAFF ---
    def load_staff_data(self):
        try:
            # Doctors
            doctors = self.model.get_all_doctors_detailed()
            self.view.table_doctors.setRowCount(0)
            for row, doc in enumerate(doctors):
                self.view.table_doctors.insertRow(row)
                self.view.table_doctors.setItem(row, 0, QTableWidgetItem(str(doc.get('staff_code', ''))))
                self.view.table_doctors.setItem(row, 1, QTableWidgetItem(str(doc.get('doctor_code', ''))))

                # Format Name (With Middle)
                fname = f"{doc['first_name']} {doc['middle_name']} {doc['last_name']}" if doc.get(
                    'middle_name') else f"{doc['first_name']} {doc['last_name']}"
                self.view.table_doctors.setItem(row, 2, QTableWidgetItem(fname))

                self.view.table_doctors.setItem(row, 3, QTableWidgetItem(str(doc.get('specialization', ''))))
                self.view.table_doctors.setItem(row, 4, QTableWidgetItem(str(doc.get('license_number', ''))))
                self.view.table_doctors.setItem(row, 5, QTableWidgetItem(str(doc.get('phone_number', ''))))

                status = doc.get('status', 'Active')
                st_item = QTableWidgetItem(status)
                st_item.setForeground(QColor("green") if status == 'Active' else QColor("red"))
                self.view.table_doctors.setItem(row, 6, st_item)
                self.view.table_doctors.setCellWidget(row, 7, self.create_action_buttons(doc['staff_id'], status))

            # Receptionists
            receptionists = self.model.get_all_receptionists()
            self.view.table_receptionists.setRowCount(0)
            for row, recep in enumerate(receptionists):
                self.view.table_receptionists.insertRow(row)
                self.view.table_receptionists.setItem(row, 0, QTableWidgetItem(str(recep.get('staff_code', ''))))
                self.view.table_receptionists.setItem(row, 1, QTableWidgetItem(str(recep.get('recep_code', ''))))

                fname = f"{recep['first_name']} {recep['middle_name']} {recep['last_name']}" if recep.get(
                    'middle_name') else f"{recep['first_name']} {recep['last_name']}"
                self.view.table_receptionists.setItem(row, 2, QTableWidgetItem(fname))

                self.view.table_receptionists.setItem(row, 3, QTableWidgetItem(str(recep.get('username', ''))))
                self.view.table_receptionists.setItem(row, 4, QTableWidgetItem(str(recep.get('email', ''))))
                self.view.table_receptionists.setItem(row, 5, QTableWidgetItem(str(recep.get('phone_number', ''))))

                status = recep.get('status', 'Active')
                st_item = QTableWidgetItem(status)
                st_item.setForeground(QColor("green") if status == 'Active' else QColor("red"))
                self.view.table_receptionists.setItem(row, 6, st_item)
                self.view.table_receptionists.setCellWidget(row, 7,
                                                            self.create_action_buttons(recep['staff_id'], status))
        except:
            traceback.print_exc()

    def create_action_buttons(self, staff_id, status):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        btn = QPushButton("Deactivate" if status == 'Active' else "Activate")
        btn.setFixedSize(90, 30)
        color = "#dc3545" if status == 'Active' else "#27ae60"
        btn.setStyleSheet(f"background-color: {color}; color: white; border-radius: 4px; font-weight: bold;")
        btn.clicked.connect(lambda: self.toggle_status(staff_id, status))
        layout.addWidget(btn)
        return widget

    def toggle_status(self, staff_id, current):
        new_s = 'Inactive' if current == 'Active' else 'Active'
        if QMessageBox.question(self.view, "Confirm", f"Set status to {new_s}?") == QMessageBox.StandardButton.Yes:
            if self.model.toggle_staff_status(staff_id, new_s):
                self.load_staff_data()
                self.model.log_activity(self.user_id, "Status Change", f"Staff {staff_id} -> {new_s}")

    def add_doctor_flow(self):
        dlg = DoctorDialog(self.view)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            if self.model.create_doctor_only(dlg.get_data()):
                self.load_staff_data()
                self.model.log_activity(self.user_id, "Add Doctor", "New doctor added")
            else:
                QMessageBox.warning(self.view, "Error", "Failed to add doctor")

    def add_receptionist_flow(self):
        dlg = AdminUserDialog(self.view)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            if self.model.create_receptionist_user(dlg.get_data()):
                self.load_staff_data()
                self.model.log_activity(self.user_id, "Add Receptionist", "New receptionist added")
            else:
                QMessageBox.warning(self.view, "Error", "Failed (Username taken?)")

    # --- APPOINTMENTS ---
    def load_appointments(self):
        try:
            appts = self.model.get_all_appointments()
            self.view.table_appointments.setRowCount(0)
            for row, a in enumerate(appts):
                self.view.table_appointments.insertRow(row)
                self.view.table_appointments.setItem(row, 0, QTableWidgetItem(str(a.get('appointment_code', '---'))))
                self.view.table_appointments.setItem(row, 1, QTableWidgetItem(str(a.get('patient_name', 'Unknown'))))
                self.view.table_appointments.setItem(row, 2, QTableWidgetItem(str(a.get('doctor_name', 'Unassigned'))))
                self.view.table_appointments.setItem(row, 3,
                                                     QTableWidgetItem(str(a.get('appointment_type', 'General'))))
                self.view.table_appointments.setItem(row, 4, QTableWidgetItem(str(a.get('appointment_date', ''))))

                t_str = f"{str(a.get('start_time'))[:5]}-{str(a.get('end_time'))[:5]}"
                self.view.table_appointments.setItem(row, 5, QTableWidgetItem(t_str))

                st_item = QTableWidgetItem(str(a.get('status', 'PENDING')).upper())
                self.view.table_appointments.setItem(row, 6, st_item)

                btn = QPushButton("View")
                btn.setStyleSheet("background-color: #3498db; color: white; border-radius: 4px; font-weight: bold;")

                # --- UPDATED: Connect to the detailed View method ---
                btn.clicked.connect(lambda _, x=a: self.show_appointment_details(x))

                self.view.table_appointments.setCellWidget(row, 7, btn)
        except:
            traceback.print_exc()

    # --- NEW METHOD: DISPLAY FULL DETAILS ---
    def show_appointment_details(self, appt):
        try:
            # Format times
            start = str(appt.get('start_time', ''))[:5]
            end = str(appt.get('end_time', ''))[:5]

            # Determine Status Color
            status = str(appt.get('status', '')).lower()
            status_color = "#27ae60" if status == "completed" else "#e74c3c" if status == "cancelled" else "#f39c12"

            # HTML Formatted Text
            text = f"""
            <h3 style="color:#1A535C; margin-bottom:10px;">Appointment Details</h3>
            <p><b>Code:</b> {appt.get('appointment_code', 'N/A')}</p>
            <p><b>Status:</b> <span style="color:{status_color}; font-weight:bold;">{status.upper()}</span></p>
            <hr style="margin:10px 0;">
            <p><b>Patient Name:</b> {appt.get('patient_name', 'Unknown')}</p>
            <p><b>Phone:</b> {appt.get('phone_number', 'N/A')}</p>
            <p><b>Age / Gender:</b> {appt.get('age', '-')} / {appt.get('gender', '-')}</p>
            <hr style="margin:10px 0;">
            <p><b>Doctor:</b> Dr. {appt.get('doctor_name', 'Unassigned')}</p>
            <p><b>Type:</b> {appt.get('type_name', 'General')}</p>
            <p><b>Date:</b> {appt.get('appointment_date', '-')}</p>
            <p><b>Time:</b> {start} - {end}</p>
            <hr style="margin:10px 0;">
            <p><b>Concern/Reason:</b><br>{appt.get('concern', 'No concern provided.')}</p>
            """

            msg = QMessageBox(self.view)
            msg.setWindowTitle("Full Appointment Information")
            msg.setText(text)


            # Styling to match your theme
            msg.setStyleSheet("""
                QMessageBox { background-color: white; }
                QLabel { background-color: white;color: #333; font-size: 13px; min-width: 350px; }
                QPushButton { 
                    background-color: #1A535C; color: white; border: none; 
                    padding: 6px 15px; border-radius: 4px; font-weight: bold; 
                }
                QPushButton:hover { background-color: #14434a; }
            """)
            msg.exec()
        except Exception as e:
            print(f"Error showing details: {e}")
            traceback.print_exc()
    def filter_appointments(self):
        status = self.view.combo_appt_status_filter.currentText().upper()
        for r in range(self.view.table_appointments.rowCount()):
            item = self.view.table_appointments.item(r, 6)
            self.view.table_appointments.setRowHidden(r, status != "ALL STATUS" and item.text() != status)

    # --- REPORTS ---
    def load_reports(self):
        try:
            # Get selected year (default to current year if empty)
            selected_year = self.view.combo_year_filter.currentText()
            if not selected_year:
                selected_year = str(datetime.now().year)

            # Pass the year to the model methods
            self.view.populate_doctor_chart(self.model.get_appointments_by_doctor_stats(selected_year))
            self.view.populate_monthly_line_chart(self.model.get_monthly_appointments_stats(selected_year))
            self.view.populate_status_bar_chart(self.model.get_status_statistics_bar(selected_year))
            self.view.populate_pie_chart(self.model.get_status_statistics_bar(selected_year))
        except:
            traceback.print_exc()

    def export_report_to_pdf(self):
        try:
            # 1. Get Selected Year
            selected_year = self.view.combo_year_filter.currentText()
            if not selected_year: return

            fname = f"report_{selected_year}_{datetime.now().strftime('%Y%m%d')}.pdf"
            path, _ = QFileDialog.getSaveFileName(self.view, "Export", fname, "PDF (*.pdf)")
            if not path: return

            doc = SimpleDocTemplate(path, pagesize=letter)
            elements = []
            styles = getSampleStyleSheet()
            TEAL = colors.HexColor("#1A535C")

            # Title with Year
            elements.append(Paragraph(f"CLINIC REPORT - {selected_year}", styles['Title']))
            elements.append(Spacer(1, 20))

            # Stats Table
            data = [
                ["Metric", "Value"],
                ["Total Staff", self.model.get_total_users()],
                ["Active Staff", self.model.get_active_users()],
                ["Appointments", self.model.get_total_appointments()]
            ]
            t = Table(data, colWidths=[200, 100])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), TEAL),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            elements.append(t)
            elements.append(Spacer(1, 20))

            # Appointment List (Filtered by Year)
            elements.append(Paragraph(f"<b>Appointments in {selected_year}</b>", styles['Heading2']))

            # --- USE NEW FILTERED METHOD ---
            appts = self.model.get_all_appointments_by_year(selected_year)

            if not appts:
                elements.append(Paragraph("No appointments found for this year.", styles['Normal']))
            else:
                atable_data = [["Code", "Patient", "Doctor", "Date", "Status"]]
                for a in appts:
                    atable_data.append([
                        str(a.get('appointment_code', '')), str(a.get('patient_name', '')),
                        str(a.get('doctor_name', '')), str(a.get('appointment_date', '')),
                        str(a.get('status', '')).upper()
                    ])

                at = Table(atable_data, colWidths=[60, 100, 100, 70, 70])
                at.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), TEAL),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('FONTSIZE', (0, 0), (-1, -1), 9)
                ]))
                elements.append(at)

            doc.build(elements)

            msg = QMessageBox(self.view)
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setWindowTitle("Success")
            msg.setText(f"PDF Report for {selected_year} Exported!")

            msg.setStyleSheet("""
                QMessageBox {
                    background-color: white;
                }
                QLabel {
                    color: black;
                    font-size: 13px;
                }
                QPushButton {
                    background-color: #f0f0f0;
                    color: black;
                    padding: 6px 12px;
                }
                QPushButton:hover {
                    background-color: #e0e0e0;
                }
            """)

            msg.exec()
        except Exception as e:
            print(e)
            msg = QMessageBox(self.view)
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setWindowTitle("Error")
            msg.setText("Export Failed")

            msg.setStyleSheet("""
                QMessageBox {
                    background-color: white;
                }
                QLabel {
                    color: black;
                }
                QPushButton {
                    background-color: #f0f0f0;
                    color: black;
                    padding: 6px 12px;
                }
            """)

            msg.exec()

    def logout(self):
        msg = QMessageBox(self.view)
        msg.setWindowTitle("Logout Confirmation")
        msg.setText("Are you sure you want to logout?")

        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        # Apply Teal Styling
        msg.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            /* Style the Text */
            QMessageBox QLabel {
                color: #333333;
                font-weight: bold;
                font-size: 13px;
                min-width: 250px;
            }
            /* Style the Buttons */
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
            /* Hover Effect */
            QMessageBox QPushButton:hover {
                background-color: #48757D;
            }
            /* Pressed Effect */
            QMessageBox QPushButton:pressed {
                background-color: #0d3338;
            }
        """)

        if msg.exec() == QMessageBox.StandardButton.Yes:
            self.view.close()
            # Use local import to avoid circular dependency issues
            from controllers.LoginControl import LoginController
            self.login_controller = LoginController()
            self.login_controller.show_login()