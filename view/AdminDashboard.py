from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QTabWidget, QTableWidget,
                             QTableWidgetItem, QHeaderView, QFrame, QLineEdit,
                             QComboBox, QDateEdit, QMessageBox, QScrollArea,
                             QProgressBar, QGridLayout, QGraphicsDropShadowEffect, QDialog, QFormLayout)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QColor, QIcon, QPainter, QPen, QPixmap
from PyQt6 import QtCharts
import os

# ==========================================
# GLOBAL STYLES (Fixes Invisible Message Boxes)
# ==========================================
MESSAGE_BOX_STYLE = """
    QMessageBox {
        background-color: white;
    }
    QMessageBox QLabel {
        color: #333333; /* Dark text to be visible on white bg */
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


# ==========================================
# CUSTOM UI COMPONENTS
# ==========================================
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
        layout.addWidget(QLabel(title, styleSheet="background-color: white ; color: #7f8c8d; font-size: 13px; font-weight: 600; border: none;"))
        self.lbl_value = QLabel(value)
        self.lbl_value.setObjectName(f"value_{title.replace(' ', '_').lower()}")
        self.lbl_value.setStyleSheet(f"color: {icon_color}; font-size: 32px; font-weight: 800; border: none;")
        layout.addWidget(self.lbl_value)


# ==========================================
# DOCTOR DIALOG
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
        self.setStyleSheet(f"""
            QDialog {{ background-color: white; }}
            QLabel {{ color: #333; font-weight: bold; font-size: 13px; }}

            /* INPUT FIELDS & DROPDOWNS */
            QLineEdit, QComboBox {{ 
                background: #F8F9FA; 
                border: 1px solid #ddd; 
                padding: 8px; 
                border-radius: 5px; 
                color: #333333; 
            }}

            QLineEdit:focus, QComboBox:focus {{ 
                border: 2px solid #1A535C; 
                background: white; 
            }}

            /* FIX THE DROPDOWN LIST POPUP */
            QComboBox QAbstractItemView {{
                background-color: white;
                color: #333333;
                selection-background-color: #1A535C;
                selection-color: white;
                border: 1px solid #ddd;
                outline: none;
            }}

            /* BUTTONS */
            QPushButton {{ padding: 10px; border-radius: 5px; font-weight: bold; }}
            QPushButton#saveBtn {{ background-color: #1A535C; color: white; border: none; }}
            QPushButton#cancelBtn {{ background-color: white; border: 1px solid #ddd; color: #555; }}

            /* Apply Message Box Style */
            {MESSAGE_BOX_STYLE}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Doctor Details")
        title.setStyleSheet("background-color:white;  font-size: 20px; font-weight: 800; color: #1A535C; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setVerticalSpacing(15)
        grid.setHorizontalSpacing(15)

        # Row 0: First Name & Middle Name
        Fname = QLabel("First Name *")
        Fname.setStyleSheet("background-color:white;color:black;")
        grid.addWidget(Fname, 0, 0)
        self.input_firstname = QLineEdit()
        grid.addWidget(self.input_firstname, 0, 1)

        Mname = QLabel("Middle Name")
        Mname.setStyleSheet("background-color:white;color:black;")
        grid.addWidget(Mname, 0, 2)
        self.input_middlename = QLineEdit()
        self.input_middlename.setPlaceholderText("(Optional)")
        grid.addWidget(self.input_middlename, 0, 3)
        Lname = QLabel("Last Name *")
        Lname.setStyleSheet("background-color:white;color:black;")
        # Row 1: Last Name (Full Width)
        grid.addWidget(Lname, 1, 0)
        self.input_lastname = QLineEdit()
        grid.addWidget(self.input_lastname, 1, 1, 1, 3)

        pon = QLabel("Phone * ")
        pon.setStyleSheet("background-color:white;color:black;")
        grid.addWidget(pon, 2, 0)
        self.input_phone = QLineEdit()
        grid.addWidget(self.input_phone, 2, 1)
        lic = QLabel("Licen No *")
        lic.setStyleSheet("background-color:white;color:black;")
        grid.addWidget(lic, 2, 2)
        self.input_license = QLineEdit()
        grid.addWidget(self.input_license, 2, 3)

        emil = QLabel("Email ")
        emil.setStyleSheet("background-color:white;color:black;")
        grid.addWidget(emil, 3, 0)
        self.input_email = QLineEdit()
        grid.addWidget(self.input_email, 3, 1, 1, 3)

        spec = QLabel("Specialization * ")
        spec.setStyleSheet("background-color:white;color:black;")
        grid.addWidget(spec, 4, 0)
        self.input_specialization = QComboBox()
        self.input_specialization.addItems([
            "General Practitioner", "Pediatrician", "Cardiologist", "Dermatologist",
            "Dentist", "Neurologist", "OB-GYN", "Diagnostician", "General Surgeon",
            "Orthopedic Surgeon", "Psychiatrist", "Ophthalmologist"
        ])
        grid.addWidget(self.input_specialization, 4, 1, 1, 3)

        layout.addLayout(grid)
        layout.addStretch()

        btns = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("cancelBtn")
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Save Doctor")
        save_btn.setObjectName("saveBtn")
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self.validate_and_accept)

        btns.addWidget(cancel_btn)
        btns.addWidget(save_btn)
        layout.addLayout(btns)

    def populate_fields(self):
        if not self.doctor_data: return
        self.input_firstname.setText(self.doctor_data.get('first_name', ''))
        self.input_middlename.setText(self.doctor_data.get('middle_name', ''))
        self.input_lastname.setText(self.doctor_data.get('last_name', ''))
        self.input_phone.setText(self.doctor_data.get('phone_number', ''))
        self.input_email.setText(self.doctor_data.get('email', ''))
        self.input_license.setText(self.doctor_data.get('license_number', ''))
        self.input_specialization.setCurrentText(self.doctor_data.get('specialization', ''))

    def validate_and_accept(self):
        if not self.input_firstname.text().strip() or not self.input_lastname.text().strip():
            self.show_error("Name fields are required!")
            return
        self.accept()

    def show_error(self, message):
        msg = QMessageBox(self)
        msg.setWindowTitle("Validation Error")
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Warning)
        # Manually styling specifically here to be safe
        msg.setStyleSheet(MESSAGE_BOX_STYLE)
        msg.exec()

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
# RECEPTIONIST DIALOG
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
        self.setStyleSheet(f"""
            QDialog {{ background-color: white; }}
            QLabel {{ color: #333; font-weight: bold; font-size: 13px; }}

            /* INPUT FIELDS & DROPDOWNS */
            QLineEdit {{ 
                background: #F8F9FA; 
                border: 1px solid #ddd; 
                padding: 8px; 
                border-radius: 5px; 
                color: #333333; 
            }}
            QLineEdit:focus {{ border: 2px solid #1A535C; background: white; }}

            /* BUTTONS */
            QPushButton {{ padding: 10px; border-radius: 5px; font-weight: bold; }}
            QPushButton#saveBtn {{ background-color: #1A535C; color: white; border: none; }}
            QPushButton#cancelBtn {{ background-color: white; border: 1px solid #ddd; color: #555; }}

            /* Apply Message Box Style */
            {MESSAGE_BOX_STYLE}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("Receptionist Account")
        title.setStyleSheet("background-color: white; font-size: 20px; font-weight: 800; color: #1A535C; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setVerticalSpacing(15)
        grid.setHorizontalSpacing(15)

        user = QLabel("Username * ")
        user.setStyleSheet("background-color:white;color:black;")
        grid.addWidget(user, 0, 0)
        self.input_username = QLineEdit()
        grid.addWidget(self.input_username, 0, 1)
        passss = QLabel("Password *")
        passss.setStyleSheet("background-color:white;color:black;")
        if self.mode == "add":
            grid.addWidget(passss, 0, 2)
            self.input_password = QLineEdit()
            self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
            grid.addWidget(self.input_password, 0, 3)

        firname = QLabel("First Name * ")
        firname.setStyleSheet("background-color:white;color:black;")
        grid.addWidget(firname, 1, 0)
        self.input_firstname = QLineEdit()
        grid.addWidget(self.input_firstname, 1, 1)
        midname = QLabel("Middle Name")
        midname.setStyleSheet("background-color:white;color:black;")
        grid.addWidget(midname, 1, 2)
        self.input_middlename = QLineEdit()
        self.input_middlename.setPlaceholderText("(Optional)")
        grid.addWidget(self.input_middlename, 1, 3)
        lasname = QLabel("Last Name *")
        lasname.setStyleSheet("background-color:white;color:black;")
        grid.addWidget(lasname, 2, 0)
        self.input_lastname = QLineEdit()
        grid.addWidget(self.input_lastname, 2, 1, 1, 3)
        ml = QLabel("Email *")
        ml.setStyleSheet("background-color:white;color:black;")
        grid.addWidget(ml, 3, 0)
        self.input_email = QLineEdit()
        grid.addWidget(self.input_email, 3, 1, 1, 3)
        nokia = QLabel("Phone *")
        nokia.setStyleSheet("background-color:white;color:black;")
        grid.addWidget(nokia, 4, 0)
        self.input_phone = QLineEdit()
        grid.addWidget(self.input_phone, 4, 1, 1, 3)

        layout.addLayout(grid)
        layout.addStretch()

        btns = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("cancelBtn")
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Save Account")
        save_btn.setObjectName("saveBtn")
        save_btn.clicked.connect(self.validate_and_accept)

        btns.addWidget(cancel_btn)
        btns.addWidget(save_btn)
        layout.addLayout(btns)

    def populate_fields(self):
        if not self.user_data: return
        self.input_username.setText(self.user_data.get('username', ''))
        self.input_firstname.setText(self.user_data.get('first_name', ''))
        self.input_middlename.setText(self.user_data.get('middle_name', ''))
        self.input_lastname.setText(self.user_data.get('last_name', ''))
        self.input_email.setText(self.user_data.get('email', ''))
        self.input_phone.setText(self.user_data.get('phone_number', ''))

    def validate_and_accept(self):
        if not self.input_username.text().strip():
            self.show_error("Username required")
            return
        if self.mode == "add" and not self.input_password.text().strip():
            self.show_error("Password required")
            return
        self.accept()

    def show_error(self, message):
        msg = QMessageBox(self)
        msg.setWindowTitle("Error")
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setStyleSheet(MESSAGE_BOX_STYLE)
        msg.exec()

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
# ADMIN WINDOW (Main)
# ==========================================
class AdminWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Dashboard")
        self.showFullScreen()

        # APPLY GLOBAL STYLESHEET for background + Message Boxes
        self.setStyleSheet(f"background-color: #F4F7F6; font-family: 'Segoe UI'; {MESSAGE_BOX_STYLE}")

        # Setup Image Directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        self.image_dir = os.path.join(project_root, "images")

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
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
        header.setFixedHeight(70)
        header.setStyleSheet("background-color: #1A535C;")
        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 0, 30, 0)

        # 1. LOGO (Top Left)
        logo_label = QLabel()
        logo_path = os.path.join(self.image_dir, "LOGO.png")
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            # Scale logo to fit nicely in header
            scaled_pixmap = pixmap.scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(scaled_pixmap)
        else:
            logo_label.setText("LOGO")
            logo_label.setStyleSheet("color: white; font-weight: bold;")

        layout.addWidget(logo_label)
        layout.addSpacing(15)

        # 2. TITLE
        title = QLabel("CLINIC ADMIN")
        title.setStyleSheet("font-size: 20px; font-weight: 800; color: white;")
        layout.addWidget(title)

        layout.addStretch()

        # 3. User Info & Logout
        self.user_label = QLabel("Administrator")
        self.user_label.setStyleSheet("color: white; font-weight: bold; margin-right: 15px;")
        layout.addWidget(self.user_label)

        self.btn_logout = QPushButton("Logout")
        self.btn_logout.setStyleSheet(
            "QPushButton {background-color: #bc544b; color: white; border: none; padding: 8px 16px; border-radius: 5px; }QPushButton:hover{background-color:#48757D;color:white}")
        layout.addWidget(self.btn_logout)
        return header

    def create_staff_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(40, 30, 40, 30)

        self.staff_tabs = QTabWidget()
        self.staff_tabs.setStyleSheet(
            "QTabWidget::pane { border: 1px solid #ddd; background: white; border-radius: 8px; } QTabBar::tab { background: #f0f0f0; padding: 10px 20px; } QTabBar::tab:selected { background: white; font-weight: bold; color: #1A535C; }")

        # Doctors
        doc_tab = QWidget()
        doc_layout = QVBoxLayout(doc_tab)
        btn_layout = QHBoxLayout()
        # REMOVED EMOJI (+)
        self.btn_add_doctor = QPushButton("Add Doctor")
        self.btn_add_doctor.setFixedHeight(40)
        self.btn_add_doctor.setStyleSheet(
            "background-color: #1A535C; color: white; border-radius: 5px; font-weight: bold; padding: 0 15px;")
        btn_layout.addWidget(self.btn_add_doctor)
        btn_layout.addStretch()
        doc_layout.addLayout(btn_layout)

        self.table_doctors = QTableWidget()
        self.table_doctors.setColumnCount(8)
        self.table_doctors.setHorizontalHeaderLabels(
            ["Code", "Doc ID", "Name", "Specialization", "License", "Phone", "Status", "Action"])
        self.table_doctors.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.setup_table_style(self.table_doctors)
        doc_layout.addWidget(self.table_doctors)

        # Receptionists
        rec_tab = QWidget()
        rec_layout = QVBoxLayout(rec_tab)
        btn_layout2 = QHBoxLayout()
        # REMOVED EMOJI (+)
        self.btn_add_receptionist = QPushButton("Add Receptionist")
        self.btn_add_receptionist.setFixedHeight(40)
        self.btn_add_receptionist.setStyleSheet(
            "background-color: #1A535C; color: white; border-radius: 5px; font-weight: bold; padding: 0 15px;")
        btn_layout2.addWidget(self.btn_add_receptionist)
        btn_layout2.addStretch()
        rec_layout.addLayout(btn_layout2)

        self.table_receptionists = QTableWidget()
        self.table_receptionists.setColumnCount(8)
        self.table_receptionists.setHorizontalHeaderLabels(
            ["Code", "Rec ID", "Name", "Username", "Email", "Phone", "Status", "Action"])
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
        layout.setSpacing(30)

        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)

        self.card_total_users = StatCard("Total Staff", "0")
        self.card_active_users = StatCard("Active Staff", "0")
        self.card_total_appointments = StatCard("Total Appointments", "0")
        self.card_pending_appointments = StatCard("Pending", "0", "#f39c12")

        stats_layout.addWidget(self.card_total_users)
        stats_layout.addWidget(self.card_active_users)
        stats_layout.addWidget(self.card_total_appointments)
        stats_layout.addWidget(self.card_pending_appointments)
        layout.addLayout(stats_layout)

        # Activity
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

        top_bar = QHBoxLayout()
        top_bar.addWidget(QLabel("Status Filter:", styleSheet="font-weight: bold;color:#1A535C;"))
        self.combo_appt_status_filter = QComboBox()
        self.combo_appt_status_filter.addItems(["All Status", "PENDING", "COMPLETED", "NO_SHOW", "CANCELLED"])
        self.combo_appt_status_filter.setFixedSize(150, 35)
        self.combo_appt_status_filter.setStyleSheet("COLOR: #1A535C ; background: white; border: 1px solid #ccc;")
        top_bar.addWidget(self.combo_appt_status_filter)
        top_bar.addStretch()
        self.btn_refresh_appointments = QPushButton("Refresh List")
        self.btn_refresh_appointments.setFixedSize(120, 35)
        self.btn_refresh_appointments.setStyleSheet(
            "background-color: #2980b9; color: white; border: none; border-radius: 5px;")
        top_bar.addWidget(self.btn_refresh_appointments)
        layout.addLayout(top_bar)

        self.table_appointments = QTableWidget()
        self.table_appointments.setColumnCount(8)
        self.table_appointments.setHorizontalHeaderLabels(
            ["Code", "Patient", "Doctor", "Type", "Date", "Time", "Status", "Action"])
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

        # HEADER SECTION
        header = QHBoxLayout()
        header.addWidget(QLabel("Analytics", styleSheet="font-size: 22px; font-weight: 800; color: #1A535C;"))
        header.addStretch()

        # --- NEW: Year Selection Combo Box ---
        header.addWidget(QLabel("Select Year:", styleSheet="font-weight:bold; color:#555;"))
        self.combo_year_filter = QComboBox()
        self.combo_year_filter.setFixedSize(100, 35)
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
                image: url(images/dropdawn.png);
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
            "background-color: #27ae60; color: white; padding: 8px 16px; border-radius: 5px; font-weight: bold;")
        header.addWidget(self.btn_export_report)

        layout.addLayout(header)

        # Charts Area (Keep existing layout)
        row1 = QHBoxLayout()
        self.line_graph_frame = ModernCard()
        self.line_graph_frame.setMinimumHeight(400)
        self.line_graph_layout = QVBoxLayout(self.line_graph_frame)
        row1.addWidget(self.line_graph_frame)

        self.bar_graph_frame = ModernCard()
        self.bar_graph_frame.setMinimumHeight(400)
        self.bar_graph_layout = QVBoxLayout(self.bar_graph_frame)
        row1.addWidget(self.bar_graph_frame)
        layout.addLayout(row1)

        row2 = QHBoxLayout()
        self.pie_chart_frame = ModernCard()
        self.pie_chart_frame.setMinimumHeight(400)
        self.pie_layout = QVBoxLayout(self.pie_chart_frame)
        row2.addWidget(self.pie_chart_frame)

        self.doc_chart_frame = ModernCard()
        self.doc_chart_frame.setMinimumHeight(400)
        self.doc_layout = QVBoxLayout(self.doc_chart_frame)
        row2.addWidget(self.doc_chart_frame)
        layout.addLayout(row2)

        scroll.setWidget(content)
        return scroll

    def setup_table_style(self, table):
        # Set row height to 70px so buttons fit
        table.verticalHeader().setDefaultSectionSize(70)

        table.setStyleSheet("""
            /* FORCE TEXT COLOR TO BLACK/DARK GRAY */
            QTableWidget { 
                background-color: white; 
                color: #333333; 
                border: 1px solid #e0e0e0; 
                gridline-color: #f0f0f0; 
                outline: none;
            } 

            /* HEADER: Teal Background, White Text */
            QHeaderView::section { 
                background-color: #1A535C; 
                color: white; 
                padding: 12px; 
                border: none; 
                font-weight: bold; 
                font-size: 14px;
            } 

            /* ROWS: Dark Text on White Background */
            QTableWidget::item { 
                padding: 5px; 
                border-bottom: 1px solid #f5f5f5; 
                color: #333333;  /* <--- CRITICAL FIX */
                font-size: 13px;
            } 

            /* REMOVE DOTTED CIRCLE WHEN CLICKING */
            QTableWidget::item:focus { 
                border: none; 
                outline: none; 
                background-color: transparent; 
            }

            /* SELECTED ROW: Light Teal BG, Dark Teal Text */
            QTableWidget::item:selected { 
                background-color: #E8F6F7; 
                color: #1A535C; 
                border-left: 4px solid #1A535C;
            }
        """)

        table.setAlternatingRowColors(False)
        table.setShowGrid(False)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        table.verticalHeader().setVisible(False)
        table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

    # --- CHART POPULATION METHODS ---
    def populate_monthly_line_chart(self, data):
        self._clear_layout(self.line_graph_layout)

        # Create a dictionary for quick lookup {month_number: count}
        # Example: {12: 2} based on your current DB
        data_map = {item['month_num']: item['count'] for item in data}

        series = QtCharts.QLineSeries()

        # LOOP 1 to 12 to ensure every month is plotted
        for month in range(1, 13):
            count = data_map.get(month, 0)  # Use 0 if month has no data
            series.append(month, count)

        # OPTIONAL: Add markers so individual points are visible even if the line is flat
        series.setPointsVisible(True)
        series.setPointLabelsVisible(True)
        series.setPointLabelsFormat("@yPoint")
        series.setColor(QColor("#1A535C"))

        chart = QtCharts.QChart()
        chart.addSeries(series)
        chart.setTitle("Monthly Appointments")
        chart.setAnimationOptions(QtCharts.QChart.AnimationOption.SeriesAnimations)
        chart.legend().setVisible(False)

        # X-AXIS (Months 1-12)
        axis_x = QtCharts.QValueAxis()
        axis_x.setRange(1, 12)
        axis_x.setLabelFormat("%.0f")  # Force whole numbers (1, 2, 3...)
        axis_x.setTickCount(12)  # Show exactly 12 ticks
        axis_x.setTitleText("Month")
        chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        series.attachAxis(axis_x)

        # Y-AXIS (Count)
        axis_y = QtCharts.QValueAxis()
        axis_y.setLabelFormat("%.0f")  # Force whole numbers
        axis_y.setTitleText("Appointments")

        # Calculate dynamic range with buffer
        max_count = max(data_map.values()) if data_map else 0
        top_range = max_count + (5 if max_count < 5 else 2)
        axis_y.setRange(0, top_range)

        # Ensure integer ticks for Y axis
        if top_range <= 10:
            axis_y.setTickCount(int(top_range) + 1)

        chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series.attachAxis(axis_y)

        chart_view = QtCharts.QChartView(chart)
        chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.line_graph_layout.addWidget(chart_view)

    def populate_status_bar_chart(self, data):
        self._clear_layout(self.bar_graph_layout)
        if not data: return self._create_fallback(self.bar_graph_layout, "No Status Data")

        set0 = QtCharts.QBarSet("Count")
        set0.setColor(QColor("#1A535C"))
        categories = []

        # Find the maximum value to set the range properly
        max_val = 0
        for item in data:
            count = item['count']
            set0.append(count)
            categories.append(item['status'])
            if count > max_val: max_val = count

        series = QtCharts.QHorizontalBarSeries()
        series.append(set0)

        chart = QtCharts.QChart()
        chart.addSeries(series)
        chart.setTitle("Status Distribution")
        chart.setAnimationOptions(QtCharts.QChart.AnimationOption.SeriesAnimations)
        chart.legend().setVisible(False)

        # Y-Axis (Categories on the Left)
        axis_y = QtCharts.QBarCategoryAxis()
        axis_y.append(categories)
        chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series.attachAxis(axis_y)

        # X-Axis (Values on the Bottom) - FIXED FOR INTEGERS
        axis_x = QtCharts.QValueAxis()
        axis_x.setLabelFormat("%.0f")  # <--- Forces Whole Numbers (No Decimals)

        # Determine range. If max is 0 (empty), set to 1 to avoid crash.
        # Add a small buffer (+1 or +2) so the bar doesn't hit the edge.
        top_range = max_val + (1 if max_val < 5 else 2)
        axis_x.setRange(0, top_range)

        # Calculate tick count to ensure they land on integers
        # e.g., if range is 0-5, we want 6 ticks (0,1,2,3,4,5)
        if top_range <= 10:
            axis_x.setTickCount(int(top_range) + 1)

        chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        series.attachAxis(axis_x)

        chart_view = QtCharts.QChartView(chart)
        chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.bar_graph_layout.addWidget(chart_view)

    def populate_pie_chart(self, data):
        self._clear_layout(self.pie_layout)
        if not data: return self._create_fallback(self.pie_layout, "No Data")

        series = QtCharts.QPieSeries()

        # 1. Calculate Total for Percentages
        total_count = sum(item['count'] for item in data)

        for item in data:
            # 2. Append Slice
            slice_item = series.append(item['status'], item['count'])

            # 3. Calculate & Set Percentage Label
            if total_count > 0:
                percentage = (item['count'] / total_count) * 100
                slice_item.setLabel(f"{item['status']}: {percentage:.1f}%")

            slice_item.setLabelVisible(True)

            # Optional: Explode the biggest slice for effect
            # if item['count'] == max(d['count'] for d in data):
            #     slice_item.setExploded(True)
            #     slice_item.setLabelVisible(True)

        chart = QtCharts.QChart()
        chart.addSeries(series)
        chart.setTitle("Appointment Status (%)")
        chart.legend().setAlignment(Qt.AlignmentFlag.AlignRight)

        chart_view = QtCharts.QChartView(chart)
        chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.pie_layout.addWidget(chart_view)

    def populate_doctor_chart(self, data):
        # 1. Clear previous chart
        if self.doc_layout.count():
            item = self.doc_layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()

        if not data:
            self.doc_layout.addWidget(QLabel("No Data Available"))
            return

        # 2. Prepare Data Set
        bar_set = QtCharts.QBarSet("Appointments")
        bar_set.setColor(QColor("#1A535C"))  # Teal Color
        bar_set.setLabelColor(QColor("white"))  # Text Color

        categories = []
        max_count = 0

        for row in data:
            # Get Last Name Only (e.g., "Dr. Gregory House" -> "House")
            name_parts = row['doctor_name'].split()
            last_name = name_parts[-1] if name_parts else row['doctor_name']

            categories.append(last_name)
            count = row['count']
            bar_set.append(count)
            if count > max_count: max_count = count

        # 3. Create Series & Apply Fix
        series = QtCharts.QBarSeries()
        series.append(bar_set)
        series.setLabelsVisible(True)

        # --- THE FIX: Force labels to stay INSIDE the bar ---
        # This prevents the label from jumping outside and becoming invisible (white-on-white)
        series.setLabelsPosition(QtCharts.QAbstractBarSeries.LabelsPosition.LabelsInsideEnd)

        # 4. Create Chart
        chart = QtCharts.QChart()
        chart.addSeries(series)
        chart.setTitle("Doctor Performance")
        chart.setAnimationOptions(QtCharts.QChart.AnimationOption.SeriesAnimations)
        chart.legend().setVisible(False)

        # 5. Setup Axes
        axis_x = QtCharts.QBarCategoryAxis()
        axis_x.append(categories)
        chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        series.attachAxis(axis_x)

        axis_y = QtCharts.QValueAxis()
        # Add 15% buffer to the top so the highest bar isn't crushed
        axis_y.setRange(0, max_count + (max_count * 0.15))
        axis_y.setLabelFormat("%.0f")  # Whole numbers only
        chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series.attachAxis(axis_y)

        # 6. Display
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