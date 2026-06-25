from flask import Flask, render_template, request, jsonify, send_file
import sqlite3
import pickle
import os
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from chatbot import get_response   # AI chatbot

app = Flask(__name__)

# ---------- INIT DB ----------
def init_db():
    conn = sqlite3.connect('cafe.db')
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        phone TEXT,
        email TEXT,
        date TEXT,
        time TEXT,
        seats INTEGER,
        request TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------- HOME ----------
@app.route('/')
def home():
    return render_template("login.html")


# ---------- CHATBOT PAGE ----------
@app.route("/chatbot")
def chatbot():
    return render_template("chatbot.html")


# ---------- AI CHAT API ----------
@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        user_message = data.get("message")

        bot_reply = get_response(user_message)

        return jsonify({"response": bot_reply})

    except Exception as e:
        return jsonify({"response": f"Error: " + {str(e)}})


# ---------- ABOUT ----------
@app.route('/about')
def about():
    return render_template("about.html")


# ---------- CONTACT ----------
@app.route('/contact')
def contact():
    return render_template("contact.html")


# ---------- LOGIN ----------
@app.route('/login', methods=['POST'])
def login():

    username = request.form['username']
    password = request.form['password']

    if username == "Hemrajsingh" and password == "968254":
        return render_template("index.html")

    return "Invalid Username or Password"


# ---------- SAVE CONTACT ----------
@app.route('/save_contact', methods=['POST'])
def save_contact():

    name = request.form['name']
    email = request.form['email']
    message = request.form['message']
  
  
    print("Contact Saved:", name, email, message)
   
   
    conn = sqlite3.connect('cafe.db')
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS contacts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        message TEXT
    )
    """)

    cursor.execute("""
    INSERT INTO contacts (name, email, message)
    VALUES (?, ?, ?)
    """, (name, email, message))

    conn.commit()

    cursor.execute("SELECT * FROM contacts")
    print("Contacts Table:", cursor.fetchall())




    conn.close()

    return "Message Saved Successfully"


@app.route('/contact_dashboard')
def contact_dashboard():

    conn = sqlite3.connect('cafe.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM contacts")
    contacts = cursor.fetchall()

    conn.close()

    return render_template("contact_dashboard.html", contacts=contacts)



# ---------- SAVE CHAT ----------
@app.route('/save_chat', methods=['POST'])
def save_chat():

    customer = request.form['customer']
    message = request.form['message']

    conn = sqlite3.connect('cafe.db')
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT,
        message TEXT
    )
    """)

    cursor.execute("""
    INSERT INTO chats (customer, message)
    VALUES (?, ?)
    """, (customer, message))

    conn.commit()
    conn.close()

    return "Chat Saved Successfully"


# ---------- CHAT DASHBOARD ----------
@app.route('/chat_dashboard')
def chat_dashboard():

    conn = sqlite3.connect('cafe.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM chats")
    chats = cursor.fetchall()

    conn.close()

    return render_template("chat_dashboard.html", chats=chats)


# ---------- MENU ----------
@app.route('/menu')
def menu():
    return render_template("menu.html")


# ---------- BOOKING ----------
@app.route('/booking')
def booking():
    return render_template("booking.html")


@app.route('/book', methods=['POST'])
def book():

    name = request.form.get('name')
    phone = request.form.get('phone')
    email = request.form.get('email')
    date = request.form.get('date')
    time = request.form.get('time')
    seats = request.form.get('seats')
    request_msg = request.form.get('request')

    conn = sqlite3.connect('cafe.db')
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO bookings (name, phone, email, date, time, seats, request)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (name, phone, email, date, time, seats, request_msg))

    conn.commit()
    conn.close()

    return f"Booking saved successfully for {name} 🎉"

@app.route('/cancel_booking', methods=['POST'])
def cancel_booking():

    booking_id = request.form['id']

    conn = sqlite3.connect('cafe.db')
    cursor = conn.cursor()

    cursor.execute("DELETE FROM bookings WHERE id=?", (booking_id,))

    conn.commit()
    conn.close()

    return f"Booking ID {booking_id} cancelled successfully!"



# ---------- ORDER ----------
@app.route('/order')
def order():
    return render_template('order.html')


