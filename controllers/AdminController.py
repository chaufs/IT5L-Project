from PyQt6.QtWidgets import (QMessageBox, QPushButton, QTableWidgetItem,
                             QWidget, QHBoxLayout, QLabel, QDialog,
                             QVBoxLayout, QFormLayout, QLineEdit, QComboBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from view.AdminDashboard import AdminWindow


class AdminUserDialog(QDialog):
    """Dialog for adding or editing users"""

    def __init__(self, parent=None, mode="add", user_data=None):
        super().__init__(parent)

        self.mode = mode  # "add" or "edit"
        self.user_data = user_data

        if mode == "add":
            self.setWindowTitle("Add New User")
        else:
            self.setWindowTitle("Edit User")

        self.setFixedSize(500, 600)
        self.setup_ui()

        # If editing, populate fields
        if mode == "edit" and user_data:
            self.populate_fields()

    def setup_ui(self):
        """Setup the dialog UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)

        # Title
        title = QLabel("User Information")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #0d7377;")
        layout.addWidget(title)

        # Form layout
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        # Input styling
        input_style = """
            QLineEdit, QComboBox {
                padding: 8px;
                border: 2px solid #ddd;
                border-radius: 5px;
                background-color: white;
                font-size: 13px;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 2px solid #0d7377;
            }
        """

        # Username
        self.input_username = QLineEdit()
        self.input_username.setPlaceholderText("Enter username")
        self.input_username.setStyleSheet(input_style)
        form_layout.addRow("Username: *", self.input_username)

        # First Name
        self.input_firstname = QLineEdit()
        self.input_firstname.setPlaceholderText("Enter first name")
        self.input_firstname.setStyleSheet(input_style)
        form_layout.addRow("First Name: *", self.input_firstname)

        # Last Name
        self.input_lastname = QLineEdit()
        self.input_lastname.setPlaceholderText("Enter last name")
        self.input_lastname.setStyleSheet(input_style)
        form_layout.addRow("Last Name: *", self.input_lastname)

        # Email
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("user@example.com")
        self.input_email.setStyleSheet(input_style)
        form_layout.addRow("Email:", self.input_email)

        # Phone
        self.input_phone = QLineEdit()
        self.input_phone.setPlaceholderText("09XX-XXX-XXXX")
        self.input_phone.setStyleSheet(input_style)
        form_layout.addRow("Phone:", self.input_phone)

        # Role
        self.input_role = QComboBox()
        self.input_role.addItems(["admin", "doctor", "receptionist"])
        self.input_role.setStyleSheet(input_style)
        form_layout.addRow("Role: *", self.input_role)

        # Password (only for add mode)
        if self.mode == "add":
            self.input_password = QLineEdit()
            self.input_password.setPlaceholderText("Enter password")
            self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
            self.input_password.setStyleSheet(input_style)
            form_layout.addRow("Password: *", self.input_password)

            self.input_confirm_password = QLineEdit()
            self.input_confirm_password.setPlaceholderText("Confirm password")
            self.input_confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
            self.input_confirm_password.setStyleSheet(input_style)
            form_layout.addRow("Confirm Password: *", self.input_confirm_password)

        layout.addLayout(form_layout)

        # Required field note
        note = QLabel("* Required fields")
        note.setStyleSheet("color: #666; font-size: 11px; font-style: italic;")
        layout.addWidget(note)

        layout.addStretch()

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setFixedHeight(40)
        self.btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 10px 30px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        self.btn_cancel.clicked.connect(self.reject)

        self.btn_save = QPushButton("Save" if self.mode == "edit" else "Add User")
        self.btn_save.setFixedHeight(40)
        self.btn_save.setStyleSheet("""
            QPushButton {
                background-color: #0d7377;
                color: white;
                border: none;
                padding: 10px 30px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #14a085;
            }
        """)
        self.btn_save.clicked.connect(self.validate_and_accept)

        button_layout.addStretch()
        button_layout.addWidget(self.btn_cancel)
        button_layout.addWidget(self.btn_save)

        layout.addLayout(button_layout)

    def populate_fields(self):
        """Populate fields with existing user data"""
        if not self.user_data:
            return

        self.input_username.setText(self.user_data.get('username', ''))
        self.input_firstname.setText(self.user_data.get('firstname', ''))
        self.input_lastname.setText(self.user_data.get('lastname', ''))
        self.input_email.setText(self.user_data.get('email', ''))
        self.input_phone.setText(self.user_data.get('phone_number', ''))

        # Set role
        role = self.user_data.get('role', 'receptionist')
        index = self.input_role.findText(role)
        if index >= 0:
            self.input_role.setCurrentIndex(index)

    def validate_and_accept(self):
        """Validate form data before accepting"""
        # Get values
        username = self.input_username.text().strip()
        firstname = self.input_firstname.text().strip()
        lastname = self.input_lastname.text().strip()
        email = self.input_email.text().strip()

        # Validate required fields
        if not username:
            QMessageBox.warning(self, "Validation Error", "Username is required!")
            self.input_username.setFocus()
            return

        if not firstname:
            QMessageBox.warning(self, "Validation Error", "First name is required!")
            self.input_firstname.setFocus()
            return

        if not lastname:
            QMessageBox.warning(self, "Validation Error", "Last name is required!")
            self.input_lastname.setFocus()
            return

        # Validate password for add mode
        if self.mode == "add":
            password = self.input_password.text()
            confirm_password = self.input_confirm_password.text()

            if not password:
                QMessageBox.warning(self, "Validation Error", "Password is required!")
                self.input_password.setFocus()
                return

            if len(password) < 3:
                QMessageBox.warning(self, "Validation Error", "Password must be at least 3 characters!")
                self.input_password.setFocus()
                return

            if password != confirm_password:
                QMessageBox.warning(self, "Validation Error", "Passwords do not match!")
                self.input_confirm_password.setFocus()
                return

        # Validate email format (basic)
        if email and '@' not in email:
            QMessageBox.warning(self, "Validation Error", "Please enter a valid email address!")
            self.input_email.setFocus()
            return

        # If all validations pass
        self.accept()

    def get_data(self):
        """Get the form data as a dictionary"""
        data = {
            'username': self.input_username.text().strip(),
            'firstname': self.input_firstname.text().strip(),
            'lastname': self.input_lastname.text().strip(),
            'email': self.input_email.text().strip() if self.input_email.text().strip() else None,
            'phone_number': self.input_phone.text().strip() if self.input_phone.text().strip() else None,
            'role': self.input_role.currentText()
        }

        if self.mode == "add":
            data['password'] = self.input_password.text()

        return data


class AdminController:
    """
    Admin Controller for managing the admin dashboard
    Follows MVC pattern and integrates with existing DALLSys structure
    """

    def __init__(self, user_id, username):
        self.user_id = user_id
        self.username = username
        self.view = AdminWindow()
        self.model = None

        # Connect signals
        self.connect_signals()

        # Set user info
        self.view.user_label.setText(f"Admin: {username}")

        print(f"AdminController initialized for user: {username} (ID: {user_id})")

    def set_model(self, model):
        """Set the database model"""
        self.model = model
        print("AdminController: Model set successfully")

        # Load initial data after model is set
        try:
            self.load_dashboard_stats()
            self.load_users()
            self.load_appointments()
            self.load_activity()
            print("AdminController: Initial data loaded successfully")
        except Exception as e:
            print(f"Error loading initial data: {e}")
            import traceback
            traceback.print_exc()

    def connect_signals(self):
        """Connect all UI signals to controller methods"""
        # Header
        self.view.btn_logout.clicked.connect(self.logout)

        # Users tab
        self.view.btn_add_user.clicked.connect(self.add_user)
        self.view.input_user_search.textChanged.connect(self.search_users)
        self.view.combo_role_filter.currentTextChanged.connect(self.filter_users)

        # Appointments tab
        self.view.btn_refresh_appointments.clicked.connect(self.load_appointments)
        self.view.combo_appt_status_filter.currentTextChanged.connect(self.filter_appointments)
        self.view.input_appt_date_filter.dateChanged.connect(self.filter_appointments)

        # Tab change event
        self.view.tabs.currentChanged.connect(self.on_tab_changed)

    def on_tab_changed(self, index):
        """Handle tab change events"""
        try:
            # Refresh data when switching tabs
            if index == 0:  # Dashboard
                self.load_dashboard_stats()
                self.load_activity()
            elif index == 1:  # User Management
                self.load_users()
            elif index == 2:  # Appointments
                self.load_appointments()
        except Exception as e:
            print(f"Error on tab change: {e}")

    def show(self):
        """Show the admin window"""
        self.view.show()

    def logout(self):
        """Handle logout"""
        try:
            msg_box = QMessageBox(self.view)
            msg_box.setWindowTitle("Confirm Logout")
            msg_box.setIcon(QMessageBox.Icon.Question)
            msg_box.setText("Are you sure you want to logout?")
            msg_box.setStandardButtons(
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            msg_box.setDefaultButton(QMessageBox.StandardButton.No)

            msg_box.setStyleSheet("""
                QMessageBox {
                    background-color: #ffffff;
                }
                QMessageBox QLabel {
                    color: #333333;
                    font-size: 13px;
                    min-width: 300px;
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

            reply = msg_box.exec()

            if reply == QMessageBox.StandardButton.Yes:
                # Log activity
                if self.model:
                    self.model.log_activity(self.user_id, 'User Logout', f"{self.username} logged out")

                # Close admin window
                self.view.close()

                # Show login window
                from controllers.LoginControl import LoginController
                login_controller = LoginController()
                login_controller.show_login()
        except Exception as e:
            print(f"Error during logout: {e}")
            import traceback
            traceback.print_exc()

    # =====================================================
    # DASHBOARD METHODS
    # =====================================================

    def load_dashboard_stats(self):
        """Load dashboard statistics"""
        if not self.model:
            print("AdminController: Model not set, cannot load stats")
            return

        try:
            total_users = self.model.get_total_users()
            active_users = self.model.get_active_users()
            total_appointments = self.model.get_total_appointments()
            pending_appointments = self.model.get_pending_appointments()

            self.update_stat_card(self.view.card_total_users, str(total_users))
            self.update_stat_card(self.view.card_active_users, str(active_users))
            self.update_stat_card(self.view.card_total_appointments, str(total_appointments))
            self.update_stat_card(self.view.card_pending_appointments, str(pending_appointments))

            print(f"Dashboard stats loaded: Users={total_users}, Active={active_users}, "
                  f"Appointments={total_appointments}, Pending={pending_appointments}")

        except Exception as e:
            print(f"Error loading dashboard stats: {e}")
            import traceback
            traceback.print_exc()

    def update_stat_card(self, card, value):
        """Update a stat card value"""
        try:
            for child in card.findChildren(QLabel):
                obj_name = child.objectName()
                if obj_name and obj_name.startswith("value_"):
                    child.setText(value)
                    break
        except Exception as e:
            print(f"Error updating stat card: {e}")

    def load_activity(self):
        """Load recent system activity"""
        if not self.model:
            print("AdminController: Model not set, cannot load activity")
            return

        try:
            activities = self.model.get_recent_activity(limit=20)

            self.view.table_activity.setRowCount(0)

            for activity in activities:
                row = self.view.table_activity.rowCount()
                self.view.table_activity.insertRow(row)

                timestamp = activity['timestamp'].strftime('%Y-%m-%d %H:%M:%S') if activity.get('timestamp') else 'N/A'

                self.view.table_activity.setItem(row, 0, QTableWidgetItem(timestamp))
                self.view.table_activity.setItem(row, 1, QTableWidgetItem(activity.get('username', 'System')))
                self.view.table_activity.setItem(row, 2, QTableWidgetItem(activity.get('action', '')))
                self.view.table_activity.setItem(row, 3, QTableWidgetItem(activity.get('details', '')))

            print(f"Loaded {len(activities)} activity logs")

        except Exception as e:
            print(f"Error loading activity: {e}")
            import traceback
            traceback.print_exc()

    # =====================================================
    # USER MANAGEMENT METHODS
    # =====================================================

    def load_users(self):
        """Load all users into the table"""
        if not self.model:
            print("AdminController: Model not set, cannot load users")
            return

        try:
            users = self.model.get_all_users()

            self.view.table_users.setRowCount(0)

            for user in users:
                self.add_user_to_table(user)

            print(f"Loaded {len(users)} users")

        except Exception as e:
            print(f"Error loading users: {e}")
            import traceback
            traceback.print_exc()

    def add_user_to_table(self, user):
        """Add a single user to the table"""
        try:
            row = self.view.table_users.rowCount()
            self.view.table_users.insertRow(row)

            firstname = user.get('firstname') or ''
            lastname = user.get('lastname') or ''
            fullname = f"{firstname} {lastname}".strip() or user.get('username', 'N/A')

            self.view.table_users.setItem(row, 0, QTableWidgetItem(str(user.get('user_id', ''))))
            self.view.table_users.setItem(row, 1, QTableWidgetItem(fullname))
            self.view.table_users.setItem(row, 2, QTableWidgetItem(user.get('email') or 'N/A'))
            self.view.table_users.setItem(row, 3, QTableWidgetItem(user.get('role', '').capitalize()))

            # Status with color
            status = user.get('status', 'Active')
            status_item = QTableWidgetItem(status)
            if status == 'Active':
                status_item.setForeground(Qt.GlobalColor.darkGreen)
            else:
                status_item.setForeground(Qt.GlobalColor.red)
            self.view.table_users.setItem(row, 4, status_item)

            created_at = user.get('created_at')
            if created_at:
                created_at_str = created_at.strftime('%Y-%m-%d') if hasattr(created_at, 'strftime') else str(created_at)
            else:
                created_at_str = 'N/A'
            self.view.table_users.setItem(row, 5, QTableWidgetItem(created_at_str))

            # Action buttons
            actions_widget = self.create_user_action_buttons(user.get('user_id'), status)
            self.view.table_users.setCellWidget(row, 6, actions_widget)
        except Exception as e:
            print(f"Error adding user to table: {e}")

    def create_user_action_buttons(self, user_id, status):
        """Create action buttons for user row"""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(5, 2, 5, 2)
        layout.setSpacing(5)

        # Edit button
        btn_edit = QPushButton("Edit")
        btn_edit.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 5px 15px;
                border-radius: 3px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        btn_edit.clicked.connect(lambda: self.edit_user(user_id))
        layout.addWidget(btn_edit)

        # Deactivate/Activate button
        if status == 'Active':
            btn_status = QPushButton("Deactivate")
            btn_status.setStyleSheet("""
                QPushButton {
                    background-color: #e74c3c;
                    color: white;
                    border: none;
                    padding: 5px 15px;
                    border-radius: 3px;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #c0392b;
                }
            """)
            btn_status.clicked.connect(lambda: self.deactivate_user(user_id))
        else:
            btn_status = QPushButton("Activate")
            btn_status.setStyleSheet("""
                QPushButton {
                    background-color: #2ecc71;
                    color: white;
                    border: none;
                    padding: 5px 15px;
                    border-radius: 3px;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #27ae60;
                }
            """)
            btn_status.clicked.connect(lambda: self.activate_user(user_id))

        layout.addWidget(btn_status)

        return widget

    def add_user(self):
        """Show dialog to add new user"""
        try:
            dialog = AdminUserDialog(self.view, mode="add")

            if dialog.exec() == QDialog.DialogCode.Accepted:
                user_data = dialog.get_data()

                if not self.model:
                    QMessageBox.critical(self.view, "Error", "Database connection not available!")
                    return

                user_id = self.model.create_user(user_data)

                if user_id:
                    # Log activity
                    self.model.log_activity(
                        self.user_id,
                        'User Created',
                        f"Created new user: {user_data['firstname']} {user_data['lastname']} ({user_data['role']})"
                    )

                    QMessageBox.information(
                        self.view,
                        "Success",
                        f"User '{user_data['firstname']} {user_data['lastname']}' created successfully!"
                    )

                    self.load_users()
                    self.load_dashboard_stats()
                    self.load_activity()
                else:
                    QMessageBox.critical(
                        self.view,
                        "Error",
                        "Failed to create user. Username or email may already exist."
                    )

        except Exception as e:
            QMessageBox.critical(
                self.view,
                "Error",
                f"Error creating user: {str(e)}"
            )
            import traceback
            traceback.print_exc()

    def edit_user(self, user_id):
        """Edit existing user"""
        try:
            if not self.model:
                QMessageBox.critical(self.view, "Error", "Database connection not available!")
                return

            user = self.model.get_user_by_id(user_id)

            if not user:
                QMessageBox.warning(self.view, "Error", "User not found.")
                return

            dialog = AdminUserDialog(self.view, mode="edit", user_data=user)

            if dialog.exec() == QDialog.DialogCode.Accepted:
                updated_data = dialog.get_data()

                if self.model.update_user(user_id, updated_data):
                    # Log activity
                    self.model.log_activity(
                        self.user_id,
                        'User Updated',
                        f"Updated user: {updated_data['firstname']} {updated_data['lastname']}"
                    )

                    QMessageBox.information(
                        self.view,
                        "Success",
                        "User updated successfully!"
                    )
                    self.load_users()
                    self.load_activity()
                else:
                    QMessageBox.critical(
                        self.view,
                        "Error",
                        "Failed to update user."
                    )

        except Exception as e:
            QMessageBox.critical(
                self.view,
                "Error",
                f"Error editing user: {str(e)}"
            )
            import traceback
            traceback.print_exc()

    def deactivate_user(self, user_id):
        """Deactivate a user"""
        try:
            # Prevent admin from deactivating themselves
            if user_id == self.user_id:
                QMessageBox.warning(
                    self.view,
                    "Action Not Allowed",
                    "You cannot deactivate your own account."
                )
                return

            if not self.model:
                QMessageBox.critical(self.view, "Error", "Database connection not available!")
                return

            msg_box = QMessageBox(self.view)
            msg_box.setWindowTitle("Confirm Deactivation")
            msg_box.setIcon(QMessageBox.Icon.Warning)
            msg_box.setText("Are you sure you want to deactivate this user?")
            msg_box.setInformativeText("The user will not be able to login until reactivated.")
            msg_box.setStandardButtons(
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            msg_box.setDefaultButton(QMessageBox.StandardButton.No)

            reply = msg_box.exec()

            if reply == QMessageBox.StandardButton.Yes:
                if self.model.deactivate_user(user_id):
                    # Get user details for logging
                    user = self.model.get_user_by_id(user_id)
                    if user:
                        self.model.log_activity(
                            self.user_id,
                            'User Deactivated',
                            f"Deactivated user: {user.get('firstname', '')} {user.get('lastname', '')}"
                        )

                    QMessageBox.information(
                        self.view,
                        "Success",
                        "User deactivated successfully!"
                    )
                    self.load_users()
                    self.load_dashboard_stats()
                    self.load_activity()
                else:
                    QMessageBox.critical(
                        self.view,
                        "Error",
                        "Failed to deactivate user."
                    )

        except Exception as e:
            QMessageBox.critical(
                self.view,
                "Error",
                f"Error deactivating user: {str(e)}"
            )
            import traceback
            traceback.print_exc()

    def activate_user(self, user_id):
        """Activate a user"""
        try:
            if not self.model:
                QMessageBox.critical(self.view, "Error", "Database connection not available!")
                return

            if self.model.activate_user(user_id):
                # Get user details for logging
                user = self.model.get_user_by_id(user_id)
                if user:
                    self.model.log_activity(
                        self.user_id,
                        'User Activated',
                        f"Activated user: {user.get('firstname', '')} {user.get('lastname', '')}"
                    )

                QMessageBox.information(
                    self.view,
                    "Success",
                    "User activated successfully!"
                )
                self.load_users()
                self.load_dashboard_stats()
                self.load_activity()
            else:
                QMessageBox.critical(
                    self.view,
                    "Error",
                    "Failed to activate user."
                )

        except Exception as e:
            QMessageBox.critical(
                self.view,
                "Error",
                f"Error activating user: {str(e)}"
            )
            import traceback
            traceback.print_exc()

    def search_users(self):
        """Search users by name, email, or role"""
        try:
            search_text = self.view.input_user_search.text().lower()

            for row in range(self.view.table_users.rowCount()):
                show_row = False

                for col in range(self.view.table_users.columnCount() - 1):
                    item = self.view.table_users.item(row, col)
                    if item and search_text in item.text().lower():
                        show_row = True
                        break

                self.view.table_users.setRowHidden(row, not show_row)
        except Exception as e:
            print(f"Error searching users: {e}")

    def filter_users(self):
        """Filter users by role"""
        try:
            role_filter = self.view.combo_role_filter.currentText().lower()
            search_text = self.view.input_user_search.text().lower()

            for row in range(self.view.table_users.rowCount()):
                # Check role filter
                role_match = True
                if role_filter != "all roles":
                    role_item = self.view.table_users.item(row, 3)
                    role_match = role_item and role_item.text().lower() == role_filter

                # Check search text
                search_match = not search_text
                if search_text:
                    for col in range(self.view.table_users.columnCount() - 1):
                        item = self.view.table_users.item(row, col)
                        if item and search_text in item.text().lower():
                            search_match = True
                            break

                self.view.table_users.setRowHidden(row, not (role_match and search_match))
        except Exception as e:
            print(f"Error filtering users: {e}")

    # =====================================================
    # APPOINTMENT METHODS
    # =====================================================

    def load_appointments(self):
        """Load all appointments"""
        if not self.model:
            print("AdminController: Model not set, cannot load appointments")
            return

        try:
            appointments = self.model.get_all_appointments()

            self.view.table_appointments.setRowCount(0)

            for appt in appointments:
                row = self.view.table_appointments.rowCount()
                self.view.table_appointments.insertRow(row)

                self.view.table_appointments.setItem(row, 0, QTableWidgetItem(appt.get('appointment_code', 'N/A')))
                self.view.table_appointments.setItem(row, 1, QTableWidgetItem(appt.get('patient_name', 'N/A')))
                self.view.table_appointments.setItem(row, 2, QTableWidgetItem(appt.get('doctor_name', 'N/A')))
                self.view.table_appointments.setItem(row, 3, QTableWidgetItem(appt.get('appointment_type', 'N/A')))

                appt_date = appt.get('appointment_date')
                if appt_date:
                    appt_date_str = appt_date.strftime('%Y-%m-%d') if hasattr(appt_date, 'strftime') else str(appt_date)
                else:
                    appt_date_str = 'N/A'
                self.view.table_appointments.setItem(row, 4, QTableWidgetItem(appt_date_str))

                start_time = str(appt.get('start_time', ''))[:5]  # HH:MM
                end_time = str(appt.get('end_time', ''))[:5]  # HH:MM
                time_range = f"{start_time} - {end_time}"
                self.view.table_appointments.setItem(row, 5, QTableWidgetItem(time_range))

                # Status with color
                status = appt.get('status', 'pending').capitalize()
                status_item = QTableWidgetItem(status)
                if status == 'Completed':
                    status_item.setForeground(Qt.GlobalColor.darkGreen)
                elif status == 'Pending':
                    status_item.setForeground(Qt.GlobalColor.darkYellow)
                elif status in ['Cancelled', 'Rejected']:
                    status_item.setForeground(Qt.GlobalColor.red)
                elif status == 'Approved':
                    status_item.setForeground(Qt.GlobalColor.blue)
                self.view.table_appointments.setItem(row, 6, status_item)

                # Action buttons
                actions_widget = self.create_appointment_action_buttons(appt.get('appointment_id'))
                self.view.table_appointments.setCellWidget(row, 7, actions_widget)

            print(f"Loaded {len(appointments)} appointments")

        except Exception as e:
            print(f"Error loading appointments: {e}")
            import traceback
            traceback.print_exc()

    def create_appointment_action_buttons(self, appointment_id):
        """Create action buttons for appointment row"""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(5, 2, 5, 2)
        layout.setSpacing(5)

        btn_view = QPushButton("View")
        btn_view.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 5px 15px;
                border-radius: 3px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        btn_view.clicked.connect(lambda: self.view_appointment(appointment_id))
        layout.addWidget(btn_view)

        return widget

    def view_appointment(self, appointment_id):
        """View appointment details"""
        try:
            if not self.model:
                QMessageBox.critical(self.view, "Error", "Database connection not available!")
                return

            appt = self.model.get_appointment_by_id(appointment_id)

            if appt:
                appt_date = appt.get('appointment_date')
                appt_date_str = appt_date.strftime('%Y-%m-%d') if hasattr(appt_date, 'strftime') else str(appt_date)

                start_time = str(appt.get('start_time', ''))[:5]
                end_time = str(appt.get('end_time', ''))[:5]

                details = (
                    f"Appointment Code: {appt.get('appointment_code', 'N/A')}\n\n"
                    f"Patient: {appt.get('patient_name', 'N/A')}\n"
                    f"Doctor: {appt.get('doctor_name', 'N/A')}\n"
                    f"Specialization: {appt.get('specialization', 'N/A')}\n\n"
                    f"Type: {appt.get('appointment_type', 'N/A')}\n"
                    f"Date: {appt_date_str}\n"
                    f"Time: {start_time} - {end_time}\n\n"
                    f"Status: {appt.get('status', 'N/A').capitalize()}\n"
                )

                if appt.get('concern'):
                    details += f"\nConcern:\n{appt['concern']}"

                if appt.get('remarks'):
                    details += f"\n\nRemarks:\n{appt['remarks']}"

                msg_box = QMessageBox(self.view)
                msg_box.setWindowTitle("Appointment Details")
                msg_box.setText(details)
                msg_box.setIcon(QMessageBox.Icon.Information)
                msg_box.setStyleSheet("""
                    QMessageBox {
                        background-color: white;
                    }
                    QMessageBox QLabel {
                        color: #333;
                        font-size: 13px;
                        min-width: 400px;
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
        except Exception as e:
            QMessageBox.critical(
                self.view,
                "Error",
                f"Error loading appointment: {str(e)}"
            )
            import traceback
            traceback.print_exc()

    def filter_appointments(self):
        """Filter appointments by date and status"""
        try:
            status_filter = self.view.combo_appt_status_filter.currentText().lower()
            selected_date = self.view.input_appt_date_filter.date().toString("yyyy-MM-dd")

            for row in range(self.view.table_appointments.rowCount()):
                show_row = True

                # Check status filter
                if status_filter != "all status":
                    status_item = self.view.table_appointments.item(row, 6)
                    if status_item and status_item.text().lower() != status_filter:
                        show_row = False

                # Could add date filter here if needed

                self.view.table_appointments.setRowHidden(row, not show_row)
        except Exception as e:
            print(f"Error filtering appointments: {e}")