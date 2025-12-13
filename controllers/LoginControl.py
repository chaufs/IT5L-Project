from models.loginmodel import LoginModel
from view.loginWindow import LoginWindow
from PyQt6.QtWidgets import QMessageBox
import traceback


class LoginController:
    def __init__(self):
        self.model = LoginModel()
        self.login_view = LoginWindow()

        self.login_view.login_btn.clicked.connect(self.login)

    def show_login(self):
        self.login_view.show()

    def login(self):
        try:
            username = self.login_view.username.text()
            password = self.login_view.password.text()

            print(f"Attempting login with username: {username}")

            role, user_id = self.model.verify_login(username, password)

            print(f"Verify login returned - Role: {role}, User ID: {user_id}")

            if role:
                # Get the full name using user_id
                full_name = self.model.get_user_fullname(user_id)
                print(f"LOGIN SUCCESS - Role: {role}, User ID: {user_id}, Full Name: {full_name}")

                self.login_view.close()

                if role == "receptionist":
                    from view.ReceptionistView import DashboardWindow
                    from controllers.ReceptionistController import ReceptionistController

                    print("Opening receptionist dashboard")
                    self.recepView = DashboardWindow()
                    self.recepController = ReceptionistController(self.recepView)
                    self.recepView.set_controller(self.recepController)
                    self.recepView.show()

                elif role == "doctor":
                    from view.DoctorView import DoctorDashboard
                    from controllers.DoctorController import DoctorController

                    print(f"Opening doctor dashboard for: {full_name}")
                    self.DoctorWindow = DoctorDashboard(full_name, user_id)
                    self.DoctorController = DoctorController(self.DoctorWindow, user_id)
                    self.DoctorWindow.set_controller(self.DoctorController)
                    self.DoctorWindow.show()

                elif role == "admin":
                    from view.AdminDashboard import AdminWindow
                    from controllers.AdminController import AdminController
                    from models.AdminModel import AdminModel

                    print(f"Opening admin dashboard for: {full_name}")

                    # Create admin controller with user info
                    self.AdminController = AdminController(user_id, username)

                    # Create and set the model
                    admin_model = AdminModel()
                    self.AdminController.set_model(admin_model)

                    # Show the admin window
                    self.AdminController.show()

            else:
                print("Login failed - invalid credentials")
                self.login_view.loginCheck(1)

        except Exception as e:
            print("ERROR in login():")
            print(traceback.format_exc())
            QMessageBox.critical(None, "Error", f"Login error: {str(e)}")