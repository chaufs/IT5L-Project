from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QPushButton, QLabel, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QFrame, QLineEdit, QTextEdit, QDateEdit, QTimeEdit,
    QComboBox, QScrollArea, QMessageBox, QGridLayout
)

from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt, QDate, QTime
from PyQt6.QtCharts import QChart, QChartView, QPieSeries
from PyQt6.QtCore import pyqtSignal
import os


class ClickableStatCard(QFrame):
    """Clickable statistics card that emits signal when clicked"""
    clicked = pyqtSignal()

    def __init__(self, value, label, color):
        super().__init__()
        self.setFixedSize(280, 130)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 12px;
            }}
            QFrame:hover {{
                background-color: {self.darken_color(color)};
                cursor: pointer;
            }}
        """)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        card_layout = QVBoxLayout(self)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(10)

        self.value_label = QLabel(value)
        self.value_label.setFont(QFont("Arial", 36, QFont.Weight.Bold))
        self.value_label.setStyleSheet("color: white;")
        self.value_label.setObjectName("stat_value")

        text_label = QLabel(label)
        text_label.setFont(QFont("Arial", 13))
        text_label.setStyleSheet("color: white;")
        text_label.setWordWrap(True)

        card_layout.addWidget(self.value_label)
        card_layout.addWidget(text_label)
        card_layout.addStretch()

    def darken_color(self, color):
        """Darken hex color for hover effect"""
        if color == "#1A535C":
            return "#0D4F57"
        return color

    def mousePressEvent(self, event):
        """Emit clicked signal when card is clicked"""
        self.clicked.emit()
        super().mousePressEvent(event)

    def update_value(self, value):
        """Update the value displayed on the card"""
        self.value_label.setText(str(value))



class DashboardWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.controller = None  # Will be set after initialization

        self.setWindowTitle("Receptionist Dashboard")
        self.showFullScreen()
        self.setStyleSheet("background-color: #E7F0EF;")

        # =======================
        # MAIN LAYOUT CONTAINER
        # =======================
        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # =======================
        # LEFT SIDEBAR
        # =======================
        sidebar = QFrame()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("background-color: #1A535C;")
        side_layout = QVBoxLayout(sidebar)
        side_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        side_layout.setSpacing(15)
        side_layout.setContentsMargins(20, 30, 20, 30)

        # LOGO
        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_path = "images/LOGO.png"

        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            pixmap = pixmap.scaled(
                80, 80,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            logo_label.setPixmap(pixmap)
        else:
            logo_label.setText("LOGO")
            logo_label.setStyleSheet("color: white; font-size: 22px;")

        side_layout.addWidget(logo_label)

        # Receptionist name
        name_label = QLabel("Receptionist")
        name_label.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        name_label.setStyleSheet("color: white;")
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side_layout.addWidget(name_label)

        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: rgba(255,255,255,0.2);")
        separator.setFixedHeight(2)
        side_layout.addWidget(separator)

        # BUTTON STYLE
        btn_style = """
            QPushButton {
                background-color: transparent;
                color: white;
                font-size: 15px;
                border-radius: 10px;
                padding: 15px;
                text-align: left;
                padding-left: 20px;
            }
            QPushButton:hover {
                background-color: rgba(255,255,255,0.1);
            }
            QPushButton:checked {
                background-color: #062E32;
                font-weight: bold;
            }
        """

        # SIDEBAR BUTTONS
        self.btn_dashboard = QPushButton(" Dashboard")
        self.btn_make_appointment = QPushButton(" Make Appointment")

        # Make them toggle buttons
        for btn in (self.btn_dashboard, self.btn_make_appointment):
            btn.setCheckable(True)
            btn.setStyleSheet(btn_style)

        # Ensure only ONE is active
        self.btn_dashboard.setAutoExclusive(True)
        self.btn_make_appointment.setAutoExclusive(True)

        # Default selected
        self.btn_dashboard.setChecked(True)

        side_layout.addWidget(self.btn_dashboard)
        side_layout.addWidget(self.btn_make_appointment)
        side_layout.addStretch()

        # LOGOUT BUTTON
        self.btn_logout = QPushButton(" Logout")
        self.btn_logout.setStyleSheet("""
            QPushButton {
                background-color: #red;
                color: white;
                font-size: 20px;
                border-radius: 10px;
                padding: 10px;
                font-weight: bold
        
            }
            QPushButton:hover {
                background-color: rgba(255,255,255,0.1);
            }
        """)
        self.btn_logout.clicked.connect(self.logout)
        side_layout.addWidget(self.btn_logout)

        main_layout.addWidget(sidebar)

        # =======================
        # STACKED PAGES
        # =======================
        self.pages = QStackedWidget()
        main_layout.addWidget(self.pages)

        # ADD PAGES
        self.dashboard_page = self.create_dashboard_page()
        self.appointment_page = self.create_make_appointment_page()

        self.pages.addWidget(self.dashboard_page)
        self.pages.addWidget(self.appointment_page)

        # BUTTON CONNECTIONS
        self.btn_dashboard.clicked.connect(
            lambda: self.switch_to_dashboard()
        )
        self.btn_make_appointment.clicked.connect(
            lambda: self.pages.setCurrentWidget(self.appointment_page)
        )

    def set_controller(self, controller):
        """Set the controller and load initial data"""
        self.controller = controller
        try:
            # Load doctors and appointment types from database
            self.controller.load_doctors()
            self.controller.load_appointment_types()
            # Load dashboard stats
            self.controller.load_dashboard_stats()
            # Load all appointments by default
            self.controller.load_appointments('all')
        except Exception as e:
            print(f"Error loading data: {e}")
            import traceback
            traceback.print_exc()

    def switch_to_dashboard(self):
        """Switch to dashboard and refresh stats"""
        self.pages.setCurrentWidget(self.dashboard_page)
        if self.controller:
            self.controller.load_dashboard_stats()

    def logout(self):
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Confirm Logout")
        msg_box.setText("Are you sure you want to logout?")
        msg_box.setStandardButtons(
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        msg_box.setDefaultButton(QMessageBox.StandardButton.No)

# Style the message box
        msg_box.setStyleSheet("""
        QMessageBox {
            background-color: #white;
        }
        QMessageBox QLabel {
            color: black;
            font-size: 14px;
            min-width: 300px;
        }
        QPushButton {
            background-color: #0d7377;
            color: white;
            border: none;
            padding: 8px 20px;
            border-radius: 4px;
            font-weight: bold;
            min-width: 80px;
        }
        QPushButton:hover {
            background-color: #14a085;
        }
        QPushButton:pressed {
            background-color: #0a5f63;
        }
        """)

        reply = msg_box.exec()

        if reply == QMessageBox.StandardButton.Yes:
            self.close()
        # Show login window
        from view.loginWindow import LoginWindow
        from controllers.LoginControl import LoginController

        login_controller = LoginController()
        login_controller.show_login()

    # ===============================================
    # DASHBOARD PAGE
    # ===============================================
    def create_dashboard_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(25)

        # TITLE
        title = QLabel("Dashboard Overview")
        title.setFont(QFont("Arial", 26, QFont.Weight.Bold))
        title.setStyleSheet("color: #1A535C;")
        layout.addWidget(title)

        # STATISTICS CARDS ROW - Using clickable cards
        stats_row = QHBoxLayout()
        stats_row.setSpacing(20)

        # Create clickable stat cards
        self.total_card = ClickableStatCard("0", "Total Appointments", "#1A535C")
        self.pending_card = ClickableStatCard("0", "Pending", "#1A535C")
        self.today_card = ClickableStatCard("0", "Today's Appointments", "#1A535C")

        # Connect click signals to filter methods
        self.total_card.clicked.connect(self.on_total_card_clicked)
        self.pending_card.clicked.connect(self.on_pending_card_clicked)
        self.today_card.clicked.connect(self.on_today_card_clicked)

        stats_row.addWidget(self.total_card)
        stats_row.addWidget(self.pending_card)
        stats_row.addWidget(self.today_card)
        stats_row.addStretch()

        layout.addLayout(stats_row)

        # Filter indicator label
        self.filter_label = QLabel("Showing: All Appointments")
        self.filter_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        self.filter_label.setStyleSheet("color: #1A535C; margin-top: 10px;")
        layout.addWidget(self.filter_label)

        # APPOINTMENTS DISPLAY AREA (the big white box)
        appointments_frame = QFrame()
        appointments_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
            }
        """)
        appointments_frame.setMinimumHeight(400)

        appointments_main_layout = QVBoxLayout(appointments_frame)
        appointments_main_layout.setContentsMargins(0, 0, 0, 0)

        # Scroll area for appointments
        appointments_scroll = QScrollArea()
        appointments_scroll.setWidgetResizable(True)
        appointments_scroll.setStyleSheet("border: none; background-color: transparent;")

        self.appointments_container = QWidget()
        self.appointments_layout = QVBoxLayout(self.appointments_container)
        self.appointments_layout.setSpacing(12)
        self.appointments_layout.setContentsMargins(20, 20, 20, 20)
        self.appointments_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Initial placeholder
        self.appointments_placeholder = QLabel("Click on a stat card above to view appointments")
        self.appointments_placeholder.setStyleSheet("color: #888; font-size: 14px; font-style: italic;")
        self.appointments_placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.appointments_layout.addWidget(self.appointments_placeholder)

        appointments_scroll.setWidget(self.appointments_container)
        appointments_main_layout.addWidget(appointments_scroll)

        layout.addWidget(appointments_frame)

        # Quick Actions Section
        actions_label = QLabel("Quick Actions")
        actions_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        actions_label.setStyleSheet("color: #1A535C; margin-top: 20px;")
        layout.addWidget(actions_label)

        # Quick action buttons
        actions_row = QHBoxLayout()
        actions_row.setSpacing(15)

        new_appt_btn = QPushButton("➕ New Appointment")
        new_appt_btn.setFixedSize(200, 60)
        new_appt_btn.setStyleSheet("""
            QPushButton {
                background-color: #1A535C;
                color: white;
                border-radius: 10px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0D4F57;
            }
        """)
        new_appt_btn.clicked.connect(lambda: self.btn_make_appointment.click())

        actions_row.addWidget(new_appt_btn)
        actions_row.addStretch()

        layout.addLayout(actions_row)
        layout.addStretch()

        return page

    def create_stat_card(self, value, label, color):
        """Create a statistics card"""
        card = QFrame()
        card.setFixedSize(280, 130)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 12px;
            }}
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(10)

        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 36, QFont.Weight.Bold))
        value_label.setStyleSheet("color: white;")
        value_label.setObjectName("stat_value")

        text_label = QLabel(label)
        text_label.setFont(QFont("Arial", 13))
        text_label.setStyleSheet("color: white;")
        text_label.setWordWrap(True)

        card_layout.addWidget(value_label)
        card_layout.addWidget(text_label)
        card_layout.addStretch()

        return card

    def update_dashboard_stats(self, stats):
        """Update dashboard statistics"""
        # Find and update the value labels in each card
        total_value = self.total_card.findChild(QLabel, "stat_value")
        if total_value:
            total_value.setText(str(stats.get('total_appointments', 0)))

        pending_value = self.pending_card.findChild(QLabel, "stat_value")
        if pending_value:
            pending_value.setText(str(stats.get('pending_appointments', 0)))

        today_value = self.today_card.findChild(QLabel, "stat_value")
        if today_value:
            today_value.setText(str(stats.get('today_appointments', 0)))

    # ===============================================
    # MAKE APPOINTMENT PAGE (IMPROVED & COMPACT)
    # ===============================================
    def create_make_appointment_page(self):
        page = QWidget()

        # Create scroll area for the form
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background-color: transparent;")

        scroll_content = QWidget()
        layout = QVBoxLayout(scroll_content)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(20)

        # TITLE
        title = QLabel("Create New Appointment")
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        title.setStyleSheet("color: #1A535C;")
        layout.addWidget(title)

        # FORM CONTAINER - More Compact
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                padding: 15px;
            }
        """)
        form_layout = QGridLayout(form_frame)
        form_layout.setSpacing(12)
        form_layout.setContentsMargins(25, 25, 25, 25)

        # Compact input style
        input_style = """
            QLineEdit, QDateEdit, QTimeEdit, QComboBox, QTextEdit {
                background-color: #F8F9FA;
                border: 1px solid #DDD;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
                color: #333;
            }
            QLineEdit:focus, QDateEdit:focus, QTimeEdit:focus, QComboBox:focus, QTextEdit:focus {
                border: 2px solid #1A535C;
            }
        """

        combo_style = """
            QComboBox {
                background-color: #F8F9FA;
                border: 1px solid #DDD;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
                color: #333;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                color: #333;
                selection-background-color: #1A535C;
                selection-color: white;
                padding: 5px;
                border: 1px solid #CCC;
            }
        """

        label_style = """
            QLabel {
                color: #1A535C;
                font-size: 13px;
                font-weight: bold;
            }
        """

        calendar_style = """
            QDateEdit, QTimeEdit {
                background-color: #F8F9FA;
                border: 2px solid white;
                border-radius: 6px;
                padding: 10px 12px;
                font-size: 15px;
                color: #333;
            }
            QCalendarWidget {
                background: white;
                border: 1px solid #d9d9d9;
            }
            QCalendarWidget QToolButton {
                background: transparent;
                color: #333;
                font-size: 13px;
                border: none;
            }
            QCalendarWidget QAbstractItemView {
                background: white;
                color: #333;
                selection-background-color: #1A535C;
                selection-color: white;
            }
        """

        row = 0
        input_height = 38

        # Section 1: Patient Information
        section1_label = QLabel("Patient Information")
        section1_label.setFont(QFont("Arial", 15, QFont.Weight.Bold))
        section1_label.setStyleSheet("color: #1A535C; margin-top: 10px;")
        form_layout.addWidget(section1_label, row, 0, 1, 4)
        row += 1

        # FIRST NAME & MIDDLE NAME
        lbl_firstname = QLabel("First Name *")
        lbl_firstname.setStyleSheet(label_style)
        self.input_firstname = QLineEdit()
        self.input_firstname.setPlaceholderText("Enter first name")
        self.input_firstname.setStyleSheet(input_style)
        self.input_firstname.setFixedHeight(input_height)
        form_layout.addWidget(lbl_firstname, row, 0)
        form_layout.addWidget(self.input_firstname, row, 1)

        lbl_middlename = QLabel("Middle Name")
        lbl_middlename.setStyleSheet(label_style)
        self.input_middlename = QLineEdit()
        self.input_middlename.setPlaceholderText("Middle name")
        self.input_middlename.setStyleSheet(input_style)
        self.input_middlename.setFixedHeight(input_height)
        form_layout.addWidget(lbl_middlename, row, 2)
        form_layout.addWidget(self.input_middlename, row, 3)
        row += 1

        # LAST NAME & AGE
        lbl_lastname = QLabel("Last Name *")
        lbl_lastname.setStyleSheet(label_style)
        self.input_lastname = QLineEdit()
        self.input_lastname.setPlaceholderText("Enter last name")
        self.input_lastname.setStyleSheet(input_style)
        self.input_lastname.setFixedHeight(input_height)
        form_layout.addWidget(lbl_lastname, row, 0)
        form_layout.addWidget(self.input_lastname, row, 1)

        lbl_age = QLabel("Age *")
        lbl_age.setStyleSheet(label_style)
        self.input_age = QLineEdit()
        self.input_age.setPlaceholderText("Age")
        self.input_age.setStyleSheet(input_style)
        self.input_age.setFixedHeight(input_height)
        form_layout.addWidget(lbl_age, row, 2)
        form_layout.addWidget(self.input_age, row, 3)
        row += 1

        # BIRTHDATE & GENDER
        lbl_birthdate = QLabel("Birthdate *")
        lbl_birthdate.setStyleSheet(label_style)
        self.input_birthdate = QDateEdit()
        self.input_birthdate.setCalendarPopup(True)
        self.input_birthdate.setDate(QDate.currentDate())
        self.input_birthdate.setDisplayFormat("MM/dd/yyyy")
        self.input_birthdate.setStyleSheet(calendar_style)
        self.input_birthdate.setFixedHeight(input_height)
        form_layout.addWidget(lbl_birthdate, row, 0)
        form_layout.addWidget(self.input_birthdate, row, 1)

        lbl_gender = QLabel("Gender *")
        lbl_gender.setStyleSheet(label_style)
        self.input_gender = QComboBox()
        self.input_gender.addItems(["Select Gender", "Male", "Female", "Other"])
        self.input_gender.setStyleSheet(combo_style)
        self.input_gender.setFixedHeight(input_height)
        form_layout.addWidget(lbl_gender, row, 2)
        form_layout.addWidget(self.input_gender, row, 3)
        row += 1

        # PHONE & EMAIL
        lbl_phone = QLabel("Phone Number *")
        lbl_phone.setStyleSheet(label_style)
        self.input_phone = QLineEdit()
        self.input_phone.setPlaceholderText("09XX-XXX-XXXX")
        self.input_phone.setStyleSheet(input_style)
        self.input_phone.setFixedHeight(input_height)
        form_layout.addWidget(lbl_phone, row, 0)
        form_layout.addWidget(self.input_phone, row, 1)

        lbl_email = QLabel("Email")
        lbl_email.setStyleSheet(label_style)
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("email@example.com")
        self.input_email.setStyleSheet(input_style)
        self.input_email.setFixedHeight(input_height)
        form_layout.addWidget(lbl_email, row, 2)
        form_layout.addWidget(self.input_email, row, 3)
        row += 1

        # ADDRESS
        lbl_address = QLabel("Address *")
        lbl_address.setStyleSheet(label_style)
        form_layout.addWidget(lbl_address, row, 0)
        self.input_address = QLineEdit()
        self.input_address.setPlaceholderText("Complete address")
        self.input_address.setStyleSheet(input_style)
        self.input_address.setFixedHeight(input_height)
        form_layout.addWidget(self.input_address, row, 1, 1, 3)
        row += 1

        # Section 2: Appointment Details
        section2_label = QLabel("Appointment Details")
        section2_label.setFont(QFont("Arial", 15, QFont.Weight.Bold))
        section2_label.setStyleSheet("color: #1A535C; margin-top: 15px;")
        form_layout.addWidget(section2_label, row, 0, 1, 4)
        row += 1

        # APPOINTMENT DATE & DOCTOR
        lbl_appt_date = QLabel("Appointment Date *")
        lbl_appt_date.setStyleSheet(label_style)
        self.input_appt_date = QDateEdit()
        self.input_appt_date.setCalendarPopup(True)
        self.input_appt_date.setDate(QDate.currentDate())
        self.input_appt_date.setDisplayFormat("MM/dd/yyyy")
        self.input_appt_date.setStyleSheet(calendar_style)
        self.input_appt_date.setFixedHeight(input_height)
        form_layout.addWidget(lbl_appt_date, row, 0)
        form_layout.addWidget(self.input_appt_date, row, 1)

        lbl_doctor = QLabel("Select Doctor *")
        lbl_doctor.setStyleSheet(label_style)
        self.input_doctor = QComboBox()
        self.input_doctor.addItem("Select Doctor", None)
        self.input_doctor.setStyleSheet(combo_style)
        self.input_doctor.setFixedHeight(input_height)
        form_layout.addWidget(lbl_doctor, row, 2)
        form_layout.addWidget(self.input_doctor, row, 3)
        row += 1

        # APPOINTMENT TIME
        lbl_appt_time = QLabel("Time *")
        lbl_appt_time.setStyleSheet(label_style)

        time_container = QWidget()
        time_layout = QHBoxLayout(time_container)
        time_layout.setContentsMargins(0, 0, 0, 0)
        time_layout.setSpacing(8)

        self.input_appt_time_start = QTimeEdit()
        self.input_appt_time_start.setTime(QTime.currentTime())
        self.input_appt_time_start.setDisplayFormat("hh:mm AP")
        self.input_appt_time_start.setStyleSheet(calendar_style)
        self.input_appt_time_start.setFixedHeight(input_height)
        self.input_appt_time_start.timeChanged.connect(self.auto_calculate_end_time)

        time_separator = QLabel("to")
        time_separator.setStyleSheet("color: #666; font-size: 12px;")

        self.input_appt_time_end = QTimeEdit()
        end_time = QTime.currentTime().addSecs(3600)
        self.input_appt_time_end.setTime(end_time)
        self.input_appt_time_end.setDisplayFormat("hh:mm AP")
        self.input_appt_time_end.setStyleSheet(calendar_style)
        self.input_appt_time_end.setFixedHeight(input_height)

        time_layout.addWidget(self.input_appt_time_start)
        time_layout.addWidget(time_separator)
        time_layout.addWidget(self.input_appt_time_end)

        form_layout.addWidget(lbl_appt_time, row, 0)
        form_layout.addWidget(time_container, row, 1)

        # APPOINTMENT TYPE
        lbl_appt_type = QLabel("Appointment Type *")
        lbl_appt_type.setStyleSheet(label_style)
        self.input_appt_type = QComboBox()
        self.input_appt_type.addItem("Select Type", None)
        self.input_appt_type.setStyleSheet(combo_style)
        self.input_appt_type.setFixedHeight(input_height)
        form_layout.addWidget(lbl_appt_type, row, 2)
        form_layout.addWidget(self.input_appt_type, row, 3)
        row += 1

        # CONCERN / REASON
        lbl_concern = QLabel("Reason for Visit *")
        lbl_concern.setStyleSheet(label_style)
        form_layout.addWidget(lbl_concern, row, 0, Qt.AlignmentFlag.AlignTop)

        self.input_concern = QTextEdit()
        self.input_concern.setPlaceholderText("Describe the reason for the appointment...")
        self.input_concern.setStyleSheet(input_style)
        self.input_concern.setFixedHeight(80)
        form_layout.addWidget(self.input_concern, row, 1, 1, 3)
        row += 1

        layout.addWidget(form_frame)

        # BUTTONS CONTAINER
        button_container = QHBoxLayout()
        button_container.setSpacing(12)

        # CLEAR BUTTON
        clear_btn = QPushButton("Clear Form")
        clear_btn.setFixedSize(140, 45)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #6C757D;
                color: white;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5A6268;
            }
        """)
        clear_btn.clicked.connect(self.clear_form)

        # SUBMIT BUTTON
        submit_btn = QPushButton("Submit Appointment")
        submit_btn.setFixedSize(180, 45)
        submit_btn.setStyleSheet("""
            QPushButton {
                background-color: #1A535C;
                color: white;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0D4F57;
            }
        """)
        submit_btn.clicked.connect(self.handle_submit)

        button_container.addStretch()
        button_container.addWidget(clear_btn)
        button_container.addWidget(submit_btn)
        button_container.addStretch()

        layout.addLayout(button_container)
        layout.addStretch()

        scroll.setWidget(scroll_content)

        # Set scroll as the main page widget
        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

        return page

    def handle_submit(self):
        """Handle submit button click - delegate to controller"""
        if self.controller:
            self.controller.submit_appointment
        else:
            QMessageBox.warning(
                self,
                "Error",
                "Controller not initialized!"
            )

    def auto_calculate_end_time(self):
        """Automatically calculate end time based on appointment type duration"""
        if not hasattr(self, 'input_appt_type') or not hasattr(self, 'input_appt_time_start'):
            return

        # Get selected appointment type data (contains duration)
        type_data = self.input_appt_type.currentData()

        if type_data and isinstance(type_data, dict):
            duration_minutes = type_data.get('duration', 60)
        else:
            # Default to 60 minutes if no type selected
            duration_minutes = 60

        # Get start time and add duration
        start_time = self.input_appt_time_start.time()
        end_time = start_time.addSecs(duration_minutes * 60)

        # Update end time
        self.input_appt_time_end.setTime(end_time)

    def clear_form(self):
        """Clear all form fields"""
        self.input_firstname.clear()
        self.input_middlename.clear()
        self.input_lastname.clear()
        self.input_age.clear()
        self.input_birthdate.setDate(QDate.currentDate())
        self.input_gender.setCurrentIndex(0)
        self.input_phone.clear()
        self.input_email.clear()
        self.input_address.clear()
        self.input_appt_date.setDate(QDate.currentDate())
        self.input_appt_time_start.setTime(QTime.currentTime())
        self.input_appt_time_end.setTime(QTime.currentTime().addSecs(3600))
        self.input_doctor.setCurrentIndex(0)
        self.input_appt_type.setCurrentIndex(0)
        self.input_concern.clear()

    def on_total_card_clicked(self):
        """Handle click on Total Appointments card"""
        if self.controller:
            self.filter_label.setText("Showing: All Appointments")
            self.controller.filter_all_appointments()

    def on_pending_card_clicked(self):
        """Handle click on Pending card"""
        if self.controller:
            self.filter_label.setText("Showing: Pending Appointments Only")
            self.controller.filter_pending_appointments()

    def on_today_card_clicked(self):
        """Handle click on Today's Appointments card"""
        if self.controller:
            self.filter_label.setText("Showing: Today's Appointments Only")
            self.controller.filter_today_appointments()

    def display_appointments(self, appointments, filter_type='all'):
        """Display appointments in the main area"""
        # Clear existing items
        while self.appointments_layout.count():
            item = self.appointments_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not appointments:
            # Show appropriate message based on filter
            if filter_type == 'pending':
                message = "No pending appointments found"
            elif filter_type == 'today':
                message = "No appointments scheduled for today"
            else:
                message = "No appointments found"

            placeholder = QLabel(message)
            placeholder.setStyleSheet("color: #888; font-size: 14px; font-style: italic;")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.appointments_layout.addWidget(placeholder)
        else:
            # Create appointment cards
            for appt in appointments:
                card = self.create_appointment_card(appt)
                self.appointments_layout.addWidget(card)

        self.appointments_layout.addStretch()

    def create_appointment_card(self, appointment):
        """Create a card for displaying appointment details"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #F8F9FA;
                border-radius: 10px;
                border-left: 5px solid #1A535C;
            }
            QFrame:hover {
                background-color: #E9ECEF;
            }
        """)
        card.setFixedHeight(140)

        layout = QHBoxLayout(card)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)

        # Left side - Main info
        left_layout = QVBoxLayout()
        left_layout.setSpacing(6)

        # Appointment code and status row
        top_row = QHBoxLayout()

        code_label = QLabel(f"#{appointment['appointment_code']}")
        code_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        code_label.setStyleSheet("color: #1A535C;")

        # Status badge
        status_colors = {
            'pending': '#FFA500',
            'approved': '#28A745',
            'rejected': '#DC3545',
            'completed': '#007BFF',
            'cancelled': '#6C757D'
        }
        status_badge = QLabel(appointment['status'].upper())
        status_badge.setFixedSize(80, 24)
        status_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status_badge.setStyleSheet(f"""
            background-color: {status_colors.get(appointment['status'], '#888')};
            color: white;
            border-radius: 5px;
            font-size: 10px;
            font-weight: bold;
        """)

        top_row.addWidget(code_label)
        top_row.addWidget(status_badge)
        top_row.addStretch()

        # Patient info
        patient_label = QLabel(f" {appointment['patient_name']}")
        patient_label.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        patient_label.setStyleSheet("color: #333;")

        # Patient details
        details_text = f"{appointment['patient_code']} • {appointment['age']} yrs • {appointment['gender']}"
        details_label = QLabel(details_text)
        details_label.setStyleSheet("color: #666; font-size: 11px;")

        # Doctor and type
        doctor_label = QLabel(f"️ Dr. {appointment['doctor_name']} • {appointment['type_name']}")
        doctor_label.setStyleSheet("color: #555; font-size: 11px;")

        left_layout.addLayout(top_row)
        left_layout.addWidget(patient_label)
        left_layout.addWidget(details_label)
        left_layout.addWidget(doctor_label)

        # Right side - Date/Time info
        right_layout = QVBoxLayout()
        right_layout.setSpacing(8)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight)

        # Format date
        date_obj = appointment['appointment_date']
        if hasattr(date_obj, 'strftime'):
            date_str = date_obj.strftime('%b %d, %Y')
        else:
            date_str = str(date_obj)

        date_label = QLabel(f" {date_str}")
        date_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        date_label.setStyleSheet("color: #1A535C;")
        date_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        # Format time
        start_time = appointment['start_time'][:5] if len(appointment['start_time']) > 5 else appointment['start_time']
        end_time = appointment['end_time'][:5] if len(appointment['end_time']) > 5 else appointment['end_time']

        time_label = QLabel(f" {start_time} - {end_time}")
        time_label.setStyleSheet("color: #666; font-size: 11px;")
        time_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        # Phone number
        phone_label = QLabel(f" {appointment['phone_number']}")
        phone_label.setStyleSheet("color: #666; font-size: 10px;")
        phone_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        right_layout.addWidget(date_label)
        right_layout.addWidget(time_label)
        right_layout.addWidget(phone_label)

        layout.addLayout(left_layout, 3)
        layout.addLayout(right_layout, 1)

        return card