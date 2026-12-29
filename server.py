import os
import random
from datetime import datetime
from functools import wraps
from flask import Flask, request, jsonify, send_from_directory
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder=".", static_url_path="")

MONGODB_URI = os.getenv("MONGODB_URI")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
PORT = int(os.getenv("PORT", 5000))

client = MongoClient(MONGODB_URI)
db = client["expowinter"]
products_col = db["products"]
users_col = db["users"]
orders_col = db["orders"]

DEFAULT_PRODUCTS = [
    {"id": 1, "name": "Heavyweight Fleece Hoodie", "category": "hoodies", "price": 1850, "image": "https://images.unsplash.com/photo-1556821840-3a63f95609a7?auto=format&fit=crop&w=600&q=80", "desc": "400gsm brushed fleece, kangaroo pocket & warm hood.", "sizes": ["S", "M", "L", "XL"]},
    {"id": 2, "name": "Oversized Sherpa Hoodie", "category": "hoodies", "price": 2200, "image": "https://images.unsplash.com/photo-1578768079052-aa76e52ff62e?auto=format&fit=crop&w=600&q=80", "desc": "Ultra-soft sherpa lining for freezing evenings.", "sizes": ["M", "L", "XL"]},
    {"id": 3, "name": "Cable-Knit Wool Sweater", "category": "sweaters", "price": 1950, "image": "https://images.unsplash.com/photo-1576566588028-4147f3842f27?auto=format&fit=crop&w=600&q=80", "desc": "Classic ribbed crew-neck wool blend sweater.", "sizes": ["S", "M", "L", "XL"]},
    {"id": 4, "name": "Turtleneck Merino Pullover", "category": "sweaters", "price": 2300, "image": "https://images.unsplash.com/photo-1620799140408-edc6dcb6d633?auto=format&fit=crop&w=600&q=80", "desc": "Slim-fit merino wool turtleneck for layering.", "sizes": ["S", "M", "L"]},
    {"id": 5, "name": "Insulated Puffer Jacket", "category": "jackets", "price": 3400, "image": "https://images.unsplash.com/photo-1539533018447-63fcce2678e3?auto=format&fit=crop&w=600&q=80", "desc": "Water-resistant shell with thermal down-fill.", "sizes": ["M", "L", "XL"]},
    {"id": 6, "name": "Wool Trench Overcoat", "category": "jackets", "price": 4200, "image": "https://images.unsplash.com/photo-1544022613-e87ca75a784a?auto=format&fit=crop&w=600&q=80", "desc": "Tailored winter overcoat with satin lining.", "sizes": ["M", "L", "XL"]},
    {"id": 7, "name": "Thermal Chelsea Boots", "category": "shoes", "price": 2950, "image": "https://images.unsplash.com/photo-1638247025967-b4e38f787b76?auto=format&fit=crop&w=600&q=80", "desc": "Faux-fur lined leather boots with anti-slip sole.", "sizes": ["40", "41", "42", "43", "44"]},
    {"id": 8, "name": "High-Top Winter Sneakers", "category": "shoes", "price": 2500, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=600&q=80", "desc": "Weatherproof suede sneakers with cushioned insole.", "sizes": ["40", "41", "42", "43"]},
    {"id": 9, "name": "Cashmere Blend Scarf", "category": "accessories", "price": 850, "image": "https://images.unsplash.com/photo-1520903920243-00d872a2d1c9?auto=format&fit=crop&w=600&q=80", "desc": "Soft fringed winter scarf in charcoal.", "sizes": ["One Size"]},
    {"id": 10, "name": "Ribbed Knit Beanie", "category": "accessories", "price": 550, "image": "https://images.unsplash.com/photo-1576871337632-b9aef4c17ab9?auto=format&fit=crop&w=600&q=80", "desc": "Warm stretch-fit winter beanie.", "sizes": ["One Size"]},
    {"id": 11, "name": "Zip-Up Fleece Hoodie", "category": "hoodies", "price": 1950, "image": "https://images.unsplash.com/photo-1509942774463-acf339cf87d5?auto=format&fit=crop&w=600&q=80", "desc": "Full-zip heavyweight cotton fleece hoodie.", "sizes": ["S", "M", "L", "XL"]},
    {"id": 12, "name": "Graphic Streetwear Hoodie", "category": "hoodies", "price": 2100, "image": "https://images.unsplash.com/photo-1618354691373-d851c5c3a990?auto=format&fit=crop&w=600&q=80", "desc": "Relaxed fit brushed fleece with minimal print.", "sizes": ["S", "M", "L"]},
    {"id": 13, "name": "Pullover Thermal Hoodie", "category": "hoodies", "price": 1750, "image": "https://images.unsplash.com/photo-1556821840-3a63f95609a7?auto=format&fit=crop&w=600&q=80", "desc": "Everyday warm hoodie with double-lined hood.", "sizes": ["S", "M", "L", "XL"]},
    {"id": 14, "name": "V-Neck Cashmere Sweater", "category": "sweaters", "price": 2150, "image": "https://images.unsplash.com/photo-1434389677669-e08b4cac3105?auto=format&fit=crop&w=600&q=80", "desc": "Soft breathable knit sweater for office & casual.", "sizes": ["S", "M", "L"]},
    {"id": 15, "name": "Chunky Cardigan Sweater", "category": "sweaters", "price": 2450, "image": "https://images.unsplash.com/photo-1583743814966-8936f5b7be1a?auto=format&fit=crop&w=600&q=80", "desc": "Button-up chunky knit cardigan for cold nights.", "sizes": ["S", "M", "L", "XL"]},
    {"id": 16, "name": "Striped Winter Sweater", "category": "sweaters", "price": 1850, "image": "https://images.unsplash.com/photo-1614975059251-992f11792b9f?auto=format&fit=crop&w=600&q=80", "desc": "Cozy striped wool-cotton blend pullover.", "sizes": ["S", "M", "L"]},
    {"id": 17, "name": "Waterproof Snow Boots", "category": "shoes", "price": 3200, "image": "https://images.unsplash.com/photo-1520639888713-7851133b1ed0?auto=format&fit=crop&w=600&q=80", "desc": "Heavy-duty insulated boots for rain & snow.", "sizes": ["40", "41", "42", "43", "44"]},
    {"id": 18, "name": "Suede Desert Ankle Boots", "category": "shoes", "price": 2750, "image": "https://images.unsplash.com/photo-1549298916-b41d501d3772?auto=format&fit=crop&w=600&q=80", "desc": "Classic winter suede boots with crepe sole.", "sizes": ["40", "41", "42", "43"]},
    {"id": 19, "name": "Leather Combat Boots", "category": "shoes", "price": 3100, "image": "https://images.unsplash.com/photo-1608256246200-53e635b5b65f?auto=format&fit=crop&w=600&q=80", "desc": "Rugged lace-up leather boots with warm lining.", "sizes": ["40", "41", "42", "43", "44"]},
    {"id": 20, "name": "Fleece-Lined Slip-On Shoes", "category": "shoes", "price": 2200, "image": "https://images.unsplash.com/photo-1560769629-975ec94e6a86?auto=format&fit=crop&w=600&q=80", "desc": "Easy slip-on winter sneakers with plush interior.", "sizes": ["40", "41", "42", "43"]},
    # More Hoodies
    {"id": 21, "name": "Charcoal Heavy Fleece Hoodie", "category": "hoodies", "price": 1900, "image": "https://images.unsplash.com/photo-1556821840-3a63f95609a7?auto=format&fit=crop&w=600&q=80", "desc": "Thick charcoal fleece hoodie for daily winter wear.", "sizes": ["S", "M", "L", "XL"]},
    {"id": 22, "name": "Olive Oversized Drop-Shoulder Hoodie", "category": "hoodies", "price": 2150, "image": "https://images.unsplash.com/photo-1578768079052-aa76e52ff62e?auto=format&fit=crop&w=600&q=80", "desc": "Trendy drop-shoulder fit with soft inner fleece.", "sizes": ["S", "M", "L", "XL"]},
    {"id": 23, "name": "Navy Blue Kangaroo Hoodie", "category": "hoodies", "price": 1800, "image": "https://images.unsplash.com/photo-1509942774463-acf339cf87d5?auto=format&fit=crop&w=600&q=80", "desc": "Classic navy pullover with ribbed cuffs.", "sizes": ["S", "M", "L"]},
    {"id": 24, "name": "Maroon Winter Tech Hoodie", "category": "hoodies", "price": 2300, "image": "https://images.unsplash.com/photo-1618354691373-d851c5c3a990?auto=format&fit=crop&w=600&q=80", "desc": "Wind-resistant tech fleece with zip pocket.", "sizes": ["S", "M", "L", "XL"]},
    # More Sweaters
    {"id": 25, "name": "Argyle Pattern Knit Sweater", "category": "sweaters", "price": 2050, "image": "https://images.unsplash.com/photo-1576566588028-4147f3842f27?auto=format&fit=crop&w=600&q=80", "desc": "Classic diamond-pattern warm wool sweater.", "sizes": ["S", "M", "L", "XL"]},
    {"id": 26, "name": "Ribbed Fisherman Sweater", "category": "sweaters", "price": 2400, "image": "https://images.unsplash.com/photo-1620799140408-edc6dcb6d633?auto=format&fit=crop&w=600&q=80", "desc": "Thick-knit fisherman pullover for extreme cold.", "sizes": ["S", "M", "L"]},
    {"id": 27, "name": "Cream Mock-Neck Sweater", "category": "sweaters", "price": 1990, "image": "https://images.unsplash.com/photo-1434389677669-e08b4cac3105?auto=format&fit=crop&w=600&q=80", "desc": "Soft cream mock-neck knit for smart casual looks.", "sizes": ["S", "M", "L", "XL"]},
    {"id": 28, "name": "Half-Zip Wool Sweater", "category": "sweaters", "price": 2350, "image": "https://images.unsplash.com/photo-1583743814966-8936f5b7be1a?auto=format&fit=crop&w=600&q=80", "desc": "High-collar half-zip sweater in dark grey.", "sizes": ["S", "M", "L", "XL"]},
    {"id": 29, "name": "Fair Isle Winter Pullover", "category": "sweaters", "price": 2250, "image": "https://images.unsplash.com/photo-1614975059251-992f11792b9f?auto=format&fit=crop&w=600&q=80", "desc": "Festive Nordic-inspired knit sweater.", "sizes": ["S", "M", "L"]},
    # Leather Jackets & Coats
    {"id": 30, "name": "Classic Black Biker Leather Jacket", "category": "jackets", "price": 4500, "image": "https://images.unsplash.com/photo-1551028719-00167b16eac5?auto=format&fit=crop&w=600&q=80", "desc": "Faux-leather moto jacket with silver zippers.", "sizes": ["S", "M", "L", "XL"]},
    {"id": 31, "name": "Brown Bomber Leather Jacket", "category": "jackets", "price": 4300, "image": "https://images.unsplash.com/photo-1520975954732-35dd22299614?auto=format&fit=crop&w=600&q=80", "desc": "Ribbed-hem brown leather bomber with warm lining.", "sizes": ["M", "L", "XL"]},
    {"id": 32, "name": "Shearling Collar Leather Jacket", "category": "jackets", "price": 4800, "image": "https://images.unsplash.com/photo-1544022613-e87ca75a784a?auto=format&fit=crop&w=600&q=80", "desc": "Aviator-style leather jacket with plush fur collar.", "sizes": ["M", "L", "XL"]},
    {"id": 33, "name": "Cafe Racer Leather Jacket", "category": "jackets", "price": 4100, "image": "https://images.unsplash.com/photo-1539533018447-63fcce2678e3?auto=format&fit=crop&w=600&q=80", "desc": "Minimalist slim-fit stand-collar leather jacket.", "sizes": ["S", "M", "L", "XL"]},
    {"id": 34, "name": "Distressed Vintage Leather Jacket", "category": "jackets", "price": 4600, "image": "https://images.unsplash.com/photo-1551028719-00167b16eac5?auto=format&fit=crop&w=600&q=80", "desc": "Rugged vintage-wash leather jacket.", "sizes": ["M", "L", "XL"]},
    # More Winter Shoes
    {"id": 35, "name": "Fur-Lined Hiking Boots", "category": "shoes", "price": 3350, "image": "https://images.unsplash.com/photo-1520639888713-7851133b1ed0?auto=format&fit=crop&w=600&q=80", "desc": "Deep-lug sole winter trail boots.", "sizes": ["40", "41", "42", "43", "44"]},
    {"id": 36, "name": "Tan Leather Chukka Boots", "category": "shoes", "price": 2850, "image": "https://images.unsplash.com/photo-1638247025967-b4e38f787b76?auto=format&fit=crop&w=600&q=80", "desc": "Smart-casual tan leather ankle boots.", "sizes": ["40", "41", "42", "43"]},
    {"id": 37, "name": "All-Black Winter Trainers", "category": "shoes", "price": 2400, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=600&q=80", "desc": "Water-repellent mesh & leather winter trainers.", "sizes": ["40", "41", "42", "43", "44"]},
    {"id": 38, "name": "Suede Winter Loafers", "category": "shoes", "price": 2600, "image": "https://images.unsplash.com/photo-1549298916-b41d501d3772?auto=format&fit=crop&w=600&q=80", "desc": "Warm fleece-lined suede loafers.", "sizes": ["40", "41", "42", "43"]},
    {"id": 39, "name": "Insulated Lace-Up Work Boots", "category": "shoes", "price": 3450, "image": "https://images.unsplash.com/photo-1608256246200-53e635b5b65f?auto=format&fit=crop&w=600&q=80", "desc": "Heavy-duty winter boots with padded collar.", "sizes": ["40", "41", "42", "43", "44"]},
    {"id": 40, "name": "Thermal Running Sneakers", "category": "shoes", "price": 2550, "image": "https://images.unsplash.com/photo-1560769629-975ec94e6a86?auto=format&fit=crop&w=600&q=80", "desc": "Lightweight cushioned sneakers for cold mornings.", "sizes": ["40", "41", "42", "43"]},
    # Mufflers & Winter Accessories
    {"id": 41, "name": "Plaid Tartan Wool Muffler", "category": "accessories", "price": 750, "image": "https://images.unsplash.com/photo-1520903920243-00d872a2d1c9?auto=format&fit=crop&w=600&q=80", "desc": "Classic red & black check winter muffler.", "sizes": ["One Size"]},
    {"id": 42, "name": "Knitted Cable Muffler", "category": "accessories", "price": 800, "image": "https://images.unsplash.com/photo-1520903920243-00d872a2d1c9?auto=format&fit=crop&w=600&q=80", "desc": "Extra-long chunky knit wool muffler.", "sizes": ["One Size"]},
    {"id": 43, "name": "Pashmina Fringed Muffler", "category": "accessories", "price": 950, "image": "https://images.unsplash.com/photo-1520903920243-00d872a2d1c9?auto=format&fit=crop&w=600&q=80", "desc": "Soft pashmina-blend muffler in camel.", "sizes": ["One Size"]},
    {"id": 44, "name": "Thermal Fleece Neck Warmer", "category": "accessories", "price": 500, "image": "https://images.unsplash.com/photo-1576871337632-b9aef4c17ab9?auto=format&fit=crop&w=600&q=80", "desc": "Windproof fleece neck gaiter for bikers.", "sizes": ["One Size"]},
    {"id": 45, "name": "Striped Men's Wool Muffler", "category": "accessories", "price": 700, "image": "https://images.unsplash.com/photo-1520903920243-00d872a2d1c9?auto=format&fit=crop&w=600&q=80", "desc": "Navy & grey striped formal winter muffler.", "sizes": ["One Size"]},
]


def seed_products():
    existing_ids = {p["id"] for p in products_col.find({}, {"id": 1, "_id": 0})}
    missing = [dict(p) for p in DEFAULT_PRODUCTS if p["id"] not in existing_ids]
    if missing:
        products_col.insert_many(missing)


def require_admin(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        pw = request.headers.get("X-Admin-Password", "")
        if pw != ADMIN_PASSWORD:
            return jsonify({"error": "Unauthorized: Invalid admin password"}), 401
        return f(*args, **kwargs)
    return decorated


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


# --- Products ---
@app.route("/api/products", methods=["GET"])
def get_products():
    seed_products()
    items = list(products_col.find({}, {"_id": 0}))
    return jsonify(items)


@app.route("/api/products", methods=["POST"])
@require_admin
def add_product():
    data = request.json or {}
    cat = data.get("category", "hoodies")
    prod = {
        "id": int(datetime.now().timestamp() * 1000),
        "name": data.get("name", "").strip(),
        "category": cat,
        "price": int(data.get("price", 0)),
        "image": data.get("image", "").strip(),
        "icon": data.get("icon", "🧥"),
        "desc": data.get("desc", "").strip(),
        "sizes": ["40", "41", "42", "43", "44"] if cat == "shoes" else ["S", "M", "L", "XL"],
    }
    products_col.insert_one(dict(prod))
    return jsonify(prod), 201


@app.route("/api/products/<int:prod_id>", methods=["DELETE"])
@require_admin
def delete_product(prod_id):
    res = products_col.delete_one({"id": prod_id})
    if res.deleted_count == 0:
        return jsonify({"error": "Product not found"}), 404
    return jsonify({"ok": True})


# --- Auth & Users ---
@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.json or {}
    email = data.get("email", "").strip().lower()
    if not email or not data.get("password"):
        return jsonify({"error": "Email and password required"}), 400
    if users_col.find_one({"email": email}):
        return jsonify({"error": "Account with this email already exists"}), 409

    user = {
        "name": data.get("name", "").strip(),
        "email": email,
        "phone": data.get("phone", "").strip(),
        "address": data.get("address", "").strip(),
        "password": data.get("password"),
        "walletBalance": 5000,
        "walletTx": [
            {"title": "Welcome Bonus", "amount": 5000, "type": "credit", "date": datetime.now().strftime("%Y-%m-%d")}
        ],
    }
    users_col.insert_one(dict(user))
    user.pop("password", None)
    return jsonify(user), 201


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.json or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    user = users_col.find_one({"email": email, "password": password}, {"_id": 0, "password": 0})
    if not user:
        return jsonify({"error": "Invalid email or password"}), 401
    return jsonify(user)


# --- Wallet ---
@app.route("/api/wallet/topup", methods=["POST"])
def wallet_topup():
    data = request.json or {}
    email = data.get("email", "").strip().lower()
    amount = int(data.get("amount", 0))
    if not email or amount < 100:
        return jsonify({"error": "Valid email and amount >= 100 required"}), 400

    tx = {"title": "Wallet Top-Up (Online)", "amount": amount, "type": "credit", "date": datetime.now().strftime("%Y-%m-%d")}
    res = users_col.find_one_and_update(
        {"email": email},
        {"$inc": {"walletBalance": amount}, "$push": {"walletTx": {"$each": [tx], "$position": 0}}},
        projection={"_id": 0, "password": 0},
        return_document=True,
    )
    if not res:
        return jsonify({"error": "User not found"}), 404
    return jsonify(res)


# --- Orders ---
@app.route("/api/orders", methods=["POST"])
def place_order():
    data = request.json or {}
    total = int(data.get("total", 0))
    method = data.get("paymentMethod", "COD")
    email = (data.get("email") or "Guest").strip().lower()

    if method == "Wallet":
        if email == "guest":
            return jsonify({"error": "Please login to pay with Wallet"}), 400
        user = users_col.find_one({"email": email})
        if not user or user.get("walletBalance", 0) < total:
            return jsonify({"error": "Insufficient Wallet balance"}), 400
        tx = {"title": "Order Payment", "amount": total, "type": "debit", "date": datetime.now().strftime("%Y-%m-%d")}
        users_col.update_one(
            {"email": email},
            {"$inc": {"walletBalance": -total}, "$push": {"walletTx": {"$each": [tx], "$position": 0}}},
        )

    order = {
        "id": f"ORD-{random.randint(100000, 999999)}",
        "customer": data.get("customer", ""),
        "phone": data.get("phone", ""),
        "city": data.get("city", ""),
        "address": data.get("address", ""),
        "email": email,
        "paymentMethod": method,
        "items": data.get("items", []),
        "total": total,
        "status": "Pending",
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    orders_col.insert_one(dict(order))
    return jsonify(order), 201


@app.route("/api/orders/my", methods=["GET"])
def my_orders():
    email = request.args.get("email", "").strip().lower()
    items = list(orders_col.find({"email": email}, {"_id": 0}).sort("date", -1))
    return jsonify(items)


# --- Admin ---
@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    pw = (request.json or {}).get("password", "")
    if pw != ADMIN_PASSWORD:
        return jsonify({"error": "Invalid admin password"}), 401
    return jsonify({"ok": True})


@app.route("/api/admin/orders", methods=["GET"])
@require_admin
def admin_orders():
    items = list(orders_col.find({}, {"_id": 0}).sort("date", -1))
    return jsonify(items)


@app.route("/api/admin/orders/<order_id>", methods=["PATCH"])
@require_admin
def admin_update_order(order_id):
    status = (request.json or {}).get("status", "Pending")
    res = orders_col.update_one({"id": order_id}, {"$set": {"status": status}})
    if res.matched_count == 0:
        return jsonify({"error": "Order not found"}), 404
    return jsonify({"ok": True, "status": status})


@app.route("/api/admin/users", methods=["GET"])
@require_admin
def admin_users():
    items = list(users_col.find({}, {"_id": 0, "password": 0}))
    return jsonify(items)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT, debug=True)
