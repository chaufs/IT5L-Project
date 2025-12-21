from PyQt6.QtWidgets import (QMessageBox, QPushButton, QTableWidgetItem,
                             QWidget, QHBoxLayout, QLabel, QDialog,
                             QVBoxLayout, QFileDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont
from view.AdminDashboard import AdminWindow, DoctorDialog, AdminUserDialog
from datetime import datetime
import traceback

# PDF Imports
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

# --- STRICT GLOBAL STYLESHEET ---
# Enforces White BG for Dialog/Labels, Black Text, and #1A535C Buttons with #48757D Hover
DIALOG_STYLE = """
    QDialog, QMessageBox {
        background-color: white;
    }
    QLabel, QMessageBox QLabel {
        background-color: white;
        color: black;
        font-size: 13px;
        font-weight: 500;
    }
    QPushButton {
        background-color: #1A535C;
        color: white;
        border: none;
        padding: 8px 20px;
        border-radius: 4px;
        font-weight: bold;
        min-width: 80px;
    }
    QPushButton:hover {
        background-color: #48757D;
    }
    QPushButton:pressed {
        background-color: #0d3338;
    }
"""


class AdminController:
    def __init__(self, user_id, username):
        self.user_id = user_id
        self.username = username
        self.view = AdminWindow()
        self.model = None
        self.connect_signals()
        self.view.user_label.setText(f"Admin: {username}")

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
            self.populate_year_filter()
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
            self.view.combo_year_filter.blockSignals(True)
            self.view.combo_year_filter.clear()
            if not years:
                current_year = str(datetime.now().year)
                self.view.combo_year_filter.addItem(current_year)
            else:
                self.view.combo_year_filter.addItems(years)
            self.view.combo_year_filter.blockSignals(False)
        except:
            pass

    def on_tab_changed(self, index):
        if index == 0:
            self.load_dashboard_stats()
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
            doctors = self.model.get_all_doctors_detailed()
            self.view.table_doctors.setRowCount(0)
            for row, doc in enumerate(doctors):
                self.view.table_doctors.insertRow(row)
                self.view.table_doctors.setItem(row, 0, QTableWidgetItem(str(doc.get('staff_code', ''))))
                self.view.table_doctors.setItem(row, 1, QTableWidgetItem(str(doc.get('doctor_code', ''))))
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
                created_at = str(doc.get('created_at', 'N/A')).split('.')[0]
                self.view.table_doctors.setItem(row, 7, QTableWidgetItem(created_at))
                self.view.table_doctors.setCellWidget(row, 8, self.create_action_buttons(doc['staff_id'], status))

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
                created_at = str(recep.get('created_at', 'N/A')).split('.')[0]
                self.view.table_receptionists.setItem(row, 7, QTableWidgetItem(created_at))
                self.view.table_receptionists.setCellWidget(row, 8,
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
        # Apply the specific colors requested
        btn.setStyleSheet(f"""
            QPushButton {{ 
                border:2px solid #48757D;
                color: black; 
                border-radius: 4px; 
                font-weight: bold; 
            }}
            QPushButton:hover {{ background-color: #76989d; }}
        """)
        btn.clicked.connect(lambda: self.toggle_status(staff_id, status))
        layout.addWidget(btn)
        return widget

    def toggle_status(self, staff_id, current):
        new_s = 'Inactive' if current == 'Active' else 'Active'
        msg = QMessageBox(self.view)
        msg.setWindowTitle("Confirm Status Change")
        msg.setText(f"Are you sure you want to set status to {new_s}?")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)
        msg.setStyleSheet(DIALOG_STYLE)

        if msg.exec() == QMessageBox.StandardButton.Yes:
            if self.model.toggle_staff_status(staff_id, new_s):
                self.load_staff_data()
                self.model.log_activity(self.user_id, "Status Change", f"Staff {staff_id} -> {new_s}")

    def add_doctor_flow(self):
        dlg = DoctorDialog(self.view)
        # Force style on Dialog
        dlg.setStyleSheet(DIALOG_STYLE)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            if self.model.create_doctor_only(dlg.get_data()):
                self.load_staff_data()
                self.model.log_activity(self.user_id, "Add Doctor", "New doctor added")
            else:
                self.show_message("Error", "Failed to add doctor", QMessageBox.Icon.Warning)

    def add_receptionist_flow(self):
        dlg = AdminUserDialog(self.view)
        # Force style on Dialog
        dlg.setStyleSheet(DIALOG_STYLE)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            if self.model.create_receptionist_user(dlg.get_data()):
                self.load_staff_data()
                self.model.log_activity(self.user_id, "Add Receptionist", "New receptionist added")
            else:
                self.show_message("Error", "Failed (Username taken?)", QMessageBox.Icon.Warning)

    def show_message(self, title, text, icon=QMessageBox.Icon.Information):
        msg = QMessageBox(self.view)
        msg.setWindowTitle(title)
        msg.setText(text)
        msg.setIcon(icon)
        msg.setStyleSheet(DIALOG_STYLE)
        msg.exec()

    # --- APPOINTMENTS ---
        # In AdminController.py > load_appointments()

    def load_appointments(self):
            try:
                appts = self.model.get_all_appointments()
                self.view.table_appointments.setRowCount(0)
                for row, a in enumerate(appts):
                    self.view.table_appointments.insertRow(row)
                    self.view.table_appointments.setItem(row, 0,
                                                         QTableWidgetItem(str(a.get('appointment_code', '---'))))
                    self.view.table_appointments.setItem(row, 1,
                                                         QTableWidgetItem(str(a.get('patient_name', 'Unknown'))))
                    self.view.table_appointments.setItem(row, 2,
                                                         QTableWidgetItem(str(a.get('doctor_name', 'Unassigned'))))

                    # NEW COLUMN: Receptionist
                    self.view.table_appointments.setItem(row, 3,
                                                         QTableWidgetItem(str(a.get('receptionist_name', '---'))))

                    # Shift indices for subsequent columns (4 became 5, etc.)
                    self.view.table_appointments.setItem(row, 4, QTableWidgetItem(str(a.get('type_name', 'General'))))
                    self.view.table_appointments.setItem(row, 5, QTableWidgetItem(str(a.get('appointment_date', ''))))
                    t_str = f"{str(a.get('start_time'))[:5]}-{str(a.get('end_time'))[:5]}"
                    self.view.table_appointments.setItem(row, 6, QTableWidgetItem(t_str))

                    raw_status = str(a.get('status', 'PENDING'))
                    display_status = raw_status.replace('_', ' ').upper()
                    st_item = QTableWidgetItem(display_status)
                    self.view.table_appointments.setItem(row, 7, st_item)

                    created_at = str(a.get('created_at', 'N/A')).split('.')[0]
                    self.view.table_appointments.setItem(row, 8, QTableWidgetItem(created_at))

                    # Button is now at index 9
                    btn = QPushButton("View")
                    btn.setStyleSheet("""
                                        QPushButton { background-color: #1a535c;  color: white; border-radius: 4px; font-weight: bold; }
                                        QPushButton:hover { background-color: #48757D; }
                                    """)
                    btn.clicked.connect(lambda _, x=a: self.show_appointment_details(x))
                    self.view.table_appointments.setCellWidget(row, 9, btn)
            except:
                traceback.print_exc()

    def show_appointment_details(self, appt):
        try:
            start = str(appt.get('start_time', ''))[:5]
            end = str(appt.get('end_time', ''))[:5]

            # FIX: Replace underscore for display
            raw_status = str(appt.get('status', '')).lower()
            display_status = raw_status.replace('_', ' ').upper()

            # Color logic based on raw status
            status_color = "#27ae60" if raw_status == "completed" else "#e74c3c" if raw_status == "cancelled" else "#f39c12"

            text = f"""
            <h3 style="color:#1A535C; margin-bottom:10px;">Appointment Details</h3>
            <p><b>Code:</b> {appt.get('appointment_code', 'N/A')}</p>
            <p><b>Status:</b> <span style="color:{status_color}; font-weight:bold;">{display_status}</span></p>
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
            self.show_message("Full Appointment Information", text)
        except Exception as e:
            traceback.print_exc()

    def filter_appointments(self):
        status = self.view.combo_appt_status_filter.currentText().upper()

        for r in range(self.view.table_appointments.rowCount()):
            item = self.view.table_appointments.item(r, 7)

            self.view.table_appointments.setRowHidden(r, status != "ALL STATUS" and item.text() != status)

    def load_reports(self):
        try:
            selected_year = self.view.combo_year_filter.currentText()
            if not selected_year:
                selected_year = str(datetime.now().year)
            self.view.populate_doctor_chart(self.model.get_appointments_by_doctor_stats(selected_year))
            self.view.populate_monthly_line_chart(self.model.get_monthly_appointments_stats(selected_year))
            self.view.populate_status_bar_chart(self.model.get_status_statistics_bar(selected_year))
            self.view.populate_pie_chart(self.model.get_status_statistics_bar(selected_year))
        except:
            traceback.print_exc()

    def export_report_to_pdf(self):
        try:
            selected_year = self.view.combo_year_filter.currentText()
            if not selected_year: return

            fname = f"report_{selected_year}_{datetime.now().strftime('%Y%m%d')}.pdf"
            path, _ = QFileDialog.getSaveFileName(self.view, "Export", fname, "PDF (*.pdf)")
            if not path: return

            doc = SimpleDocTemplate(path, pagesize=letter)
            elements = []
            styles = getSampleStyleSheet()
            TEAL = colors.HexColor("#1A535C")
            GREY_GRID = colors.HexColor("#dddddd")

            # --- HEADER ---
            elements.append(Paragraph(f"CLINIC REPORT - {selected_year}", styles['Title']))
            elements.append(Spacer(1, 15))

            # --- FETCH DATA ---
            appts = self.model.get_all_appointments_by_year(selected_year)
            appts.sort(key=lambda x: int(x.get('appointment_id', 0)))

            total = len(appts)
            completed = sum(1 for a in appts if str(a.get('status')).lower() == 'completed')
            cancelled = sum(1 for a in appts if str(a.get('status')).lower() == 'cancelled')
            no_show = sum(1 for a in appts if str(a.get('status')).lower() == 'no_show')

            # --- ORGANIZE DATA BY TYPE -> MONTH ---
            # Structure: { 'Consultation': { 'January': 5, 'February': 2 }, 'Diagnostic': { ... } }
            type_month_map = {}
            doc_counts = {}

            for a in appts:
                # Doctor Stats
                d_name = a.get('doctor_name', 'Unknown')
                doc_counts[d_name] = doc_counts.get(d_name, 0) + 1

                # Type / Month Stats
                t_name = str(a.get('type_name', 'General'))
                date_str = str(a.get('appointment_date', ''))

                if len(date_str) >= 10:
                    try:
                        dt = datetime.strptime(date_str[:10], '%Y-%m-%d')
                        m_name = dt.strftime('%B')  # "January"
                        m_num = dt.month  # 1 (Used for sorting later if needed)

                        if t_name not in type_month_map:
                            type_month_map[t_name] = {}

                        # We store tuple (month_num, month_name) as key to sort months easily
                        m_key = (m_num, m_name)
                        type_month_map[t_name][m_key] = type_month_map[t_name].get(m_key, 0) + 1
                    except:
                        pass

            completion_rate = (completed / total * 100) if total > 0 else 0
            busiest_doc = max(doc_counts, key=doc_counts.get) if doc_counts else "N/A"

            # --- 1. EXECUTIVE SUMMARY ---
            summary_html = f"""
            <b>EXECUTIVE SUMMARY</b><br/><br/>
            In <b>{selected_year}</b>, the clinic processed <b>{total}</b> appointments.<br/>
            <b>Metrics:</b> Completed: {completed} | Cancelled: {cancelled} | No Show: {no_show}<br/>
            <b>Completion Rate:</b> {completion_rate:.1f}%<br/>
            <b>Busiest Doctor:</b> Dr. {busiest_doc}
            """
            elements.append(Paragraph(summary_html, styles['Normal']))
            elements.append(Spacer(1, 20))

            # --- 2. SEPARATE TABLES PER APPOINTMENT TYPE ---
            if type_month_map:
                elements.append(Paragraph("<b>Monthly Breakdown by Appointment Type</b>", styles['Heading3']))
                elements.append(Spacer(1, 10))

                # Iterate through each type (sorted alphabetically)
                for type_name in sorted(type_month_map.keys()):
                    # Section Header for the Type
                    elements.append(Paragraph(f"<b>• {type_name}</b>", styles['Normal']))
                    elements.append(Spacer(1, 5))

                    # Prepare Table Data
                    t_data = [["Month", "Count"]]
                    months_dict = type_month_map[type_name]

                    # Sort months by number (January=1, Feb=2)
                    sorted_months = sorted(months_dict.keys(), key=lambda x: x[0])

                    type_total = 0
                    for m_key in sorted_months:
                        m_name = m_key[1]
                        count = months_dict[m_key]
                        type_total += count
                        t_data.append([m_name, str(count)])

                    # Add Total Row
                    t_data.append(["TOTAL", str(type_total)])

                    # Create Mini Table
                    # Narrow width since it's just Month + Count
                    t_table = Table(t_data, colWidths=[150, 80], hAlign='LEFT')

                    t_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), TEAL),  # Header BG
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),  # Header Text
                        ('GRID', (0, 0), (-1, -1), 0.5, GREY_GRID),
                        ('FONTSIZE', (0, 0), (-1, -1), 9),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('ALIGN', (1, 0), (1, -1), 'CENTER'),  # Center counts

                        # Style the TOTAL row (Last row)
                        ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
                        ('TEXTCOLOR', (0, -1), (-1, -1), colors.black),
                        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                    ]))

                    elements.append(t_table)
                    elements.append(Spacer(1, 15))  # Space between tables

                elements.append(Spacer(1, 10))

            # --- 3. DETAILED APPOINTMENT RECORDS ---
            elements.append(Paragraph("<b>Detailed Appointment Records</b>", styles['Heading3']))
            elements.append(Spacer(1, 5))

            if not appts:
                elements.append(Paragraph("No appointments found.", styles['Normal']))
            else:
                # Add "Receptionist" to header
                atable_data = [["ID", "Code", "Patient", "Doctor", "Receptionist", "Date", "Status"]]

                for a in appts:
                    status_display = str(a.get('status', '')).replace('_', ' ').upper()

                    atable_data.append([
                        str(a.get('appointment_id', '')),
                        str(a.get('appointment_code', '')),
                        str(a.get('patient_name', '')),
                        str(a.get('doctor_name', '')),
                        str(a.get('receptionist_name', '---')),  # <--- Add Data
                        str(a.get('appointment_date', '')),
                        status_display
                    ])

                # Update column widths to fit the extra column (Adjust as needed)
                # Removed 'Created' column to make space, or you can adjust widths to fit all
                col_widths = [25, 55, 80, 80, 80, 60, 70]
                at = Table(atable_data, colWidths=col_widths)
                at.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), TEAL),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('GRID', (0, 0), (-1, -1), 0.5, GREY_GRID),
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ]))
                elements.append(at)

            doc.build(elements)

            success_dialog = self.CustomSuccessDialog(self.view, year=selected_year)
            success_dialog.exec()

        except Exception as e:
            print(f"Export Report Error: {e}")
            traceback.print_exc()
            self.show_message("Error", "Export Failed.", QMessageBox.Icon.Critical)
    def logout(self):
        msg = QMessageBox(self.view)
        msg.setWindowTitle("Logout Confirmation")
        msg.setText("Are you sure you want to logout?")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)
        msg.setStyleSheet(DIALOG_STYLE)

        if msg.exec() == QMessageBox.StandardButton.Yes:
            self.view.close()
            from controllers.LoginControl import LoginController
            self.login_controller = LoginController()
            self.login_controller.show_login()

    class CustomSuccessDialog(QDialog):
        def __init__(self, parent=None, year="Report"):
            super().__init__(parent)
            self.setWindowTitle("Success")
            self.setFixedSize(300, 150)
            self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)

            # Apply strict styling here too
            self.setStyleSheet("""
                QDialog {
                    background-color: white;
                    border: 2px solid #1A535C;
                }
                QLabel {
                    background-color: white;
                    color: black;
                    font-size: 14px;
                    font-weight: 500;
                }
                QPushButton {
                    background-color: #1A535C;
                    color: white;
                    border: none;
                    padding: 8px 20px;
                    border-radius: 5px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #48757D;
                }
            """)

            layout = QVBoxLayout(self)

            title_label = QLabel("✔ PDF Report Exported Successfully!")
            title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            title_font = QFont()
            title_font.setBold(True)
            title_label.setFont(title_font)
            layout.addWidget(title_label)

            message_label = QLabel(f"Report for year {year} saved.")
            message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(message_label)

            layout.addSpacing(10)

            ok_button = QPushButton("OK")
            ok_button.clicked.connect(self.accept)

            h_layout = QHBoxLayout()
            h_layout.addStretch(1)
            h_layout.addWidget(ok_button)
            h_layout.addStretch(1)

            layout.addLayout(h_layout)