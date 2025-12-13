import sys
from PyQt6.QtWidgets import QApplication, QMessageBox
from controllers.LoginControl import LoginController

def main():
    app = QApplication(sys.argv)

    try:
        controller = LoginController()
        controller.show_login()

        sys.exit(app.exec())

    except Exception as e:
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setText(f"Application failed: {str(e)}")
        msg.exec()
        sys.exit(1)

if __name__ == "__main__":
    main()