@app.route('/save_order', methods=['POST'])
def save_order():

    customer_name = request.form['customer_name']
    item = request.form['item']
    quantity = int(request.form['quantity'])

    prices = {
        "Tea": 20,
        "Coffee": 40,
        "Cold Coffee": 60,
        "Pizza": 120,
        "Sandwich": 80
    }

    price = prices.get(item, 0)
    total = price * quantity

    conn = sqlite3.connect('cafe.db')
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name TEXT,
        item TEXT,
        quantity INTEGER,
        total INTEGER
    )
    """)

    cursor.execute("""
    INSERT INTO orders (customer_name, item, quantity, total)
    VALUES (?, ?, ?, ?)
    """, (customer_name, item, quantity, total))

    conn.commit()
    conn.close()

    return f"Order Saved Successfully! Total = Rs {total}"


# ---------- RECOMMENDATION ----------
@app.route('/recommendation')
def recommendation():
    return render_template("recommendation.html")


@app.route('/recommend', methods=['POST'])
def recommend():

    preference = request.form['preference']

    if preference == "hot":
        result = ["Tea", "Coffee", "Hot Chocolate"]
    else:
        result = ["Cold Coffee", "Cold Drink", "Ice Cream"]

    return render_template("result.html", items=result, choice=preference)


# ---------- PREDICTION ----------
@app.route('/prediction')
def prediction():

    model_path = "Backendmodel/demand_model.pkl"

    try:
        if os.path.exists(model_path):
            with open(model_path, "rb") as f:
                model = pickle.load(f)

            result = int(model.predict([[5]])[0])
        else:
            result = 0

        return render_template("prediction.html", result=result)

    except Exception as e:
        return render_template("prediction.html", result=f"Error: {str(e)}")

# ---------- DASHBOARD ----------
@app.route('/dashboard')
def order_dashboard():

    conn = sqlite3.connect('cafe.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM bookings")
    bookings = cursor.fetchall()

    cursor.execute("SELECT * FROM orders")
    orders = cursor.fetchall()
    cursor.execute("SELECT * FROM contacts")
    contacts = cursor.fetchall()

    booking_count = len(bookings)
    order_count = len(orders)
   

    revenue = sum([int(order[4]) for order in orders])

    # ---------- CHART ----------
    cursor.execute("SELECT item, quantity FROM orders")
    data = cursor.fetchall()

    items = {}
    for item, qty in data:
        items[item] = items.get(item, 0) + qty

    if items:
        plt.figure()
        plt.bar(items.keys(), items.values())
        plt.title("Cafe Sales Chart")

        chart_path = os.path.join("static", "chart.png")
        plt.savefig(chart_path)
        plt.close()

    conn.close()

    return render_template(
        "order_dashboard.html",
        bookings=bookings,
        orders=orders,
        contact = contacts,
        booking_count=booking_count,
        order_count=order_count,
        revenue=revenue
    )


# ---------- CHART ----------
@app.route('/chart')
def chart():

    conn = sqlite3.connect('cafe.db')
    cursor = conn.cursor()

    cursor.execute("SELECT item, quantity FROM orders")
    data = cursor.fetchall()
    conn.close()

    items = {}
    for item, qty in data:
        items[item] = items.get(item, 0) + qty

    if not items:
        return "No data for chart"

    plt.figure()
    plt.bar(items.keys(), items.values())
    plt.title("Cafe Sales Chart")

    chart_path = os.path.join("static", "chart.png")
    plt.savefig(chart_path)
    plt.close()

    return render_template("chart.html", chart_url="/static/chart.png")


# ---------- DOWNLOAD CHART ----------
@app.route('/download_chart')
def download_chart():
    return send_file("static/chart.png", as_attachment=True)


# ---------- INVOICE ----------
@app.route('/invoice/<int:order_id>')
def invoice(order_id):

    conn = sqlite3.connect('cafe.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM orders WHERE id=?", (order_id,))
    order = cursor.fetchone()
    conn.close()

    if not order:
        return "Order not found"

    file_path = f"static/invoice_{order_id}.pdf"

    c = canvas.Canvas(file_path, pagesize=A4)
    c.drawString(100, 800, "SMART CAFE INVOICE")
    c.drawString(100, 770, f"Order ID: {order[0]}")
    c.drawString(100, 750, f"Customer: {order[1]}")
    c.drawString(100, 730, f"Item: {order[2]}")
    c.drawString(100, 710, f"Quantity: {order[3]}")
    c.drawString(100, 690, f"Total: Rs {order[4]}")
    c.drawString(100, 650, "Thank you!")

    c.save()

    return render_template("invoice_download.html", file_path=file_path)

#---------------check contact-----------------

@app.route('/check_contacts')
def check_contacts():

    conn = sqlite3.connect('cafe.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM contacts")
    data = cursor.fetchall()

    conn.close()

    return str(data)


# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)