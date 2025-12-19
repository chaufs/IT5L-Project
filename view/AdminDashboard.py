from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QTabWidget, QTableWidget,
                             QTableWidgetItem, QHeaderView, QFrame, QLineEdit,
                             QComboBox, QDateEdit, QMessageBox, QScrollArea,
                             QProgressBar, QGridLayout, QGraphicsDropShadowEffect, QDialog, QFormLayout, QSpinBox)
from PyQt6.QtCore import Qt, QDate, QMargins
from PyQt6.QtGui import QFont, QColor, QIcon, QPainter, QPen, QPixmap
from PyQt6 import QtCharts
import os
import re  # IMPORTED FOR VALIDATION

# ==========================================
# GLOBAL STYLES
# ==========================================
MESSAGE_BOX_STYLE = """
    QMessageBox {
        background-color: white;
    }
    QMessageBox QLabel {
        color: #333333;
        font-weight: bold;
        font-size: 13px;
    }
    QMessageBox QPushButton {
        background-color: #1A535C;
        color: white;
        border: none;
        padding: 6px 20px;
        border-radius: 4px;
        font-weight: bold;
        min-width: 80px;
    }
    QMessageBox QPushButton:hover {
        background-color: #14434a;
    }
"""


class StatCard(QFrame):
    def __init__(self, title, value, icon_color="#1A535C"):
        super().__init__()
        self.setFixedSize(240, 110)
        self.setStyleSheet(
            f"QFrame {{ background-color: white; border-radius: 10px; border-left: 5px solid {icon_color}; }} QFrame:hover {{ background-color: #fcfcfc; }}")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(10)
        shadow.setYOffset(2)
        shadow.setColor(QColor(0, 0, 0, 20))
        self.setGraphicsEffect(shadow)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.addWidget(QLabel(title,
                                styleSheet="background-color: white ; color: #7f8c8d; font-size: 13px; font-weight: 600; border: none;"))
        self.lbl_value = QLabel(value)
        self.lbl_value.setObjectName(f"value_{title.replace(' ', '_').lower()}")
        self.lbl_value.setStyleSheet(f"color: {icon_color}; font-size: 32px; font-weight: 800; border: none;")
        layout.addWidget(self.lbl_value)


