from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "ved_pg_finder_secret"

DB_NAME = "pg_data.db"


def init_db():
    create_table_query = """
    CREATE TABLE IF NOT EXISTS pgs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        location TEXT NOT NULL,
        city_keyword TEXT NOT NULL,
        type TEXT NOT NULL,
        price INTEGER NOT NULL,
        sharing TEXT NOT NULL,
        amenities TEXT NOT NULL,
        contact TEXT NOT NULL
    );
    """

    sample_data = [
        ("Green Nest Boys PG", "Near LPU Gate 1, Phagwara", "lpu", "boys", 6500, "3 / 4 sharing",
         "WiFi, Laundry, Food, Attached Bathroom", "9876543210"),
        ("Comfort Stay Girls PG", "NH-44, Jalandhar side", "lpu", "girls", 8500, "2 / 3 sharing",
         "WiFi, Lift, RO Water, Wardrobe", "9876501234"),
        ("Skyline Co-ed PG", "Kothagudem Bus Stand", "kothagudem", "co-ed", 5000, "3 / 4 sharing",
         "WiFi, Parking, CCTV", "9000000001"),
        ("Tech Hub Boys PG", "LPU Back Gate, Phagwara", "lpu", "boys", 7500, "2 / 3 sharing",
         "Food, WiFi, Study Table", "9000000002"),
    ]

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute(create_table_query)

    # insert sample data only once
    cur.execute("SELECT COUNT(*) FROM pgs")
    count = cur.fetchone()[0]
    if count == 0:
        cur.executemany(
            "INSERT INTO pgs (name, location, city_keyword, type, price, sharing, amenities, contact) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            sample_data,
        )

    conn.commit()
    conn.close()


@app.route("/", methods=["GET"])
def home():
    location = request.args.get("location", "").strip().lower()
    pg_type = request.args.get("type", "").strip()
    budget = request.args.get("budget", "").strip()

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    query = """
    SELECT name, location, city_keyword, type, price, sharing, amenities, contact
    FROM pgs
    WHERE 1=1
    """
    params = []

    if location:
        query += " AND (LOWER(location) LIKE ? OR LOWER(city_keyword) LIKE ?)"
        like_val = f"%{location}%"
        params.extend([like_val, like_val])

    if pg_type:
        query += " AND type = ?"
        params.append(pg_type)

    if budget:
        query += " AND price <= ?"
        params.append(int(budget))

    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()

    pg_list = [
        {
            "name": r[0],
            "location": r[1],
            "city_keyword": r[2],
            "type": r[3],
            "price": r[4],
            "sharing": r[5],
            "amenities": r[6],
            "contact": r[7],
        }
        for r in rows
    ]

    return render_template(
        "index.html",
        pg_list=pg_list,
        location_value=location,
        type_value=pg_type,
        budget_value=budget,
    )


@app.route("/add", methods=["GET", "POST"])
def add_pg():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        location = request.form.get("location", "").strip()
        city_keyword = request.form.get("city_keyword", "").strip().lower()
        pg_type = request.form.get("type", "").strip()
        price = request.form.get("price", "").strip()
        sharing = request.form.get("sharing", "").strip()
        amenities = request.form.get("amenities", "").strip()
        contact = request.form.get("contact", "").strip()

        if (
            name and location and city_keyword and pg_type
            and price and sharing and amenities and contact
        ):
            conn = sqlite3.connect(DB_NAME)
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO pgs (name, location, city_keyword, type, price, sharing, amenities, contact) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (name, location, city_keyword, pg_type, int(price), sharing, amenities, contact),
            )
            conn.commit()
            conn.close()

            flash("PG added successfully!")
            return redirect(url_for("home"))


    return render_template("add_pg.html")

if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=8000)



