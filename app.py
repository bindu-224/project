from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from flask import flash


app = Flask(__name__, static_url_path='/static')

app.secret_key = "your_secret_key"  # Change this to a secure key

# 🔹 Database Configuration (Modify these based on your MySQL setup)
app.config["MYSQL_HOST"] = "localhost"         # MySQL Host (Keep as 'localhost' if running locally)
app.config["MYSQL_USER"] = "root"              # MySQL Username (Default is 'root')
app.config["MYSQL_PASSWORD"] = "Bindu@4181" # MySQL Password (Replace with your actual password)
app.config["MYSQL_DB"] = "your_tdatabase"  # Ensure this matches the actual database name
      # Database Name (Ensure this exists in MySQL)
app.config["MYSQL_CURSORCLASS"] = "DictCursor" # Return results as dictionary

# Initialize MySQL
mysql = MySQL(app)

# 🔹 Route: Homepage (Login Page)
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    session.pop("fullname", None)
    return redirect(url_for("home"))

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/services")
def services():
    return render_template("services.html")

@app.route("/contact")
def contact():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("contact.html")

@app.route("/book")
def book():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("book.html")

@app.route("/gallery")
def gallery():
    return render_template("gallery.html")


@app.route("/login")
def login_page():
    return render_template("login.html")

# 🔹 Route: Signup
@app.route("/signup", methods=["POST"])
def signup():
    try:
        data = request.get_json()
        fullname = data.get("fullname")
        email = data.get("email")
        password = data.get("password")

        if not (fullname and email and password):
            return jsonify({"success": False, "message": "All fields are required!"})

        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            return jsonify({"success": False, "message": "Email already exists! Try logging in."})

        hashed_password = generate_password_hash(password)
        cursor.execute("INSERT INTO users (fullname, email, password) VALUES (%s, %s, %s)",
                       (fullname, email, hashed_password))
        mysql.connection.commit()
        cursor.close()

        return jsonify({"success": True, "message": "Signup successful! Please log in."})
    
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

# 🔹 Route: Login
@app.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")

        cursor = mysql.connection.cursor()
        cursor.execute("SELECT id, fullname, password FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["fullname"] = user["fullname"]
            return jsonify({"success": True, "message": "Login successful!"})
        
        return jsonify({"success": False, "message": "Invalid email or password."})
    
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

# 🔹 Route: Dashboard (Protected Page)
@app.route("/dashboard")
def dashboard():
    if "user_id" in session:
        return f"Welcome, {session['fullname']}!"
    return redirect(url_for("home"))



# 🔹 Test Database Connection
@app.route("/test_db")
def test_db():
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        cursor.close()
        return jsonify({"success": True, "tables": tables})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})
    
      #booking
@app.route("/submit-booking", methods=["POST"])
def submit_booking():
    try:
        destination = request.form.get("destination")
        members = int(request.form["members"])

        arrival_date = request.form.get("arrival_date")
        leaving_date = request.form.get("leaving_date")

        # Ensure all fields are filled
        if not all([destination, members, arrival_date, leaving_date]):
            return jsonify({"success": False, "message": "All fields are required!"}), 400

        cursor = mysql.connection.cursor()
        query = "INSERT INTO bookings (destination, members, arrival_date, leaving_date) VALUES (%s, %s, %s, %s)"
        values = (destination, members, arrival_date, leaving_date)
        cursor.execute(query, values)
        mysql.connection.commit()
        cursor.close()

        return redirect(url_for("book"))  # Redirect to booking page

    except Exception as e:
        return jsonify({"success": False, "message": str(e)})
    
    
    #contact

# Route to Handle Form Submission
def get_db_connection():
    return mysql.connection  # ✅ Use Flask-MySQLdb connection


@app.route("/contact", methods=["GET", "POST"])
def contact_form():
    return render_template("contact.html")

@app.route("/submit", methods=["POST"])
def submit():
    name = request.form["name"]
    email = request.form["email"]
    number = request.form["number"]
    subject = request.form["subject"]
    message = request.form["message"]

    db = get_db_connection()  # ✅ Get a fresh DB connection
    cursor = db.cursor()

    try:
        query = "INSERT INTO contacts (name, email, number, subject, message) VALUES (%s, %s, %s, %s, %s)"
        values = (name, email, number, subject, message)
        cursor.execute(query, values)
        db.commit()
        flash("Message Sent Successfully!", "success")
    except Exception as e:
        db.rollback()
        flash(f"Error: {str(e)}", "danger")
    finally:
        cursor.close()

    return redirect("/contact")



   
if __name__ == "__main__":
    app.run(debug=True)