class ModernCard(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("QFrame { background-color: white; border-radius: 12px; border: 1px solid #f0f0f0; }")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setYOffset(3)
        shadow.setColor(QColor(0, 0, 0, 15))
        self.setGraphicsEffect(shadow)
        self.setStyleSheet("""QLabel{background-color:white}""")


# ==========================================
# DOCTOR DIALOG (With Input Validation)
# ==========================================
class DoctorDialog(QDialog):
    def __init__(self, parent=None, mode="add", doctor_data=None):
        super().__init__(parent)
        self.mode = mode
        self.doctor_data = doctor_data
        self.setWindowTitle("Manage Doctor")
        self.setFixedSize(500, 550)
        self.setup_ui()
        if mode == "edit" and doctor_data:
            self.populate_fields()

    def setup_ui(self):
        style = """
            QDialog { background-color: white; }
            QLabel { color: black; font-weight: bold; font-size: 13px; background-color: transparent; }
            QLineEdit, QComboBox { 
                background-color: #E0E0E0; border: 1px solid #A0A0A0; padding: 8px; border-radius: 5px; color: black; font-size: 13px;
            }
            QLineEdit:focus, QComboBox:focus { border: 2px solid #1A535C; background-color: white; }
            QComboBox QAbstractItemView { background-color: white; color: black; selection-background-color: #1A535C; selection-color: white; outline: none; }
            QPushButton { padding: 10px; border-radius: 5px; font-weight: bold; }
            QPushButton#saveBtn { background-color: #1A535C; color: white; border: none; }
            QPushButton#cancelBtn { background-color: #f0f0f0; border: 1px solid #ddd; color: black; }
        """
        self.setStyleSheet(style + MESSAGE_BOX_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("Doctor Details")
        title.setStyleSheet("font-size: 20px; font-weight: 800; color: #1A535C; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setVerticalSpacing(15)

        grid.addWidget(QLabel("First Name *"), 0, 0)
        self.input_firstname = QLineEdit()
        grid.addWidget(self.input_firstname, 0, 1)

        grid.addWidget(QLabel("Middle Name"), 0, 2)
        self.input_middlename = QLineEdit()
        grid.addWidget(self.input_middlename, 0, 3)

        grid.addWidget(QLabel("Last Name *"), 1, 0)
        self.input_lastname = QLineEdit()
        grid.addWidget(self.input_lastname, 1, 1, 1, 3)

        grid.addWidget(QLabel("Phone (11 Digits) *"), 2, 0)
        self.input_phone = QLineEdit()
        self.input_phone.setPlaceholderText("09XXXXXXXXX")
        self.input_phone.setInputMask("99999999999")  # Forces numeric input only
        grid.addWidget(self.input_phone, 2, 1)

        grid.addWidget(QLabel("License No *"), 2, 2)
        self.input_license = QLineEdit()
        grid.addWidget(self.input_license, 2, 3)

        grid.addWidget(QLabel("Email *"), 3, 0)
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("example@clinic.com")
        grid.addWidget(self.input_email, 3, 1, 1, 3)

        grid.addWidget(QLabel("Specialization *"), 4, 0)
        self.input_specialization = QComboBox()
        self.input_specialization.addItems(
            ["General Practitioner", "Cardiologist", "Pediatrician", "OB-GYN", "Neurologist"])
        grid.addWidget(self.input_specialization, 4, 1, 1, 3)

        layout.addLayout(grid)
        layout.addStretch()

        btns = QHBoxLayout()
        cancel_btn = QPushButton("Cancel", objectName="cancelBtn")
        cancel_btn.clicked.connect(self.reject)
        save_btn = QPushButton("Save Doctor", objectName="saveBtn")
        save_btn.clicked.connect(self.validate_and_accept)
        btns.addWidget(cancel_btn)
        btns.addWidget(save_btn)
        layout.addLayout(btns)

    def validate_and_accept(self):
        email = self.input_email.text().strip()
        phone = self.input_phone.text().strip()

        # Regex for Email Format
        email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        # Regex for Phone (Ensures only digits, 10-15 chars)
        phone_regex = r'^\d{10,15}$'

        if not self.input_firstname.text().strip() or not self.input_lastname.text().strip():
            self.show_error("Name fields are required!")
            return
        if not re.match(email_regex, email):
            self.show_error("Please enter a valid email address.")
            return
        if not re.match(phone_regex, phone):
            self.show_error("Phone number must be valid (10-15 digits).")
            return

        self.accept()

    def show_error(self, msg):
        QMessageBox.warning(self, "Validation Error", msg)

    def populate_fields(self):
        if not self.doctor_data: return
        self.input_firstname.setText(self.doctor_data.get('first_name', ''))
        self.input_middlename.setText(self.doctor_data.get('middle_name', ''))
        self.input_lastname.setText(self.doctor_data.get('last_name', ''))
        self.input_phone.setText(self.doctor_data.get('phone_number', ''))
        self.input_email.setText(self.doctor_data.get('email', ''))
        self.input_license.setText(self.doctor_data.get('license_number', ''))
        self.input_specialization.setCurrentText(self.doctor_data.get('specialization', ''))

    def get_data(self):
        return {
            'firstname': self.input_firstname.text().strip(),
            'middlename': self.input_middlename.text().strip(),
            'lastname': self.input_lastname.text().strip(),
            'phone': self.input_phone.text().strip(),
            'email': self.input_email.text().strip(),
            'specialization': self.input_specialization.currentText(),
            'license': self.input_license.text().strip()
        }


# ==========================================
# RECEPTIONIST DIALOG (With Input Validation)
# ==========================================
class AdminUserDialog(QDialog):
    def __init__(self, parent=None, mode="add", user_data=None):
        super().__init__(parent)
        self.mode = mode
        self.user_data = user_data
        self.setWindowTitle("Manage Receptionist")
        self.setFixedSize(500, 550)
        self.setup_ui()
        if mode == "edit" and user_data:
            self.populate_fields()

    def setup_ui(self):
        style = """
            QDialog { background-color: white; }
            QLabel { color: black; font-weight: bold; font-size: 13px; background-color: transparent; }
            QLineEdit { background-color: #E0E0E0; border: 1px solid #A0A0A0; padding: 8px; border-radius: 5px; color: black; font-size: 13px; }
            QLineEdit:focus { border: 2px solid #1A535C; background-color: white; }
            QPushButton { padding: 10px; border-radius: 5px; font-weight: bold; }
            QPushButton#saveBtn { background-color: #1A535C; color: white; border: none; }
            QPushButton#cancelBtn { background-color: #f0f0f0; border: 1px solid #ddd; color: black; }
        """
        self.setStyleSheet(style + MESSAGE_BOX_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("Receptionist Account")
        title.setStyleSheet("font-size: 20px; font-weight: 800; color: #1A535C; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setVerticalSpacing(15)

        grid.addWidget(QLabel("Username *"), 0, 0)
        self.input_username = QLineEdit()
        grid.addWidget(self.input_username, 0, 1)

        if self.mode == "add":
            grid.addWidget(QLabel("Password *"), 0, 2)
            self.input_password = QLineEdit()
            self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
            grid.addWidget(self.input_password, 0, 3)

        grid.addWidget(QLabel("First Name *"), 1, 0)
        self.input_firstname = QLineEdit()
        grid.addWidget(self.input_firstname, 1, 1)

        grid.addWidget(QLabel("Middle Name"), 1, 2)
        self.input_middlename = QLineEdit()
        grid.addWidget(self.input_middlename, 1, 3)

        grid.addWidget(QLabel("Last Name *"), 2, 0)
        self.input_lastname = QLineEdit()
        grid.addWidget(self.input_lastname, 2, 1, 1, 3)

        grid.addWidget(QLabel("Email *"), 3, 0)
        self.input_email = QLineEdit()
        grid.addWidget(self.input_email, 3, 1, 1, 3)

        grid.addWidget(QLabel("Phone *"), 4, 0)
        self.input_phone = QLineEdit()
        self.input_phone.setInputMask("99999999999")  # Forces numeric input
        grid.addWidget(self.input_phone, 4, 1, 1, 3)

        layout.addLayout(grid)
        layout.addStretch()

        btns = QHBoxLayout()
        cancel_btn = QPushButton("Cancel", objectName="cancelBtn")
        cancel_btn.clicked.connect(self.reject)
        save_btn = QPushButton("Save Account", objectName="saveBtn")
        save_btn.clicked.connect(self.validate_and_accept)
        btns.addWidget(cancel_btn)
        btns.addWidget(save_btn)
        layout.addLayout(btns)

    def validate_and_accept(self):
        email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        phone_regex = r'^\d{10,15}$'

        if not self.input_username.text().strip():
            self.show_error("Username required")
            return
        if not re.match(email_regex, self.input_email.text().strip()):
            self.show_error("Invalid email address.")
            return
        if not re.match(phone_regex, self.input_phone.text().strip()):
            self.show_error("Phone must be valid (10-15 digits).")
            return
        self.accept()

    def show_error(self, msg):
        QMessageBox.warning(self, "Error", msg)

    def populate_fields(self):
        if not self.user_data: return
        self.input_username.setText(self.user_data.get('username', ''))
        self.input_firstname.setText(self.user_data.get('first_name', ''))
        self.input_middlename.setText(self.user_data.get('middle_name', ''))
        self.input_lastname.setText(self.user_data.get('last_name', ''))
        self.input_email.setText(self.user_data.get('email', ''))
        self.input_phone.setText(self.user_data.get('phone_number', ''))

    def get_data(self):
        data = {
            'username': self.input_username.text().strip(),
            'firstname': self.input_firstname.text().strip(),
            'middlename': self.input_middlename.text().strip(),
            'lastname': self.input_lastname.text().strip(),
            'email': self.input_email.text().strip(),
            'phone_number': self.input_phone.text().strip()
        }
        if self.mode == "add":
            data['password'] = self.input_password.text().strip()
        return data


# ==========================================
# ADMIN WINDOW
# ==========================================
class AdminWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Dashboard")
        self.showFullScreen()
        self.setStyleSheet("background-color: #F4F7F6; font-family: 'Segoe UI';")

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # 1. HEADER WITH LOGO
        main_layout.addWidget(self.create_header())

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: none; background: #F4F7F6; }
            QTabBar::tab { background: transparent; color: #7f8c8d; padding: 15px 25px; font-weight: 600; border-bottom: 3px solid transparent; }
            QTabBar::tab:selected { color: #1A535C; border-bottom: 3px solid #1A535C; }
        """)

        self.tabs.addTab(self.create_dashboard_tab(), "Dashboard")
        self.tabs.addTab(self.create_staff_tab(), "Staff Management")
        self.tabs.addTab(self.create_appointments_tab(), "Appointments")
        self.tabs.addTab(self.create_reports_tab(), "Analytics")

        main_layout.addWidget(self.tabs)

    def create_header(self):
        header = QFrame()
        header.setFixedHeight(80)
        header.setStyleSheet("background-color: #1A535C;")
        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 0, 30, 0)
        layout.setSpacing(15)

        # --- LOGO IMPLEMENTATION ---
        logo_label = QLabel()
        logo_path = "images/logo.png"
        if os.path.exists(logo_path):
            pix = QPixmap(logo_path).scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(pix)
        else:
            logo_label.setText("🏥")
            logo_label.setStyleSheet("color: white; font-size: 30px;")
        layout.addWidget(logo_label)
        # ---------------------------

        title = QLabel("CLINIC ADMIN")
        title.setStyleSheet("font-size: 24px; font-weight: 800; color: white;")
        layout.addWidget(title)

        layout.addStretch()

        self.user_label = QLabel("Administrator")
        self.user_label.setStyleSheet("color: white; font-weight: bold; margin-right: 15px; font-size: 14px;")
        layout.addWidget(self.user_label)

        self.btn_logout = QPushButton("Logout")

        self.btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_logout.setStyleSheet(
            "QPushButton{ color: white; border: none; padding: 8px 20px; border-radius: 5px; font-weight: bold;} QPushButton:hover{background-color:#48757D;}")
        layout.addWidget(self.btn_logout)
        return header

    def create_staff_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(40, 30, 40, 30)

        self.staff_tabs = QTabWidget()
        self.staff_tabs.setStyleSheet(
            "QTabWidget::pane { border: 1px solid #ddd; background: white; border-radius: 8px; } QTabBar::tab { background: #f0f0f0; padding: 10px 20px; } QTabBar::tab:selected { background: white; font-weight: bold; color: #1A535C; }")

        # Doctors Tab
        doc_tab = QWidget()
        doc_layout = QVBoxLayout(doc_tab)
        self.btn_add_doctor = QPushButton("Add Doctor")
        self.btn_add_doctor.setFixedSize(120, 40)
        self.btn_add_doctor.setStyleSheet(
            "background-color: #1A535C; color: white; border-radius: 5px; font-weight: bold;")
        doc_layout.addWidget(self.btn_add_doctor)

        self.table_doctors = QTableWidget()
        # ENSURE 9 COLUMNS for Buttons to fit
        self.table_doctors.setColumnCount(9)
        self.table_doctors.setHorizontalHeaderLabels(
            ["Code", "Doc ID", "Name", "Specialization", "License", "Phone", "Status", "Created At", "Action"])
        self.table_doctors.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.setup_table_style(self.table_doctors)
        doc_layout.addWidget(self.table_doctors)

        # Receptionists Tab
        rec_tab = QWidget()
        rec_layout = QVBoxLayout(rec_tab)
        self.btn_add_receptionist = QPushButton("Add Receptionist")
        self.btn_add_receptionist.setFixedSize(150, 40)
        self.btn_add_receptionist.setStyleSheet(
            "background-color: #1A535C; color: white; border-radius: 5px; font-weight: bold;")
        rec_layout.addWidget(self.btn_add_receptionist)

        self.table_receptionists = QTableWidget()
        # ENSURE 9 COLUMNS here too
        self.table_receptionists.setColumnCount(9)
        self.table_receptionists.setHorizontalHeaderLabels(
            ["Code", "Rec ID", "Name", "Username", "Email", "Phone", "Status", "Created At", "Action"])
        self.table_receptionists.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.setup_table_style(self.table_receptionists)
        rec_layout.addWidget(self.table_receptionists)

        self.staff_tabs.addTab(doc_tab, "Doctors")
        self.staff_tabs.addTab(rec_tab, "Receptionists")
        layout.addWidget(self.staff_tabs)
        return widget

    def create_dashboard_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(40, 40, 40, 40)

        stats_layout = QHBoxLayout()
        self.card_total_users = StatCard("Total Staff", "0")
        self.card_active_users = StatCard("Active Staff", "0")
        self.card_total_appointments = StatCard("Appointments", "0")
        self.card_pending_appointments = StatCard("Pending", "0", "#f39c12")
        stats_layout.addWidget(self.card_total_users)
        stats_layout.addWidget(self.card_active_users)
        stats_layout.addWidget(self.card_total_appointments)
        stats_layout.addWidget(self.card_pending_appointments)
        layout.addLayout(stats_layout)

        act_card = ModernCard()
        act_layout = QVBoxLayout(act_card)
        act_layout.addWidget(
            QLabel("Recent Activity", styleSheet="font-weight: bold; font-size: 16px; margin-bottom: 10px;"))
        self.table_activity = QTableWidget()
        self.table_activity.setColumnCount(4)
        self.table_activity.setHorizontalHeaderLabels(["Time", "User", "Action", "Details"])
        self.table_activity.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.setup_table_style(self.table_activity)
        act_layout.addWidget(self.table_activity)
        layout.addWidget(act_card)
        return widget

    def create_appointments_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(40, 30, 40, 30)

        top = QHBoxLayout()
        self.combo_appt_status_filter = QComboBox()
        self.combo_appt_status_filter.addItems(["All Status", "PENDING", "COMPLETED", "CANCELLED"])
        self.combo_appt_status_filter.setFixedSize(150, 35)
        self.combo_appt_status_filter.setStyleSheet("border:1px solid black; color:black; border-radius: 4px")
        filt = QLabel("Filter: ")
        filt.setStyleSheet("color:black")
        top.addWidget(filt)
        top.addWidget(self.combo_appt_status_filter)

        top.addStretch()
        self.btn_refresh_appointments = QPushButton("Refresh List")
        top.addWidget(self.btn_refresh_appointments)
        layout.addLayout(top)

        self.table_appointments = QTableWidget()
        self.table_appointments.setColumnCount(10)
        self.table_appointments.setHorizontalHeaderLabels(
            ["Code", "Patient", "Doctor", "Receptionist", "Type", "Date", "Time", "Status", "Created At", "Action"])
        self.table_appointments.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.setup_table_style(self.table_appointments)
        layout.addWidget(self.table_appointments)
        return widget

    def create_reports_tab(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(20)

        # --- HEADER ---
        header = QHBoxLayout()
        header.addWidget(QLabel("Analytics", styleSheet="font-size: 22px; font-weight: 800; color: #1A535C;"))
        header.addStretch()

        # --- RESTORED YEAR DROPDOWN ---
        header.addWidget(QLabel("Select Year:", styleSheet="font-weight:bold; color:#555;"))

        self.combo_year_filter = QComboBox()
        self.combo_year_filter.setFixedSize(100, 35)
        # Apply style so the box is visible and looks good
        self.combo_year_filter.setStyleSheet("""
            QComboBox {
                background-color: white;
                border: 1px solid #1A535C;
                border-radius: 5px;
                padding: 5px;
                color: #333;
                font-weight: bold;
            }
            QComboBox::drop-down { border: none; }
            QComboBox::down-arrow {
                image: url(images/dropdawn.png); /* Ensure this image exists, or remove if not needed */
                width: 12px; height: 12px;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                selection-background-color: #1A535C;
                selection-color: white;
                color: #333;
            }
        """)
        header.addWidget(self.combo_year_filter)
        header.addSpacing(10)

        self.btn_export_report = QPushButton("Export PDF")
        self.btn_export_report.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_export_report.setStyleSheet(
            "QPushButton{background-color: #1a535c; color: white; padding: 8px 16px; border-radius: 5px; font-weight: bold;} QPushButton:hover{background-color:#48757D}")
        header.addWidget(self.btn_export_report)

        layout.addLayout(header)

        # --- CHART ROWS (With Height Fix) ---
        row1 = QHBoxLayout()
        self.line_graph_frame = ModernCard()
        self.line_graph_frame.setMinimumHeight(400)  # Ensures chart is big
        self.line_graph_layout = QVBoxLayout(self.line_graph_frame)
        row1.addWidget(self.line_graph_frame)

        self.bar_graph_frame = ModernCard()
        self.bar_graph_frame.setMinimumHeight(400)  # Ensures chart is big
        self.bar_graph_layout = QVBoxLayout(self.bar_graph_frame)
        row1.addWidget(self.bar_graph_frame)
        layout.addLayout(row1)

        row2 = QHBoxLayout()
        self.pie_chart_frame = ModernCard()
        self.pie_chart_frame.setMinimumHeight(400)  # Ensures chart is big
        self.pie_layout = QVBoxLayout(self.pie_chart_frame)
        row2.addWidget(self.pie_chart_frame)

        self.doc_chart_frame = ModernCard()
        self.doc_chart_frame.setMinimumHeight(400)  # Ensures chart is big
        self.doc_layout = QVBoxLayout(self.doc_chart_frame)
        row2.addWidget(self.doc_chart_frame)
        layout.addLayout(row2)

        scroll.setWidget(content)
        return scroll

    def setup_table_style(self, table):
        table.verticalHeader().setDefaultSectionSize(60)
        table.setStyleSheet("""
            QTableWidget { background-color: white; color: #333; gridline-color: #f0f0f0; border: 1px solid #e0e0e0; }
            QHeaderView::section { background-color: #1A535C; color: white; padding: 12px; font-weight: bold; border: none; }
            QTableWidget::item:selected { background-color: #E8F6F7; color: #1A535C; }
        """)
        table.setShowGrid(False)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.verticalHeader().setVisible(False)

    # --- Chart Population Methods ---
    def populate_monthly_line_chart(self, data):
        self._clear_layout(self.line_graph_layout)

        data_map = {item['month_num']: item['count'] for item in data}
        month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                       "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

        series = QtCharts.QLineSeries()
        series.setColor(QColor("#1A535C"))
        series.setPointsVisible(True)
        series.setPointLabelsVisible(True)
        series.setPointLabelsFormat("@yPoint")
        # Ensure labels are black so they are visible
        series.setPointLabelsColor(QColor("black"))

        for i in range(12):
            count = data_map.get(i + 1, 0)
            series.append(i, count)

        chart = QtCharts.QChart()
        chart.addSeries(series)
        chart.setTitle("Monthly Appointments")
        chart.legend().setVisible(False)
        chart.setAnimationOptions(QtCharts.QChart.AnimationOption.SeriesAnimations)

        # --- FIX 1: ADD MARGINS (Left, Top, Right, Bottom) ---
        # This prevents axis labels (left) and point labels (top) from being cut off
        chart.setMargins(QMargins(20, 20, 20, 20))

        # X-AXIS
        axis_x = QtCharts.QBarCategoryAxis()
        axis_x.append(month_names)
        axis_x.setTitleText("Month")
        chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        series.attachAxis(axis_x)

        # Y-AXIS
        axis_y = QtCharts.QValueAxis()
        axis_y.setLabelFormat("%.0f")
        axis_y.setTitleText("Count")

        # --- FIX 2: INCREASE HEADROOM ---
        max_val = max(data_map.values()) if data_map else 0

        # Add 25% buffer + 5 extra units to ensure the label text fits ABOVE the highest dot
        top_range = max_val + (max_val * 0.25) + 5

        axis_y.setRange(0, top_range)

        # Optional: Ensure grid lines aren't too dense
        if top_range < 10:
            axis_y.setTickCount(int(top_range) + 1)

        chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series.attachAxis(axis_y)

        chart_view = QtCharts.QChartView(chart)
        chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.line_graph_layout.addWidget(chart_view)

    def populate_status_bar_chart(self, data):
        self._clear_layout(self.bar_graph_layout)
        if not data: return self._create_fallback(self.bar_graph_layout, "No Data")

        set0 = QtCharts.QBarSet("Count")
        set0.setColor(QColor("#1A535C"))
        categories = []
        max_val = 0
        for item in data:
            set0.append(item['count'])
            categories.append(item['status'])
            if item['count'] > max_val: max_val = item['count']

        series = QtCharts.QHorizontalBarSeries()
        series.append(set0)

        chart = QtCharts.QChart()
        chart.addSeries(series)
        chart.setTitle("Status Distribution")
        chart.legend().setVisible(False)

        axis_y = QtCharts.QBarCategoryAxis()
        axis_y.append(categories)
        chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series.attachAxis(axis_y)

        axis_x = QtCharts.QValueAxis()
        axis_x.setRange(0, max_val + 1)
        axis_x.setLabelFormat("%.0f")
        chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        series.attachAxis(axis_x)

        chart_view = QtCharts.QChartView(chart)
        chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.bar_graph_layout.addWidget(chart_view)

    def populate_pie_chart(self, data):
        self._clear_layout(self.pie_layout)
        if not data: return self._create_fallback(self.pie_layout, "No Data")

        series = QtCharts.QPieSeries()
        total = sum(item['count'] for item in data)
        for item in data:
            slice_ = series.append(item['status'], item['count'])
            if total > 0:
                slice_.setLabel(f"{item['status']} {item['count'] / total * 100:.0f}%")
            slice_.setLabelVisible(True)

        chart = QtCharts.QChart()
        chart.addSeries(series)
        chart.setTitle("Status Share")
        chart.legend().setAlignment(Qt.AlignmentFlag.AlignRight)

        chart_view = QtCharts.QChartView(chart)
        chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.pie_layout.addWidget(chart_view)

    def populate_doctor_chart(self, data):
        self._clear_layout(self.doc_layout)
        if not data: return self._create_fallback(self.doc_layout, "No Data")

        bar_set = QtCharts.QBarSet("Appointments")
        bar_set.setColor(QColor("#1A535C"))
        categories = []
        max_val = 0
        for item in data:
            name = item['doctor_name'].split()[-1]  # Last name only
            categories.append(name)
            bar_set.append(item['count'])
            if item['count'] > max_val: max_val = item['count']

        series = QtCharts.QBarSeries()
        series.append(bar_set)
        series.setLabelsVisible(True)
        series.setLabelsPosition(QtCharts.QAbstractBarSeries.LabelsPosition.LabelsInsideEnd)

        chart = QtCharts.QChart()
        chart.addSeries(series)
        chart.setTitle("Top Doctors")
        chart.legend().setVisible(False)

        axis_x = QtCharts.QBarCategoryAxis()
        axis_x.append(categories)
        chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        series.attachAxis(axis_x)

        axis_y = QtCharts.QValueAxis()
        axis_y.setRange(0, max_val + 2)
        axis_y.setLabelFormat("%.0f")
        chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series.attachAxis(axis_y)

        chart_view = QtCharts.QChartView(chart)
        chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.doc_layout.addWidget(chart_view)

    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()

    def _create_fallback(self, layout, text):
        lbl = QLabel(text)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet("color: #999;")
        layout.addWidget(lbl)
