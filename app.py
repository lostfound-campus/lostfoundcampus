from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)

# Create database and table (runs once)
def init_db():
    conn = sqlite3.connect('items.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS items
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  item_type TEXT,
                  item_name TEXT,
                  description TEXT,
                  location TEXT,
                  timestamp TEXT,
                  status TEXT DEFAULT 'open')''')
    conn.commit()
    conn.close()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/report")
def report():
    return render_template("report.html")

@app.route("/submit", methods=['POST'])
def submit():
    item_type = request.form['item_type']
    item_name = request.form['item_name'].lower()  # For matching
    description = request.form['description'].lower()
    location = request.form['location']
    
    conn = sqlite3.connect('items.db')
    c = conn.cursor()
    
    # 🧠 SMART MATCHING: Auto-find matches!
    if item_type == 'found':
        c.execute("SELECT id FROM items WHERE item_type='lost' AND status='open' AND (LOWER(item_name) LIKE ? OR LOWER(description) LIKE ?)",
                  (f'%{item_name}%', f'%{description}%'))
        matches = c.fetchall()
        if matches:
            for match in matches:
                c.execute("UPDATE items SET status = 'MATCH FOUND! 🎉' WHERE id = ?", (match[0],))
    
    # Save new item
    c.execute("INSERT INTO items (item_type, item_name, description, location, timestamp) VALUES (?, ?, ?, ?, ?)",
              (item_type, request.form['item_name'], request.form['description'], location, datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()
    
    return redirect(url_for('list_items'))

@app.route("/list")
def list_items():
    search = request.args.get('search', '').lower()
    conn = sqlite3.connect('items.db')
    c = conn.cursor()
    
    if search:
        c.execute("SELECT * FROM items WHERE LOWER(item_name) LIKE ? OR LOWER(description) LIKE ? OR LOWER(location) LIKE ? ORDER BY timestamp DESC",
                  (f'%{search}%', f'%{search}%', f'%{search}%'))
    else:
        c.execute("SELECT * FROM items ORDER BY timestamp DESC")
    
    items = c.fetchall()
    conn.close()
    return render_template("list.html", items=items, search=search)

@app.route("/claim/<int:item_id>")
def claim_item(item_id):
    conn = sqlite3.connect('items.db')
    c = conn.cursor()
    c.execute("UPDATE items SET status = 'CLAIMED ✅' WHERE id = ? AND status = 'open'", (item_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('list_items'))

if __name__ == "__main__":
    init_db()
    app.run(debug=True, host='0.0.0.0')  # Mobile access ready!
