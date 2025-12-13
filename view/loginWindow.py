from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QLabel, QLineEdit,
    QPushButton, QVBoxLayout, QApplication, QMessageBox
)
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtCore import Qt
import os
class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Login")
        self.setGeometry(360, 150, 800, 500)

        self.setStyleSheet("background-color: #1A535C;")  # teal bg

        container = QWidget()
        self.setCentralWidget(container)

        layout = QVBoxLayout(container)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(25)

        # -----------------------
        # LOGO ONLY (NO TEXT)
        # -----------------------
        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logo_path = "images/LOGO.png"  # update if needed

        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            pixmap = pixmap.scaled(130, 130, Qt.AspectRatioMode.KeepAspectRatio,
                                   Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(pixmap)
        else:
            logo_label.setText("No Logo")
            logo_label.setStyleSheet("color: white; font-size: 24px;")

        layout.addWidget(logo_label)

        # -----------------------
        # USERNAME FIELD
        # -----------------------
        self.username = QLineEdit()
        self.username.setPlaceholderText("username")
        self.username.setFixedSize(350, 50)
        self.username.setStyleSheet("""
            QLineEdit {
                background: white;
                border: none;
                border-radius: 15px;
                padding-left: 15px;
                font-size: 16px;
                color: black
            }
        """)
        layout.addWidget(self.username)

        # -----------------------
        # PASSWORD FIELD
        # -----------------------
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setPlaceholderText("*********")

        self.password.setFixedSize(350, 50)
        self.password.setStyleSheet("""
            QLineEdit {
                background: white;
                border: none;
                border-radius: 15px;
                padding-left: 15px;
                font-size: 16px;
                color : black
            }
        """)
        layout.addWidget(self.password)

        # -----------------------
        # LOGIN BUTTON
        # -----------------------
        self.login_btn = QPushButton("login")
        self.login_btn.setFixedSize(350, 50)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3F45;
                color: white;
                border-radius: 15px;
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #0D4F57;
            }
        """)

        layout.addWidget(self.login_btn)

    def showEvent(self, event):
        super().showEvent(event)
        QApplication.processEvents()

    def loginCheck(self,error):
        if error==1:
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setWindowTitle("Login Failed")
            msg.setText("Invalid username or password.")
            msg.exec()