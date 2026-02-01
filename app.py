from flask import Flask, render_template, request, redirect
from datetime import datetime

app = Flask(__name__)

inventory = []

def update_inventory():
    today = datetime.now().date()
    inventory.sort(key=lambda x: x["expiry"])

    for item in inventory:
        days_left = (item["expiry"] - today).days
        item["days_left"] = days_left

        if days_left <= 3:
            item["status"] = "critical"
        elif days_left <= 7:
            item["status"] = "danger"
        elif days_left <= 30:
            item["status"] = "warning"
        else:
            item["status"] = "safe"

# ===== NHẬP KHO =====
@app.route("/")
def nhap():
    return render_template("nhap.html", active_page="nhap")

@app.route("/import", methods=["POST"])
def import_goods():
    inventory.append({
        "product": request.form["product"],
        "quantity": int(request.form["quantity"]),
        "expiry": datetime.strptime(request.form["expiry"], "%Y-%m-%d").date()
    })
    return redirect("/tonkho")

# ===== XUẤT KHO =====
@app.route("/xuat")
def xuat():
    return render_template("xuat.html", active_page="xuat")

@app.route("/export", methods=["POST"])
def export_goods():
    product = request.form["product"]
    export_qty = int(request.form["quantity"])

    batches = sorted(
        [i for i in inventory if i["product"] == product],
        key=lambda x: x["expiry"]
    )

    for batch in batches:
        if export_qty <= 0:
            break
        if batch["quantity"] <= export_qty:
            export_qty -= batch["quantity"]
            batch["quantity"] = 0
        else:
            batch["quantity"] -= export_qty
            export_qty = 0

    inventory[:] = [i for i in inventory if i["quantity"] > 0]
    return redirect("/tonkho")

# ===== TỒN KHO + FILTER =====
@app.route("/tonkho")
def tonkho():
    filter_mode = request.args.get("filter")
    update_inventory()

    if filter_mode == "expiring":
        filtered_inventory = [i for i in inventory if i["days_left"] <= 7]
    else:
        filtered_inventory = inventory

    return render_template(
        "tonkho.html",
        inventory=filtered_inventory,
        filter_mode=filter_mode,
        active_page="tonkho"
    )

# ===== CẢNH BÁO =====
@app.route("/canhbao")
def canhbao():
    update_inventory()
    warning_items = [i for i in inventory if i["days_left"] <= 7]
    return render_template(
        "canhbao.html", 
        warning_items=warning_items,
        active_page="canhbao"
    )

if __name__ == "__main__":
    app.run(debug=True)
