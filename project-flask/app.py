
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "foodie_secret_key"

# Food menu
foods = [
    {"id": 1, "name": "Idli", "price": 40, "emoji": "🍘", "category": "Breakfast"},
    {"id": 2, "name": "Dosa", "price": 60, "emoji": "🥞", "category": "Breakfast"},
    {"id": 3, "name": "Pongal", "price": 70, "emoji": "🍚", "category": "Breakfast"},
    {"id": 4, "name": "Poori", "price": 65, "emoji": "🫓", "category": "Breakfast"},

    {"id": 5, "name": "Chicken Biryani", "price": 180, "emoji": "🍛", "category": "Lunch"},
    {"id": 6, "name": "Veg Meals", "price": 120, "emoji": "🍱", "category": "Lunch"},
    {"id": 7, "name": "Fried Rice", "price": 140, "emoji": "🍚", "category": "Lunch"},
    {"id": 8, "name": "Chicken Rice", "price": 160, "emoji": "🍗", "category": "Lunch"},

    {"id": 9, "name": "Parotta", "price": 50, "emoji": "🫓", "category": "Dinner"},
    {"id": 10, "name": "Noodles", "price": 130, "emoji": "🍜", "category": "Dinner"},
    {"id": 11, "name": "Pizza", "price": 250, "emoji": "🍕", "category": "Dinner"},
    {"id": 12, "name": "Burger", "price": 120, "emoji": "🍔", "category": "Dinner"},

    {"id": 13, "name": "French Fries", "price": 80, "emoji": "🍟", "category": "Snacks"},
    {"id": 14, "name": "Sandwich", "price": 90, "emoji": "🥪", "category": "Snacks"},
    {"id": 15, "name": "Samosa", "price": 30, "emoji": "🥟", "category": "Snacks"},
    {"id": 16, "name": "Chicken Nuggets", "price": 150, "emoji": "🍗", "category": "Snacks"},

    {"id": 17, "name": "Ice Cream", "price": 70, "emoji": "🍨", "category": "Desserts"},
    {"id": 18, "name": "Chocolate Cake", "price": 110, "emoji": "🍰", "category": "Desserts"},
    {"id": 19, "name": "Donut", "price": 60, "emoji": "🍩", "category": "Desserts"},

    {"id": 20, "name": "Cold Coffee", "price": 100, "emoji": "🥤", "category": "Drinks"},
    {"id": 21, "name": "Milkshake", "price": 90, "emoji": "🥛", "category": "Drinks"},
    {"id": 22, "name": "Hot Coffee", "price": 50, "emoji": "☕", "category": "Drinks"}
]


def get_cart_details():
    cart = session.get("cart", {})
    items = []
    total = 0

    for food in foods:
        quantity = cart.get(str(food["id"]), 0)

        if quantity > 0:
            subtotal = food["price"] * quantity

            items.append({
                **food,
                "quantity": quantity,
                "subtotal": subtotal
            })

            total += subtotal

    return items, total


@app.route("/")
def home():
    cart_items, total = get_cart_details()

    return render_template(
        "index.html",
        foods=foods,
        cart_items=cart_items,
        total=total
    )


@app.route("/add/<int:food_id>", methods=["POST"])
def add_to_cart(food_id):
    if not any(food["id"] == food_id for food in foods):
        return redirect(url_for("home"))

    cart = session.get("cart", {})
    key = str(food_id)

    cart[key] = min(cart.get(key, 0) + 1, 99)
    session["cart"] = cart

    flash("Item added to your order!")
    return redirect(url_for("home"))


@app.route("/update/<int:food_id>", methods=["POST"])
def update_cart(food_id):
    cart = session.get("cart", {})
    key = str(food_id)

    try:
        quantity = int(request.form.get("quantity", 0))
    except ValueError:
        quantity = 0

    if quantity <= 0:
        cart.pop(key, None)
    elif any(food["id"] == food_id for food in foods):
        cart[key] = min(quantity, 99)

    session["cart"] = cart
    return redirect(url_for("home"))


@app.route("/remove/<int:food_id>", methods=["POST"])
def remove_item(food_id):
    cart = session.get("cart", {})
    cart.pop(str(food_id), None)
    session["cart"] = cart

    return redirect(url_for("home"))


@app.route("/checkout", methods=["POST"])
def checkout():
    customer = request.form.get("customer", "").strip()
    cart_items, total = get_cart_details()

    if not customer:
        flash("Please enter your name.")
    elif not cart_items:
        flash("Please add items before placing an order.")
    else:
        session["last_order"] = {
            "customer": customer,
            "items": cart_items,
            "total": total
        }
        session["cart"] = {}
        flash("Order placed successfully! Thank you, " + customer + "!")

    return redirect(url_for("home"))


@app.route("/clear")
def clear_cart():
    session["cart"] = {}
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)

