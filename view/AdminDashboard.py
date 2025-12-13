from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QTabWidget, QTableWidget,
                             QTableWidgetItem, QHeaderView, QFrame, QLineEdit,
                             QComboBox, QDateEdit, QMessageBox, QScrollArea)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont


class AdminWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Dashboard")
        self.setGeometry(100, 100, 1400, 800)

        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header
        header = self.create_header()
        main_layout.addWidget(header)

        # Tab Widget
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background-color: #f5f5f5;
            }
            QTabBar::tab {
                background-color: #e0e0e0;
                color: #333;
                padding: 12px 30px;
                margin-right: 2px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #0d7377;
                color: white;
            }
            QTabBar::tab:hover {
                background-color: #14a085;
                color: white;
            }
        """)

        # Add tabs
        self.tabs.addTab(self.create_dashboard_tab(), "Dashboard")
        self.tabs.addTab(self.create_users_tab(), "User Management")
        self.tabs.addTab(self.create_appointments_tab(), "Appointments")
        self.tabs.addTab(self.create_reports_tab(), "Reports")

        main_layout.addWidget(self.tabs)

        self.apply_styles()

    def create_header(self):
        header = QFrame()
        header.setFixedHeight(80)
        header.setStyleSheet("""
            QFrame {
                background-color: #0d7377;
                border-bottom: 3px solid #14a085;
            }
        """)

        layout = QHBoxLayout(header)
        layout.setContentsMargins(30, 0, 30, 0)

        # Title
        title = QLabel("Admin Dashboard")
        title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: white;
        """)
        layout.addWidget(title)

        layout.addStretch()

        # User info
        self.user_label = QLabel("Admin User")
        self.user_label.setStyleSheet("""
            font-size: 16px;
            color: white;
            margin-right: 20px;
        """)
        layout.addWidget(self.user_label)

        # Logout button
        self.btn_logout = QPushButton("Logout")
        self.btn_logout.setStyleSheet("""
            QPushButton {
                background-color: #323232;
                color: white;
                border: none;
                padding: 10px 25px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #454545;
            }
        """)
        layout.addWidget(self.btn_logout)

        return header

    def create_dashboard_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Statistics cards
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)

        # Total Users
        self.card_total_users = self.create_stat_card("Total Users", "0", "#3498db")
        stats_layout.addWidget(self.card_total_users)

        # Active Users
        self.card_active_users = self.create_stat_card("Active Users", "0", "#2ecc71")
        stats_layout.addWidget(self.card_active_users)

        # Total Appointments
        self.card_total_appointments = self.create_stat_card("Total Appointments", "0", "#9b59b6")
        stats_layout.addWidget(self.card_total_appointments)

        # Pending Appointments
        self.card_pending_appointments = self.create_stat_card("Pending", "0", "#e74c3c")
        stats_layout.addWidget(self.card_pending_appointments)

        layout.addLayout(stats_layout)

        # Recent activity section
        activity_label = QLabel("Recent System Activity")
        activity_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #333; margin-top: 10px;")
        layout.addWidget(activity_label)

        self.table_activity = QTableWidget()
        self.table_activity.setColumnCount(4)
        self.table_activity.setHorizontalHeaderLabels(["Timestamp", "User", "Action", "Details"])
        self.table_activity.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_activity.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table_activity.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table_activity)

        layout.addStretch()

        return widget

    def create_users_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Top section - Add/Search
        top_section = QHBoxLayout()

        # Add user button
        self.btn_add_user = QPushButton("+ Add New User")
        self.btn_add_user.setFixedHeight(40)
        self.btn_add_user.setStyleSheet("""
            QPushButton {
                background-color: #0d7377;
                color: white;
                border: none;
                padding: 10px 25px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #14a085;
            }
        """)
        top_section.addWidget(self.btn_add_user)

        top_section.addStretch()

        # Search
        search_label = QLabel("Search:")
        search_label.setStyleSheet("font-size: 14px; color: #333;")
        top_section.addWidget(search_label)

        self.input_user_search = QLineEdit()
        self.input_user_search.setPlaceholderText("Search by name, email, or role...")
        self.input_user_search.setFixedWidth(300)
        self.input_user_search.setFixedHeight(40)
        top_section.addWidget(self.input_user_search)

        # Filter by role
        filter_label = QLabel("Role:")
        filter_label.setStyleSheet("font-size: 14px; color: #333; margin-left: 15px;")
        top_section.addWidget(filter_label)

        self.combo_role_filter = QComboBox()
        self.combo_role_filter.addItems(["All Roles", "Admin", "Doctor", "Receptionist"])
        self.combo_role_filter.setFixedWidth(150)
        self.combo_role_filter.setFixedHeight(40)
        top_section.addWidget(self.combo_role_filter)

        layout.addLayout(top_section)

        # Users table
        self.table_users = QTableWidget()
        self.table_users.setColumnCount(7)
        self.table_users.setHorizontalHeaderLabels(
            ["User ID", "Name", "Email", "Role", "Status", "Created Date", "Actions"])
        self.table_users.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_users.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table_users.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table_users)

        return widget

    def create_appointments_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Filters
        filter_layout = QHBoxLayout()

        # Date filter
        date_label = QLabel("Date:")
        date_label.setStyleSheet("font-size: 14px; color: #333;")
        filter_layout.addWidget(date_label)

        self.input_appt_date_filter = QDateEdit()
        self.input_appt_date_filter.setDate(QDate.currentDate())
        self.input_appt_date_filter.setCalendarPopup(True)
        self.input_appt_date_filter.setFixedWidth(150)
        self.input_appt_date_filter.setFixedHeight(40)
        filter_layout.addWidget(self.input_appt_date_filter)

        # Status filter
        status_label = QLabel("Status:")
        status_label.setStyleSheet("font-size: 14px; color: #333; margin-left: 15px;")
        filter_layout.addWidget(status_label)

        self.combo_appt_status_filter = QComboBox()
        self.combo_appt_status_filter.addItems(["All Status", "Pending", "Confirmed", "Completed", "Cancelled"])
        self.combo_appt_status_filter.setFixedWidth(150)
        self.combo_appt_status_filter.setFixedHeight(40)
        filter_layout.addWidget(self.combo_appt_status_filter)

        # Refresh button
        self.btn_refresh_appointments = QPushButton("Refresh")
        self.btn_refresh_appointments.setFixedHeight(40)
        self.btn_refresh_appointments.setStyleSheet("""
            QPushButton {
                background-color: #0d7377;
                color: white;
                border: none;
                padding: 10px 25px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #14a085;
            }
        """)
        filter_layout.addWidget(self.btn_refresh_appointments)

        filter_layout.addStretch()

        layout.addLayout(filter_layout)

        # Appointments table
        self.table_appointments = QTableWidget()
        self.table_appointments.setColumnCount(8)
        self.table_appointments.setHorizontalHeaderLabels([
            "Appt ID", "Patient", "Doctor", "Type", "Date", "Time", "Status", "Actions"
        ])
        self.table_appointments.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_appointments.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table_appointments.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table_appointments)

        return widget

    def create_reports_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QLabel("System Reports & Analytics")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #333;")
        layout.addWidget(title)

        # Report options
        reports_grid = QHBoxLayout()
        reports_grid.setSpacing(20)

        # User Activity Report
        report1 = self.create_report_card(
            "User Activity Report",
            "View detailed user login and activity logs",
            "Generate Report"
        )
        reports_grid.addWidget(report1)

        # Appointment Statistics
        report2 = self.create_report_card(
            "Appointment Statistics",
            "Analyze appointment trends and patterns",
            "View Statistics"
        )
        reports_grid.addWidget(report2)

        # System Usage
        report3 = self.create_report_card(
            "System Usage Report",
            "Monitor overall system performance and usage",
            "Generate Report"
        )
        reports_grid.addWidget(report3)

        layout.addLayout(reports_grid)

        layout.addStretch()

        return widget

    def create_stat_card(self, title, value, color):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-left: 5px solid {color};
                border-radius: 8px;
                padding: 20px;
            }}
        """)
        card.setFixedHeight(120)

        layout = QVBoxLayout(card)

        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 14px; color: #666; font-weight: normal;")
        layout.addWidget(title_label)

        value_label = QLabel(value)
        value_label.setStyleSheet(f"font-size: 32px; color: {color}; font-weight: bold;")
        value_label.setObjectName(f"value_{title.replace(' ', '_').lower()}")
        layout.addWidget(value_label)

        return card

    def create_report_card(self, title, description, button_text):
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 20px;
            }
        """)
        card.setFixedHeight(180)

        layout = QVBoxLayout(card)

        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 16px; color: #333; font-weight: bold;")
        layout.addWidget(title_label)

        desc_label = QLabel(description)
        desc_label.setStyleSheet("font-size: 12px; color: #666; margin-top: 10px;")
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)

        layout.addStretch()

        btn = QPushButton(button_text)
        btn.setStyleSheet("""
            QPushButton {
                background-color: #0d7377;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #14a085;
            }
        """)
        layout.addWidget(btn)

        return card

    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 5px;
                gridline-color: #e0e0e0;
                color:black
            }
            QTableWidget::item {
                padding: 10px;
            }
            QTableWidget::item:selected {
                background-color: #0d7377;
                color: white;
            }
            QHeaderView::section {
                background-color: #0d7377;
                color: white;
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: 13px;
            }
            QLineEdit, QComboBox, QDateEdit {
                padding: 8px;
                border: 2px solid #ddd;
                border-radius: 5px;
                background-color: white;
                font-size: 13px;
            }
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
                border: 2px solid #0d7377;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #666;
                margin-right: 10px;
            }
        """)

    def clear_form(self):
        """Clear all input fields"""
        pass