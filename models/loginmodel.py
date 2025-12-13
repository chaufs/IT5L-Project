import mysql.connector


class LoginModel:
    def __init__(self):
        self.host = "localhost"
        self.user = "root"
        self.password = ""
        self.database = "DALLSys"

        self.conn = None
        self.cursor = None
        self.connected = False

    def connect(self):
        try:
            # Close existing connection if any
            if self.conn and self.conn.is_connected():
                return True

            self.conn = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            self.cursor = self.conn.cursor()
            self.connected = True
            print("Database connected successfully")
            return True

        except mysql.connector.Error as e:
            print("DB ERROR:", e)
            self.connected = False
            return False

    def verify_login(self, username, password):
        if not self.connect():
            print("Failed to connect to database")
            return None, None

        try:
            query = "SELECT id, role FROM users WHERE username=%s AND passwordd=%s"
            self.cursor.execute(query, (username, password))
            result = self.cursor.fetchone()

            if result:
                user_id, role = result
                print(f"User found - ID: {user_id}, Role: {role}")
                return role, user_id
            else:
                print("No user found with these credentials")
                return None, None

        except mysql.connector.Error as e:
            print("Error in verify_login:", e)
            return None, None

    def get_user_fullname(self, user_id):
        if not self.connect():
            print("Failed to connect to database for fullname")
            return "Unknown User"

        try:
            sql = """
                SELECT first_name, middle_name, last_name 
                FROM user_info 
                WHERE user_id = %s
            """
            self.cursor.execute(sql, (user_id,))
            row = self.cursor.fetchone()

            if row:
                first, middle, last = row
                full = " ".join(filter(None, [first, middle, last]))
                print(f"Full name retrieved: {full}")
                return full
            else:
                print(f"No user_info found for user_id: {user_id}")
                return "Unknown User"

        except mysql.connector.Error as e:
            print("Error in get_user_fullname:", e)
            return "Unknown User"

    def close(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.conn and self.conn.is_connected():
            self.conn.close()
            print("Database connection closed")