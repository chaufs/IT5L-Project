import mysql.connector
import hashlib
import os


class LoginModel:
    def __init__(self):
        self.host = "localhost"
        self.user = "root"
        self.password = ""
        self.database = "DALLSys"
        self.conn = None

    def connect(self):
        try:
            if self.conn and self.conn.is_connected(): return True
            self.conn = mysql.connector.connect(host=self.host, user=self.user, password=self.password,
                                                database=self.database)
            return True
        except mysql.connector.Error as e:
            print("DB ERROR:", e)
            return False

    # --- PASSWORD HASHING UTILITY ---
    def hash_password(self, password):
        """Generates a secure SHA-256 hash of the password."""
        return hashlib.sha256(password.encode()).hexdigest()

    def verify_login(self, username, password):
        if not self.connect(): return None, None
        try:
            # Fetch the stored hash and user info
            query = """
                SELECT u.id, u.role, u.passwordd 
                FROM users u
                JOIN staff s ON u.staff_id = s.staff_id
                WHERE BINARY u.username=%s AND s.status='Active'
            """
            cursor = self.conn.cursor()
            cursor.execute(query, (username,))
            result = cursor.fetchone()

            if result:
                user_id, role, stored_hash = result
                # Hash the provided input and compare to the stored string
                input_hash = self.hash_password(password)

                if input_hash == stored_hash:
                    return role, user_id

            return None, None
        except Exception as e:
            print("Login Error:", e)
            return None, None

    def get_user_fullname(self, user_id):
        if not self.connect(): return "User"
        try:
            sql = "SELECT s.first_name, s.last_name FROM staff s JOIN users u ON s.staff_id = u.staff_id WHERE u.id = %s"
            cursor = self.conn.cursor()
            cursor.execute(sql, (user_id,))
            row = cursor.fetchone()
            return f"{row[0]} {row[1]}" if row else "User"
        except Exception:
            return "User"