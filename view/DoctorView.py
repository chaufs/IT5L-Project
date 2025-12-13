import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFrame, QScrollArea, QStackedWidget, QDialog, QTextEdit, QGridLayout
)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt, QDate, QTime
from datetime import datetime


class AppointmentCard(QFrame):
    """Individual appointment card widget"""

    def __init__(self, appointment_data, controller):
        super().__init__()
        self.appointment_data = appointment_data
        self.controller = controller

        self.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                border: 2px solid #E0E0E0;
            }
            QFrame:hover {
                border: 2px solid #1F6F78;
            }
        """)

        self.setFixedHeight(200)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(10)

        # Appointment Code
        code_label = QLabel(f"#{appointment_data['appointment_code']}")
        code_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        code_label.setStyleSheet("color: #1F6F78;")

        # Patient Name
        name_label = QLabel(appointment_data['patient_name'])
        name_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #333;")

        # Date and Time
        appt_date = appointment_data['appointment_date']
        start_time = appointment_data['start_time']
        end_time = appointment_data['end_time']

        datetime_text = f"📅 {appt_date.strftime('%B %d, %Y') if isinstance(appt_date, datetime) else appt_date}"
        datetime_label = QLabel(datetime_text)
        datetime_label.setStyleSheet("color: #666; font-size: 12px;")

        time_text = f"🕐 {start_time[:5]} - {end_time[:5]}"
        time_label = QLabel(time_text)
        time_label.setStyleSheet("color: #666; font-size: 12px;")

        # Appointment Type
        type_label = QLabel(f"Type: {appointment_data['appointment_type']}")
        type_label.setStyleSheet("color: #666; font-size: 11px;")

        # Concern preview
        concern = appointment_data['concern']
        concern_preview = concern[:60] + "..." if len(concern) > 60 else concern
        concern_label = QLabel(f"Concern: {concern_preview}")
        concern_label.setWordWrap(True)
        concern_label.setStyleSheet("color: #888; font-size: 11px; font-style: italic;")

        # Buttons
        button_container = QHBoxLayout()
        button_container.setSpacing(10)

        view_btn = QPushButton("View Details")
        view_btn.setStyleSheet("""
            QPushButton {
                background-color: #1F6F78;
                color: white;
                border-radius: 6px;
                padding: 8px 15px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0D4F57;
            }
        """)
        view_btn.clicked.connect(self.view_details)

        approve_btn = QPushButton("✓ Approve")
        approve_btn.setStyleSheet("""
            QPushButton {
                background-color: #28A745;
                color: white;
                border-radius: 6px;
                padding: 8px 15px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        approve_btn.clicked.connect(self.approve_appointment)

        reject_btn = QPushButton("✗ Reject")
        reject_btn.setStyleSheet("""
            QPushButton {
                background-color: #DC3545;
                color: white;
                border-radius: 6px;
                padding: 8px 15px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #C82333;
            }
        """)
        reject_btn.clicked.connect(self.reject_appointment)

        button_container.addWidget(view_btn)
        button_container.addWidget(approve_btn)
        button_container.addWidget(reject_btn)

        # Add all to layout
        layout.addWidget(code_label)
        layout.addWidget(name_label)
        layout.addWidget(datetime_label)
        layout.addWidget(time_label)
        layout.addWidget(type_label)
        layout.addWidget(concern_label)
        layout.addStretch()
        layout.addLayout(button_container)

    def view_details(self):
        """Show full appointment details"""
        self.controller.view_appointment_details(self.appointment_data['appointment_id'])

    def approve_appointment(self):
        """Approve this appointment"""
        self.controller.approve_appointment(
            self.appointment_data['appointment_id'],
            self.appointment_data['appointment_code']
        )

    def reject_appointment(self):
        """Reject this appointment"""
        self.controller.reject_appointment(
            self.appointment_data['appointment_id'],
            self.appointment_data['appointment_code']
        )


class AppointmentDetailsDialog(QDialog):
    """Dialog to show full appointment details"""

    def __init__(self, appointment, parent=None):
        super().__init__(parent)
        self.appointment = appointment

        self.setWindowTitle(f"Appointment Details - {appointment['appointment_code']}")
        self.setFixedSize(600, 700)
        self.setStyleSheet("background-color: white;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Scroll area for content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none;")

        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setSpacing(15)

        # Title
        title = QLabel("Appointment Details")
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title.setStyleSheet("color: #1F6F78;")
        content_layout.addWidget(title)

        # Appointment Info
        self.add_section(content_layout, "Appointment Information", [
            ("Appointment Code", appointment['appointment_code']),
            ("Date", str(appointment['appointment_date'])),
            ("Time", f"{appointment['start_time']} - {appointment['end_time']}"),
            ("Type", appointment['appointment_type']),
            ("Duration", f"{appointment['estimated_duration']} minutes"),
            ("Status", appointment['status'].upper())
        ])

        # Patient Info
        self.add_section(content_layout, "Patient Information", [
            ("Patient Code", appointment['patient_code']),
            ("Name", appointment['patient_full_name']),
            ("Age", str(appointment['patient_age'])),
            ("Gender", appointment['patient_gender']),
            ("Phone", appointment['patient_phone']),
            ("Email", appointment['patient_email'] or "N/A"),
            ("Address", appointment['patient_address'])
        ])

        # Concern
        concern_label = QLabel("Chief Complaint / Concern:")
        concern_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        concern_label.setStyleSheet("color: #333;")
        content_layout.addWidget(concern_label)

        concern_text = QTextEdit()
        concern_text.setPlainText(appointment['concern'])
        concern_text.setReadOnly(True)
        concern_text.setFixedHeight(100)
        concern_text.setStyleSheet("""
            QTextEdit {
                background-color: #F5F5F5;
                border: 1px solid #DDD;
                border-radius: 8px;
                padding: 10px;
                font-size: 12px;
            }
        """)
        content_layout.addWidget(concern_text)

        # Remarks (if any)
        if appointment.get('remarks'):
            remarks_label = QLabel("Remarks:")
            remarks_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
            remarks_label.setStyleSheet("color: #333;")
            content_layout.addWidget(remarks_label)

            remarks_text = QTextEdit()
            remarks_text.setPlainText(appointment['remarks'])
            remarks_text.setReadOnly(True)
            remarks_text.setFixedHeight(80)
            remarks_text.setStyleSheet("""
                QTextEdit {
                    background-color: #F5F5F5;
                    border: 1px solid #DDD;
                    border-radius: 8px;
                    padding: 10px;
                    font-size: 12px;
                }
            """)
            content_layout.addWidget(remarks_text)

        content_layout.addStretch()

        scroll.setWidget(content_widget)
        layout.addWidget(scroll)

        # Close button
        close_btn = QPushButton("Close")
        close_btn.setFixedHeight(45)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #1F6F78;
                color: white;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0D4F57;
            }
        """)
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

    def add_section(self, layout, title, fields):
        """Add a section with title and fields"""
        section_title = QLabel(title)
        section_title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        section_title.setStyleSheet("color: #1F6F78; margin-top: 10px;")
        layout.addWidget(section_title)

        grid = QGridLayout()
        grid.setSpacing(12)

        for i, (label_text, value_text) in enumerate(fields):
            label = QLabel(f"{label_text}:")
            label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
            label.setStyleSheet("color: #666;")

            value = QLabel(str(value_text))
            value.setFont(QFont("Arial", 11))
            value.setStyleSheet("color: #333;")
            value.setWordWrap(True)

            grid.addWidget(label, i, 0, Qt.AlignmentFlag.AlignTop)
            grid.addWidget(value, i, 1)

        layout.addLayout(grid)


class DoctorDashboard(QWidget):
    def __init__(self, fullname, user_id):
        super().__init__()

        self.doctor_name = fullname
        self.doctor_id = user_id
        self.controller = None

        print(f"Loaded doctor: {fullname}, ID: {user_id}")

        self.setWindowTitle("Doctor Dashboard")
        self.showMaximized()

        QApplication.instance().setFont(QFont("Arial", 11))
        self.setStyleSheet("background-color: white;")

        # Main layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Left sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)

        # Stacked widget for pages
        self.pages = QStackedWidget()
        main_layout.addWidget(self.pages)

        # Create pages
        self.dashboard_page = self.create_dashboard_page()
        self.appointments_page = self.create_appointments_page()

        self.pages.addWidget(self.dashboard_page)
        self.pages.addWidget(self.appointments_page)

        # Set default page
        self.pages.setCurrentWidget(self.dashboard_page)

    def create_sidebar(self):
        """Create sidebar with navigation"""
        sidebar = QFrame()
        sidebar.setFixedWidth(260)
        sidebar.setStyleSheet("background-color: #1F6F78;")

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(30, 30, 30, 30)
        side_layout.setSpacing(15)
        side_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Logo placeholder
        logo = QLabel()
        logo.setFixedSize(60, 60)
        logo_pixmap = QPixmap(60, 60)
        logo_pixmap.fill(Qt.GlobalColor.transparent)
        logo.setPixmap(logo_pixmap)
        logo.setStyleSheet("border-radius: 30px; background: rgba(255,255,255,0.15);")
        side_layout.addWidget(logo)

        # Doctor name
        name_label = QLabel(f"Dr. {self.doctor_name}")
        name_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        name_label.setStyleSheet("color: white;")
        name_label.setWordWrap(True)
        side_layout.addWidget(name_label)

        # Navigation buttons
        self.btn_dashboard = QPushButton("Dashboard")
        self.btn_appointments = QPushButton("Appointments")

        button_style = """
            QPushButton {
                background-color: transparent;
                color: white;
                border-radius: 12px;
                font-size: 14px;
                text-align: left;
                padding: 15px;
                padding-left: 16px;
            }
            QPushButton:hover {
                background-color: rgba(255,255,255,0.1);
            }
            QPushButton:checked {
                background-color: #0D4F57;
            }
        """

        self.btn_dashboard.setCheckable(True)
        self.btn_appointments.setCheckable(True)
        self.btn_dashboard.setAutoExclusive(True)
        self.btn_appointments.setAutoExclusive(True)
        self.btn_dashboard.setChecked(True)

        self.btn_dashboard.setStyleSheet(button_style)
        self.btn_appointments.setStyleSheet(button_style)

        self.btn_dashboard.clicked.connect(lambda: self.pages.setCurrentWidget(self.dashboard_page))
        self.btn_appointments.clicked.connect(lambda: self.switch_to_appointments())

        side_layout.addWidget(self.btn_dashboard)
        side_layout.addWidget(self.btn_appointments)
        side_layout.addStretch()

        return sidebar

    def create_dashboard_page(self):
        """Create dashboard page with statistics and pending appointments"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(50, 40, 50, 40)
        layout.setSpacing(20)

        # Title
        title = QLabel(f"Hello Dr. {self.doctor_name}")
        title.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        title.setStyleSheet("color: #1F6F78;")
        layout.addWidget(title)

        # Statistics cards
        stats_label = QLabel("Statistics")
        stats_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        stats_label.setStyleSheet("color: #333;")
        layout.addWidget(stats_label)

        # Stats cards row
        stats_row = QHBoxLayout()
        stats_row.setSpacing(20)

        self.pending_card = self.create_stat_card("0", "Pending Requests", "#FFA500")
        self.approved_card = self.create_stat_card("0", "Approved", "#28A745")
        self.today_card = self.create_stat_card("0", "Today's Appointments", "#1F6F78")

        stats_row.addWidget(self.pending_card)
        stats_row.addWidget(self.approved_card)
        stats_row.addWidget(self.today_card)
        stats_row.addStretch()

        layout.addLayout(stats_row)

        # Pending appointments section
        pending_label = QLabel("Pending Appointment Requests")
        pending_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        pending_label.setStyleSheet("color: #333; margin-top: 20px;")
        layout.addWidget(pending_label)

        # Scroll area for pending appointments
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background-color: transparent;")

        self.pending_container = QWidget()
        self.pending_layout = QVBoxLayout(self.pending_container)
        self.pending_layout.setSpacing(15)
        self.pending_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll.setWidget(self.pending_container)
        layout.addWidget(scroll)

        return page

    def create_stat_card(self, value, label, color):
        """Create a statistics card"""
        card = QFrame()
        card.setFixedSize(250, 120)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 12px;
            }}
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 15, 20, 15)

        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 32, QFont.Weight.Bold))
        value_label.setStyleSheet("color: white;")
        value_label.setObjectName("stat_value")

        text_label = QLabel(label)
        text_label.setFont(QFont("Arial", 12))
        text_label.setStyleSheet("color: white;")
        text_label.setWordWrap(True)

        card_layout.addWidget(value_label)
        card_layout.addWidget(text_label)
        card_layout.addStretch()

        return card

    def create_appointments_page(self):
        """Create appointments list page"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(50, 40, 50, 40)
        layout.setSpacing(20)

        # Title
        title = QLabel("All Appointments")
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        title.setStyleSheet("color: #1F6F78;")
        layout.addWidget(title)

        # Filter buttons
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)

        self.btn_all = QPushButton("All")
        self.btn_pending = QPushButton("Pending")
        self.btn_approved = QPushButton("Approved")
        self.btn_rejected = QPushButton("Rejected")

        filter_style = """
            QPushButton {
                background-color: #E0E0E0;
                color: #333;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #D0D0D0;
            }
            QPushButton:checked {
                background-color: #1F6F78;
                color: white;
            }
        """

        for btn in [self.btn_all, self.btn_pending, self.btn_approved, self.btn_rejected]:
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setStyleSheet(filter_style)

        self.btn_all.setChecked(True)

        self.btn_all.clicked.connect(lambda: self.filter_appointments(None))
        self.btn_pending.clicked.connect(lambda: self.filter_appointments('pending'))
        self.btn_approved.clicked.connect(lambda: self.filter_appointments('approved'))
        self.btn_rejected.clicked.connect(lambda: self.filter_appointments('rejected'))

        filter_layout.addWidget(self.btn_all)
        filter_layout.addWidget(self.btn_pending)
        filter_layout.addWidget(self.btn_approved)
        filter_layout.addWidget(self.btn_rejected)
        filter_layout.addStretch()

        layout.addLayout(filter_layout)

        # Scroll area for appointments list
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background-color: transparent;")

        self.appointments_container = QWidget()
        self.appointments_layout = QVBoxLayout(self.appointments_container)
        self.appointments_layout.setSpacing(10)
        self.appointments_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll.setWidget(self.appointments_container)
        layout.addWidget(scroll)

        return page

    def set_controller(self, controller):
        """Set the controller and load initial data"""
        self.controller = controller
        self.refresh_dashboard()

    def refresh_dashboard(self):
        """Refresh dashboard with latest data"""
        if self.controller:
            self.controller.load_pending_appointments()
            self.controller.load_dashboard_stats()

    def switch_to_appointments(self):
        """Switch to appointments page and load data"""
        self.pages.setCurrentWidget(self.appointments_page)
        if self.controller:
            self.controller.load_all_appointments()

    def filter_appointments(self, status):
        """Filter appointments by status"""
        if self.controller:
            self.controller.load_all_appointments(status)

    def display_pending_appointments(self, appointments):
        """Display pending appointments as cards"""
        # Clear existing cards
        while self.pending_layout.count():
            item = self.pending_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not appointments:
            no_appts_label = QLabel("No pending appointments")
            no_appts_label.setStyleSheet("color: #888; font-size: 14px; font-style: italic;")
            self.pending_layout.addWidget(no_appts_label)
        else:
            for appt in appointments:
                card = AppointmentCard(appt, self.controller)
                self.pending_layout.addWidget(card)

        self.pending_layout.addStretch()

    def display_all_appointments(self, appointments):
        """Display all appointments in list format"""
        # Clear existing items
        while self.appointments_layout.count():
            item = self.appointments_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not appointments:
            no_appts_label = QLabel("No appointments found")
            no_appts_label.setStyleSheet("color: #888; font-size: 14px; font-style: italic;")
            self.appointments_layout.addWidget(no_appts_label)
        else:
            for appt in appointments:
                appt_row = self.create_appointment_row(appt)
                self.appointments_layout.addWidget(appt_row)

        self.appointments_layout.addStretch()

    def create_appointment_row(self, appointment):
        """Create a row for appointment list"""
        row = QFrame()
        row.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                padding: 15px;
            }
            QFrame:hover {
                border: 1px solid #1F6F78;
            }
        """)
        row.setFixedHeight(100)

        layout = QHBoxLayout(row)
        layout.setContentsMargins(15, 10, 15, 10)

        # Left side - info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)

        code_label = QLabel(appointment['appointment_code'])
        code_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        code_label.setStyleSheet("color: #1F6F78;")

        name_label = QLabel(appointment['patient_name'])
        name_label.setFont(QFont("Arial", 13, QFont.Weight.Bold))

        date_label = QLabel(
            f"{appointment['appointment_date']} | {appointment['start_time'][:5]} - {appointment['end_time'][:5]}")
        date_label.setStyleSheet("color: #666; font-size: 11px;")

        type_label = QLabel(appointment['appointment_type'])
        type_label.setStyleSheet("color: #888; font-size: 10px;")

        info_layout.addWidget(code_label)
        info_layout.addWidget(name_label)
        info_layout.addWidget(date_label)
        info_layout.addWidget(type_label)

        layout.addLayout(info_layout)
        layout.addStretch()

        # Status badge
        status = appointment['status']
        status_colors = {
            'pending': '#FFA500',
            'approved': '#28A745',
            'rejected': '#DC3545'
        }

        status_label = QLabel(status.upper())
        status_label.setFixedSize(90, 30)
        status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status_label.setStyleSheet(f"""
            background-color: {status_colors.get(status, '#888')};
            color: white;
            border-radius: 6px;
            font-size: 10px;
            font-weight: bold;
        """)

        layout.addWidget(status_label)

        # View button
        view_btn = QPushButton("View")
        view_btn.setFixedSize(70, 35)
        view_btn.setStyleSheet("""
            QPushButton {
                background-color: #1F6F78;
                color: white;
                border-radius: 6px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #0D4F57;
            }
        """)
        view_btn.clicked.connect(
            lambda: self.controller.view_appointment_details(appointment['appointment_id'])
        )

        layout.addWidget(view_btn)

        return row

    def update_dashboard_stats(self, stats):
        """Update dashboard statistics"""
        # Update stat cards
        pending_label = self.pending_card.findChild(QLabel, "stat_value")
        if pending_label:
            pending_label.setText(str(stats['pending']))

        approved_label = self.approved_card.findChild(QLabel, "stat_value")
        if approved_label:
            approved_label.setText(str(stats['approved']))

        today_label = self.today_card.findChild(QLabel, "stat_value")
        if today_label:
            today_label.setText(str(stats['today_appointments']))

    def show_appointment_details(self, appointment):
        """Show appointment details dialog"""
        dialog = AppointmentDetailsDialog(appointment, self)
        dialog.exec()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DoctorDashboard("Test Doctor", 2)
    window.show()
    sys.exit(app.exec())