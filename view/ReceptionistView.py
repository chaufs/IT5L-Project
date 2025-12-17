from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QPushButton, QLabel, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QFrame, QLineEdit, QTextEdit, QDateEdit,
    QComboBox, QScrollArea, QGridLayout, QSpinBox, QGraphicsDropShadowEffect,
    QApplication, QMessageBox, QCalendarWidget
)

from PyQt6.QtGui import QPixmap, QFont, QIcon, QColor, QTextCharFormat, QPainter
from PyQt6.QtCore import Qt, QDate, pyqtSignal, QSize, QTimer
import os
import sys

# ==========================================
# GLOBAL STYLE FOR POPUPS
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
        background-color: #48757D;
    }
"""


# ==========================================
# CUSTOM CALENDAR WIDGET
# ==========================================
class CustomCalendarWidget(QCalendarWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        # 1. Style the Sunday Header (S M T W T F S)
        fmt = QTextCharFormat()
        fmt.setForeground(QColor("#D32F2F"))
        self.setWeekdayTextFormat(Qt.DayOfWeek.Sunday, fmt)

    def paintCell(self, painter, rect, date):
        is_selected = (date == self.selectedDate())
        is_sunday = (date.dayOfWeek() == Qt.DayOfWeek.Sunday)
        is_current_month = (date.month() == self.monthShown())

        if is_selected:
            color = QColor("white")
        elif not is_current_month:
            color = QColor("#CCCCCC")
        elif is_sunday:
            color = QColor("#D32F2F")
        else:
            color = QColor("black")

        painter.save()
        painter.setPen(color)
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(date.day()))
        painter.restore()


# ==========================================
# CUSTOM STAT CARD
# ==========================================
class ClickableStatCard(QFrame):
    clicked = pyqtSignal()

    def __init__(self, value, label, color):
        super().__init__()
        self.setFixedSize(280, 130)
        self.setStyleSheet(f"""
            QFrame {{ background-color: {color}; border-radius: 12px; }}
            QFrame:hover {{ background-color: #48757D; cursor: pointer; }}
        """)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        card_layout = QVBoxLayout(self)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(10)

        self.value_label = QLabel(value)
        self.value_label.setFont(QFont("Arial", 36, QFont.Weight.Bold))
        self.value_label.setStyleSheet("color: white; background: transparent;")
        self.value_label.setObjectName("stat_value")

        text_label = QLabel(label)
        text_label.setFont(QFont("Arial", 13))
        text_label.setStyleSheet("color: white; background: transparent;")
        text_label.setWordWrap(True)

        card_layout.addWidget(self.value_label)
        card_layout.addWidget(text_label)
        card_layout.addStretch()

    def mousePressEvent(self, event):
        self.clicked.emit()
        super().mousePressEvent(event)


# ==========================================
# MAIN WINDOW
# ==========================================

class DashboardWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.controller = None
        self.setWindowTitle("Receptionist Dashboard")
        self.showFullScreen()
        # Apply global style to main window so popups inherit if needed
        self.setStyleSheet(f"background-color: #E7F0EF; {MESSAGE_BOX_STYLE}")

        # === 1. IMAGE PATH SETUP ===
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        self.image_dir = os.path.join(project_root, "images")

        # MAIN LAYOUT
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # =======================
        # SIDEBAR
        # =======================
        sidebar = QFrame()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("background-color: #1A535C;")
        side_layout = QVBoxLayout(sidebar)
        side_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        side_layout.setSpacing(15)
        side_layout.setContentsMargins(20, 30, 20, 30)

        # LOGO
        logo_container = QLabel()
        logo_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_container.setContentsMargins(0, 20, 0, 10)

        logo_path = os.path.join(self.image_dir, "LOGO.png")
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            scaled_pixmap = pixmap.scaled(130, 130, Qt.AspectRatioMode.KeepAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation)
            logo_container.setPixmap(scaled_pixmap)
        else:
            logo_container.setText("CLINIC SYSTEM")
            logo_container.setStyleSheet("color: white; font-size: 20px; font-weight: bold;")

        side_layout.addWidget(logo_container)

        self.name_label = QLabel("Receptionist")
        self.name_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        self.name_label.setStyleSheet("color: white;")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side_layout.addWidget(self.name_label)

        sep = QFrame()
        sep.setFixedHeight(2)
        sep.setStyleSheet("background-color: rgba(255,255,255,0.2);")
        side_layout.addWidget(sep)

        # BUTTON STYLES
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
                background-color: #48757D;
            }
            QPushButton:checked {
                background-color: #062E32;
                font-weight: bold;
            }
        """

        # Dashboard Button
        self.btn_dashboard = QPushButton("   Dashboard")
        self.btn_dashboard.setCheckable(True)
        self.btn_dashboard.setStyleSheet(btn_style)
        self.btn_dashboard.setAutoExclusive(True)

        icon_path_home = os.path.join(self.image_dir, "HomeLogo.png")
        if os.path.exists(icon_path_home):
            self.btn_dashboard.setIcon(QIcon(icon_path_home))
            self.btn_dashboard.setIconSize(QSize(28, 28))

        # Make Appointment Button
        self.btn_make_appointment = QPushButton("   Make Appointment")
        self.btn_make_appointment.setCheckable(True)
        self.btn_make_appointment.setStyleSheet(btn_style)
        self.btn_make_appointment.setAutoExclusive(True)

        icon_path_cal = os.path.join(self.image_dir, "calendar.png")
        if os.path.exists(icon_path_cal):
            self.btn_make_appointment.setIcon(QIcon(icon_path_cal))
            self.btn_make_appointment.setIconSize(QSize(24, 24))

        self.btn_dashboard.setChecked(True)
        side_layout.addWidget(self.btn_dashboard)
        side_layout.addWidget(self.btn_make_appointment)
        side_layout.addStretch()

        # Logout Button
        self.btn_logout = QPushButton("   Logout")
        self.btn_logout.setStyleSheet(btn_style)
        self.btn_logout.clicked.connect(self.logout)

        icon_path_exit = os.path.join(self.image_dir, "exit.png")
        if os.path.exists(icon_path_exit):
            self.btn_logout.setIcon(QIcon(icon_path_exit))
            self.btn_logout.setIconSize(QSize(24, 24))

        side_layout.addWidget(self.btn_logout)

        main_layout.addWidget(sidebar)

        # =======================
        # STACKED PAGES
        # =======================
        self.pages = QStackedWidget()
        main_layout.addWidget(self.pages)

        self.dashboard_page = self.create_dashboard_page()
        self.appointment_page = self.create_make_appointment_page()

        self.pages.addWidget(self.dashboard_page)
        self.pages.addWidget(self.appointment_page)

        self.btn_dashboard.clicked.connect(lambda: self.switch_to_dashboard())
        self.btn_make_appointment.clicked.connect(lambda: self.pages.setCurrentWidget(self.appointment_page))

    def set_controller(self, controller):
        self.controller = controller
        try:
            self.controller.load_doctors()
            self.controller.load_appointment_types()
            self.controller.load_dashboard_stats()
            self.controller.load_appointments('all')
            self.controller.setup_connections()
        except Exception:
            pass

    def switch_to_dashboard(self):
        self.pages.setCurrentWidget(self.dashboard_page)
        if self.controller: self.controller.load_dashboard_stats()

    # ===============================================
    # LOGOUT (FIXED: VISIBLE MESSAGE BOX)
    # ===============================================
    def logout(self):
        """Standard logout with confirmation and safe window switching"""
        msg = QMessageBox(self)
        msg.setWindowTitle("Confirm Logout")
        msg.setText("Are you sure you want to logout?")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)

        # Apply the explicit style to this message box
        msg.setStyleSheet(MESSAGE_BOX_STYLE)

        icon_path = os.path.join(self.image_dir, "exit.png")
        if os.path.exists(icon_path):
            msg.setWindowIcon(QIcon(icon_path))
        else:
            msg.setIcon(QMessageBox.Icon.Question)

        if msg.exec() == QMessageBox.StandardButton.Yes:
            self.hide()
            QTimer.singleShot(100, self.perform_logout_switch)

    def perform_logout_switch(self):
        try:
            from controllers.LoginControl import LoginController
            self.login_controller = LoginController()
            self.login_controller.show_login()
            self.close()
        except Exception as e:
            print(f"❌ Error during logout: {e}")
            self.show()

    # ===============================================
    # DASHBOARD PAGE
    # ===============================================
    def create_dashboard_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(25)

        title = QLabel("Dashboard Overview")
        title.setFont(QFont("Arial", 26, QFont.Weight.Bold))
        title.setStyleSheet("color: #1A535C;")
        layout.addWidget(title)

        stats_row = QHBoxLayout()
        stats_row.setSpacing(20)

        self.total_card = ClickableStatCard("0", "Total Appointments", "#1A535C")
        self.pending_card = ClickableStatCard("0", "Pending", "#1A535C")
        self.today_card = ClickableStatCard("0", "Today's Appointments", "#1A535C")

        self.total_card.clicked.connect(self.on_total_card_clicked)
        self.pending_card.clicked.connect(self.on_pending_card_clicked)
        self.today_card.clicked.connect(self.on_today_card_clicked)

        stats_row.addWidget(self.total_card)
        stats_row.addWidget(self.pending_card)
        stats_row.addWidget(self.today_card)
        stats_row.addStretch()

        layout.addLayout(stats_row)

        self.filter_label = QLabel("Showing: All Appointments")
        self.filter_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        self.filter_label.setStyleSheet("color: #1A535C; margin-top: 10px;")
        layout.addWidget(self.filter_label)

        appointments_frame = QFrame()
        appointments_frame.setStyleSheet("background-color: white; border-radius: 12px;")
        appointments_frame.setMinimumHeight(400)

        appt_layout = QVBoxLayout(appointments_frame)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background-color: transparent;")

        self.appointments_container = QWidget()
        self.appointments_layout = QVBoxLayout(self.appointments_container)
        self.appointments_layout.setSpacing(12)
        self.appointments_layout.setContentsMargins(20, 20, 20, 20)
        self.appointments_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll.setWidget(self.appointments_container)
        appt_layout.addWidget(scroll)
        layout.addWidget(appointments_frame)

        return page

    def update_dashboard_stats(self, stats):
        if self.total_card.findChild(QLabel, "stat_value"):
            self.total_card.findChild(QLabel, "stat_value").setText(str(stats.get('total_appointments', 0)))
        if self.pending_card.findChild(QLabel, "stat_value"):
            self.pending_card.findChild(QLabel, "stat_value").setText(str(stats.get('pending_appointments', 0)))
        if self.today_card.findChild(QLabel, "stat_value"):
            self.today_card.findChild(QLabel, "stat_value").setText(str(stats.get('today_appointments', 0)))

    # ===============================================
    # MAKE APPOINTMENT PAGE (FIXED: VISIBLE INPUTS/DROPDOWNS)
    # ===============================================
    def create_make_appointment_page(self):
        page = QWidget()

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background-color: transparent;")

        scroll_content = QWidget()
        layout = QVBoxLayout(scroll_content)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(20)

        title = QLabel("Create New Appointment")
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        title.setStyleSheet("color: black;")
        layout.addWidget(title)

        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                padding: 20px;
            }
        """)
        form_layout = QGridLayout(form_frame)
        form_layout.setSpacing(15)
        form_layout.setContentsMargins(10, 10, 10, 10)

        # 1. SETUP IMAGE PATH FOR CSS
        arrow_icon_path = os.path.join(self.image_dir, "dropdawn.png").replace("\\", "/")

        # 2. INPUT STYLES - FIXED TO SHOW TEXT (COLOR: #333)
        input_style = f"""
            QLineEdit, QDateEdit, QComboBox, QTextEdit, QSpinBox {{
                background-color: #F8F9FA;
                border: 1px solid #DDD;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
                color: #333333; /* CRITICAL: DARK TEXT */
            }}
            QLineEdit:focus, QDateEdit:focus, QComboBox:focus, QTextEdit:focus, QSpinBox:focus {{
                border: 2px solid #1A535C;
                background-color: white;
            }}

            /* Fix Invisible Dropdowns */
            QComboBox::drop-down {{
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 30px; 
                border-left: 1px solid #DDD;
                background-color: transparent; 
            }}
            QComboBox::down-arrow {{
                image: url({arrow_icon_path});
                width: 16px; 
                height: 16px;
            }}

            /* THIS SECTION FIXES THE INVISIBLE LIST ITEMS */
            QComboBox QAbstractItemView {{
                background-color: white; 
                color: #333333; 
                selection-background-color: #1A535C; 
                selection-color: white;
                border: 1px solid #ddd;
                outline: none;
            }}
        """

        compact_calendar_style = f"""
                QDateEdit {{
                    background-color: #F8F9FA;
                    border: 1px solid #DDD;
                    border-radius: 6px;
                    padding: 8px 12px;
                    font-size: 13px;
                    color: black;
                }}
                QDateEdit::drop-down {{
                    subcontrol-origin: padding;
                    subcontrol-position: top right;
                    width: 30px;
                    border-left: 0px; 
                }}
                QDateEdit::down-arrow {{
                    image: url({arrow_icon_path});
                    width: 16px;
                    height: 16px;
                }}
                QCalendarWidget {{
                    background-color: white;
                    border: 1px solid #1A535C;
                    border-radius: 8px;
                }}
                QCalendarWidget QWidget#qt_calendar_navigationbar {{
                    background-color: #1A535C;
                    min-height: 28px;
                    border-top-left-radius: 8px;
                    border-top-right-radius: 8px;
                }}
                QCalendarWidget QToolButton {{
                    color: white;
                    font-weight: bold;
                    background: transparent;
                    border: none;
                    font-size: 12px;
                    padding: 2px;
                    height: 20px;
                }}
                QCalendarWidget QToolButton:hover {{
                    background-color: rgba(255,255,255,0.2);
                    border-radius: 4px;
                }}
                QCalendarWidget QToolButton#qt_calendar_prevmonth, 
                QCalendarWidget QToolButton#qt_calendar_nextmonth {{
                    qproperty-iconSize: 16px 16px;
                }}
                QCalendarWidget QTableView {{
                    alternate-background-color: white;
                    selection-background-color: transparent;
                    font-size: 11px;
                    margin-top: 5px;
                }}
                QCalendarWidget QHeaderView::section {{
                    background-color: white;
                    color: #1A535C;
                    font-weight: bold;
                    padding: 2px;
                    border: none;
                    font-size: 11px;
                    border-bottom: 1px solid #eee;
                }}
                QCalendarWidget QTableView::item {{
                    height: 24px;
                    width: 24px;
                    margin: 1px;
                    border-radius: 4px;
                    color: #333;
                }}
                QCalendarWidget QTableView::item:hover {{
                    background-color: #E7F0EF;
                    color: #1A535C;
                }}
                QCalendarWidget QTableView::item:selected {{
                    background-color: #1A535C;
                    color: white;
                    border-radius: 4px;
                }}
                """

        row = 0
        input_height = 40

        # === ROW 0: First Name & Middle Name ===
        lbl_fn = QLabel("First Name *")
        lbl_fn.setStyleSheet("color: black; font-weight: bold;")
        self.input_firstname = QLineEdit()
        self.input_firstname.setStyleSheet(input_style)
        self.input_firstname.setFixedHeight(input_height)

        lbl_mn = QLabel("Middle Name")
        lbl_mn.setStyleSheet("color: black; font-weight: bold;")
        self.input_middlename = QLineEdit()
        self.input_middlename.setStyleSheet(input_style)
        self.input_middlename.setFixedHeight(input_height)
        self.input_middlename.setPlaceholderText("(Optional)")

        form_layout.addWidget(lbl_fn, 0, 0)
        form_layout.addWidget(self.input_firstname, 0, 1)
        form_layout.addWidget(lbl_mn, 0, 2)
        form_layout.addWidget(self.input_middlename, 0, 3)

        # === ROW 1: Last Name & Phone ===
        lbl_ln = QLabel("Last Name *")
        lbl_ln.setStyleSheet("color: black; font-weight: bold;")
        self.input_lastname = QLineEdit()
        self.input_lastname.setStyleSheet(input_style)
        self.input_lastname.setFixedHeight(input_height)

        lbl_ph = QLabel("Phone *")
        lbl_ph.setStyleSheet("color: black; font-weight: bold;")
        self.input_phone = QLineEdit()
        self.input_phone.setStyleSheet(input_style)
        self.input_phone.setFixedHeight(input_height)

        form_layout.addWidget(lbl_ln, 1, 0)
        form_layout.addWidget(self.input_lastname, 1, 1)
        form_layout.addWidget(lbl_ph, 1, 2)
        form_layout.addWidget(self.input_phone, 1, 3)

        # === ROW 2: Age & Gender ===
        lbl_age = QLabel("Age *")
        lbl_age.setStyleSheet("color: black; font-weight: bold;")
        self.input_age = QSpinBox()
        self.input_age.setRange(0, 150)
        self.input_age.setValue(20)
        self.input_age.setStyleSheet(input_style)
        self.input_age.setFixedHeight(input_height)

        lbl_gen = QLabel("Gender *")
        lbl_gen.setStyleSheet("color: black; font-weight: bold;")
        self.input_gender = QComboBox()
        self.input_gender.addItems(["Select Gender", "Male", "Female", "Other"])
        self.input_gender.setStyleSheet(input_style)
        self.input_gender.setFixedHeight(input_height)

        form_layout.addWidget(lbl_age, 2, 0)
        form_layout.addWidget(self.input_age, 2, 1)
        form_layout.addWidget(lbl_gen, 2, 2)
        form_layout.addWidget(self.input_gender, 2, 3)

        # === ROW 3: Birthdate & Email ===
        lbl_dob = QLabel("Birthdate *")
        lbl_dob.setStyleSheet("color: black; font-weight: bold;")
        self.input_birthdate = QDateEdit()
        self.input_birthdate.setCalendarPopup(True)
        self.input_birthdate.setDate(QDate.currentDate().addYears(-20))
        self.input_birthdate.setDisplayFormat("MM/dd/yyyy")
        self.input_birthdate.setStyleSheet(compact_calendar_style)
        self.input_birthdate.setFixedHeight(input_height)

        custom_cal_dob = CustomCalendarWidget(self.input_birthdate)
        custom_cal_dob.setMinimumSize(240, 240)
        self.input_birthdate.setCalendarWidget(custom_cal_dob)

        lbl_email = QLabel("Email")
        lbl_email.setStyleSheet("color: black; font-weight: bold;")
        self.input_email = QLineEdit()
        self.input_email.setStyleSheet(input_style)
        self.input_email.setFixedHeight(input_height)

        form_layout.addWidget(lbl_dob, 3, 0)
        form_layout.addWidget(self.input_birthdate, 3, 1)
        form_layout.addWidget(lbl_email, 3, 2)
        form_layout.addWidget(self.input_email, 3, 3)

        # === ROW 4: Address (Full Width) ===
        lbl_addr = QLabel("Address *")
        lbl_addr.setStyleSheet("color: black; font-weight: bold;")
        self.input_address = QLineEdit()
        self.input_address.setStyleSheet(input_style)
        self.input_address.setFixedHeight(input_height)

        form_layout.addWidget(lbl_addr, 4, 0)
        form_layout.addWidget(self.input_address, 4, 1, 1, 3)

        # === ROW 5: Appointment Date & Doctor ===
        lbl_date = QLabel("Date *")
        lbl_date.setStyleSheet("color: black; font-weight: bold;")
        self.input_appt_date = QDateEdit()
        self.input_appt_date.setCalendarPopup(True)
        self.input_appt_date.setDate(QDate.currentDate())
        self.input_appt_date.setStyleSheet(compact_calendar_style)
        self.input_appt_date.setFixedHeight(input_height)

        custom_cal_appt = CustomCalendarWidget(self.input_appt_date)
        custom_cal_appt.setMinimumSize(240, 240)
        self.input_appt_date.setCalendarWidget(custom_cal_appt)

        self.input_appt_date.dateChanged.connect(self.on_doctor_or_date_changed)

        lbl_doc = QLabel("Doctor *")
        lbl_doc.setStyleSheet("color: black; font-weight: bold;")
        self.input_doctor = QComboBox()
        self.input_doctor.setStyleSheet(input_style)
        self.input_doctor.setFixedHeight(input_height)
        self.input_doctor.currentIndexChanged.connect(self.on_doctor_or_date_changed)

        form_layout.addWidget(lbl_date, 5, 0)
        form_layout.addWidget(self.input_appt_date, 5, 1)
        form_layout.addWidget(lbl_doc, 5, 2)
        form_layout.addWidget(self.input_doctor, 5, 3)

        # === ROW 6: Type & Time ===
        lbl_type = QLabel("Type *")
        lbl_type.setStyleSheet("color: black; font-weight: bold;")
        self.input_appt_type = QComboBox()
        self.input_appt_type.setStyleSheet(input_style)
        self.input_appt_type.setFixedHeight(input_height)

        lbl_time = QLabel("Time *")
        lbl_time.setStyleSheet("color: black; font-weight: bold;")
        self.input_time_slot = QComboBox()
        self.input_time_slot.setStyleSheet(input_style)
        self.input_time_slot.setFixedHeight(input_height)

        form_layout.addWidget(lbl_type, 6, 0)
        form_layout.addWidget(self.input_appt_type, 6, 1)
        form_layout.addWidget(lbl_time, 6, 2)
        form_layout.addWidget(self.input_time_slot, 6, 3)

        # === ROW 7: Reason (Full Width) ===
        lbl_rsn = QLabel("Reason *")
        lbl_rsn.setStyleSheet("color: black; font-weight: bold;")
        self.input_concern = QTextEdit()
        self.input_concern.setStyleSheet(input_style)
        self.input_concern.setFixedHeight(80)

        form_layout.addWidget(lbl_rsn, 7, 0, Qt.AlignmentFlag.AlignTop)
        form_layout.addWidget(self.input_concern, 7, 1, 1, 3)

        layout.addWidget(form_frame)

        submit_btn = QPushButton("Submit Appointment")
        submit_btn.setFixedSize(200, 50)
        submit_btn.setStyleSheet(
            "background-color: #1A535C; color: white; border-radius: 8px; font-weight: bold; font-size: 14px;")
        submit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        submit_btn.clicked.connect(self.handle_submit)

        layout.addWidget(submit_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        scroll.setWidget(scroll_content)

        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

        return page

    # ===============================================
    # HELPER METHODS
    # ===============================================
    def handle_submit(self):
        if self.controller: self.controller.submit_appointment()

    def clear_form(self):
        self.input_firstname.clear()
        self.input_middlename.clear()
        self.input_lastname.clear()
        self.input_age.setValue(20)
        self.input_birthdate.setDate(QDate.currentDate().addYears(-20))
        self.input_gender.setCurrentIndex(0)
        self.input_phone.clear()
        self.input_email.clear()
        self.input_address.clear()
        self.input_appt_date.setDate(QDate.currentDate())
        self.input_time_slot.setCurrentIndex(0)
        self.input_doctor.setCurrentIndex(0)
        self.input_appt_type.setCurrentIndex(0)
        self.input_concern.clear()

    def on_doctor_or_date_changed(self):
        if self.controller: self.controller.update_available_time_slots()

    def on_total_card_clicked(self):
        if self.controller:
            self.filter_label.setText("Showing: All Appointments")
            self.controller.filter_all_appointments()

    def on_pending_card_clicked(self):
        if self.controller:
            self.filter_label.setText("Showing: Pending Appointments")
            self.controller.filter_pending_appointments()

    def on_today_card_clicked(self):
        if self.controller:
            self.filter_label.setText("Showing: Today's Appointments")
            self.controller.filter_today_appointments()

    def display_appointments(self, appointments, filter_type='all'):
        while self.appointments_layout.count():
            item = self.appointments_layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()

        if not appointments:
            lbl = QLabel("No appointments found.")
            lbl.setStyleSheet("color: #888; font-size: 14px;")
            self.appointments_layout.addWidget(lbl)
        else:
            for appt in appointments:
                self.appointments_layout.addWidget(self.create_appointment_card(appt))

        self.appointments_layout.addStretch()

    # ===============================================
    # APPOINTMENT CARD CREATION
    # ===============================================
    def create_appointment_card(self, appointment):
        card = QFrame()
        card.setObjectName("appt_card")
        card.setMinimumHeight(125)

        card.setStyleSheet("""
            QFrame#appt_card {
                background-color: white;
                border-radius: 10px;
                border: 2px solid #1A535C; 
                border-left: 5px solid #1A535C;
            }
            QFrame#appt_card:hover {
                background-color: #f8fcfc;
                border-color: #14A085;
            }
            QLabel {
                background-color: transparent;
                border: none;
                padding: 0px;
            }
        """)

        main_layout = QHBoxLayout(card)
        main_layout.setContentsMargins(15, 15, 20, 15)
        main_layout.setSpacing(15)

        # LEFT
        left_layout = QVBoxLayout()
        left_layout.setSpacing(5)

        code_label = QLabel(f"#{appointment.get('appointment_code', '---')}")
        code_label.setStyleSheet("color: #888; font-size: 11px; font-weight: bold;")

        status = appointment.get('status', 'pending').upper()
        status_colors = {
            'PENDING': '#f39c12',
            'APPROVED': '#27ae60',
            'COMPLETED': '#2980b9',
            'CANCELLED': '#1A535C',
            'NO_SHOW': '#7f8c8d'
        }
        color = status_colors.get(status, '#7f8c8d')

        status_label = QLabel(status)
        status_label.setStyleSheet(
            f"background-color: {color}; color: white; border-radius: 4px; padding: 4px 8px; font-size: 10px; font-weight: bold;")
        status_label.setFixedWidth(90)
        status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        left_layout.addWidget(code_label)
        left_layout.addWidget(status_label)
        left_layout.addStretch()

        # MIDDLE
        middle_layout = QVBoxLayout()
        middle_layout.setSpacing(2)

        patient_label = QLabel(appointment.get('patient_name', 'Unknown'))
        patient_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #333;")

        details_text = f"{appointment.get('age', 0)} yrs • {appointment.get('gender', '-')} • {appointment.get('patient_code', '-')}"
        details_label = QLabel(details_text)
        details_label.setStyleSheet("color: #666; font-size: 12px;")

        doctor_label = QLabel(
            f"👨‍⚕️ Dr. {appointment.get('doctor_name', 'Unknown')} ({appointment.get('type_name', 'General')})")
        doctor_label.setStyleSheet("color: #1A535C; font-size: 12px; font-weight: 500; margin-top: 4px;")

        middle_layout.addWidget(patient_label)
        middle_layout.addWidget(details_label)
        middle_layout.addWidget(doctor_label)

        # Add Created At timestamp
        created_at = appointment.get('created_at', '')
        if created_at:
            if hasattr(created_at, 'strftime'):
                created_str = created_at.strftime('%b %d, %Y %I:%M %p')
            else:
                created_str = str(created_at)
            created_label = QLabel(f"📅 Created: {created_str}")
            created_label.setStyleSheet("color: #888; font-size: 10px; font-style: italic; margin-top: 2px;")
            middle_layout.addWidget(created_label)

        middle_layout.addStretch()

        # RIGHT
        right_layout = QVBoxLayout()
        right_layout.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        right_layout.setSpacing(2)

        date_obj = appointment.get('appointment_date')
        date_str = date_obj.strftime('%b %d, %Y') if hasattr(date_obj, 'strftime') else str(date_obj)

        date_label = QLabel(date_str)
        date_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #333;")
        date_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        start = str(appointment.get('start_time', ''))[:5]
        end = str(appointment.get('end_time', ''))[:5]
        time_label = QLabel(f"{start} - {end}")
        time_label.setStyleSheet("font-size: 18px; color: #1A535C; font-weight: bold;")
        time_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        right_layout.addWidget(date_label)
        right_layout.addWidget(time_label)

        # BUTTON LOGIC - Check if today and pending
        is_today = False
        today_str = QDate.currentDate().toString("yyyy-MM-dd")
        appt_date_str = date_obj.strftime('%Y-%m-%d') if hasattr(date_obj, 'strftime') else str(date_obj)

        if appt_date_str == today_str:
            is_today = True

        # Show buttons based on status
        if status == 'PENDING':
            right_layout.addSpacing(10)

            btn_container = QHBoxLayout()
            btn_container.setSpacing(8)

            btn_cancel = QPushButton(" Cancel")
            btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_cancel.setFixedSize(90, 32)
            btn_cancel.setStyleSheet("""
                QPushButton { background-color: #dc3545; color: white; border: none; border-radius: 5px; padding: 6px 10px; font-size: 11px; font-weight: bold; }
                QPushButton:hover { background-color: #48757D; }
            """)
            btn_cancel.clicked.connect(lambda: self.controller.cancel_appointment(appointment['appointment_id']))
            btn_container.addWidget(btn_cancel)

            if is_today:
                btn_complete = QPushButton(" Complete")
                btn_complete.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_complete.setFixedSize(90, 32)
                btn_complete.setStyleSheet("""
                    QPushButton { background-color: #27ae60; color: white; border: none; border-radius: 5px; padding: 6px 10px; font-size: 11px; font-weight: bold; }
                    QPushButton:hover { background-color: #229954; }
                """)
                btn_complete.clicked.connect(
                    lambda: self.controller.complete_appointment(appointment['appointment_id']))
                btn_container.addWidget(btn_complete)

            right_layout.addLayout(btn_container)

        right_layout.addStretch()

        main_layout.addLayout(left_layout, 1)
        main_layout.addLayout(middle_layout, 3)
        main_layout.addLayout(right_layout, 2)

        return card