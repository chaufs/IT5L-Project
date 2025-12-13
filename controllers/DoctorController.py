from models.DoctorAppointmentModel import DoctorAppointmentModel
from PyQt6.QtWidgets import QMessageBox, QInputDialog


class DoctorController:
    def __init__(self, view, doctor_id):
        self.view = view
        self.doctor_id = doctor_id
        self.model = DoctorAppointmentModel()

        self.setup_connections()

    def setup_connections(self):
        """Setup signal connections"""
        pass

    def load_pending_appointments(self):
        """Load pending appointments and display as cards"""
        try:
            appointments = self.model.get_pending_appointments(self.doctor_id)

            if hasattr(self.view, 'display_pending_appointments'):
                self.view.display_pending_appointments(appointments)
                print(f"Loaded {len(appointments)} pending appointments")

            return appointments

        except Exception as e:
            print(f"Error loading pending appointments: {e}")
            import traceback
            traceback.print_exc()
            return []

    def load_all_appointments(self, status=None):
        """Load all appointments for the appointments tab"""
        try:
            appointments = self.model.get_all_appointments(self.doctor_id, status)

            if hasattr(self.view, 'display_all_appointments'):
                self.view.display_all_appointments(appointments)
                print(f"Loaded {len(appointments)} appointments")

            return appointments

        except Exception as e:
            print(f"Error loading all appointments: {e}")
            import traceback
            traceback.print_exc()
            return []

    def view_appointment_details(self, appointment_id):
        """Get and display full appointment details"""
        try:
            appointment = self.model.get_appointment_details(appointment_id)

            if appointment:
                # Display in a dialog or dedicated view
                if hasattr(self.view, 'show_appointment_details'):
                    self.view.show_appointment_details(appointment)
                return appointment
            else:
                QMessageBox.warning(
                    self.view,
                    "Not Found",
                    "Appointment details not found."
                )
                return None

        except Exception as e:
            print(f"Error viewing appointment details: {e}")
            import traceback
            traceback.print_exc()
            return None

    def approve_appointment(self, appointment_id, appointment_code=None):
        """Approve an appointment"""
        try:
            # Ask for optional remarks
            remarks, ok = QInputDialog.getText(
                self.view,
                "Approve Appointment",
                f"Add remarks (optional) for appointment {appointment_code or appointment_id}:",
                text="Appointment approved."
            )

            if ok:
                success = self.model.approve_appointment(appointment_id, remarks if remarks else None)

                if success:
                    QMessageBox.information(
                        self.view,
                        "Success",
                        f"Appointment {appointment_code or appointment_id} has been approved!"
                    )

                    # Refresh the appointments display
                    self.load_pending_appointments()
                    self.load_dashboard_stats()

                    return True
                else:
                    QMessageBox.critical(
                        self.view,
                        "Error",
                        "Failed to approve appointment. Please try again."
                    )
                    return False

        except Exception as e:
            print(f"Error approving appointment: {e}")
            import traceback
            traceback.print_exc()

            QMessageBox.critical(
                self.view,
                "Error",
                f"An error occurred: {str(e)}"
            )
            return False

    def reject_appointment(self, appointment_id, appointment_code=None):
        """Reject an appointment with a reason"""
        try:
            # Ask for rejection reason (required)
            reason, ok = QInputDialog.getText(
                self.view,
                "Reject Appointment",
                f"Please provide a reason for rejecting appointment {appointment_code or appointment_id}:",
                text=""
            )

            if ok:
                if not reason or not reason.strip():
                    QMessageBox.warning(
                        self.view,
                        "Validation Error",
                        "Please provide a reason for rejection."
                    )
                    return False

                success = self.model.reject_appointment(appointment_id, reason)

                if success:
                    QMessageBox.information(
                        self.view,
                        "Success",
                        f"Appointment {appointment_code or appointment_id} has been rejected."
                    )

                    # Refresh the appointments display
                    self.load_pending_appointments()
                    self.load_dashboard_stats()

                    return True
                else:
                    QMessageBox.critical(
                        self.view,
                        "Error",
                        "Failed to reject appointment. Please try again."
                    )
                    return False

        except Exception as e:
            print(f"Error rejecting appointment: {e}")
            import traceback
            traceback.print_exc()

            QMessageBox.critical(
                self.view,
                "Error",
                f"An error occurred: {str(e)}"
            )
            return False

    def load_dashboard_stats(self):
        """Load statistics for doctor dashboard"""
        try:
            stats = self.model.get_appointment_statistics(self.doctor_id)

            if hasattr(self.view, 'update_dashboard_stats'):
                self.view.update_dashboard_stats(stats)
                print(f"Dashboard Stats: {stats}")

            return stats

        except Exception as e:
            print(f"Error loading dashboard stats: {e}")
            import traceback
            traceback.print_exc()
            return {
                'pending': 0,
                'approved': 0,
                'rejected': 0,
                'today_appointments': 0
            }