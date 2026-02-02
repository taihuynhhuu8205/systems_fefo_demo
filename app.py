from flask import Flask, render_template, request, redirect, flash
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from flask import send_file
import io

app = Flask(__name__)
app.secret_key = "fefo_secret_key"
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

    flash("Nhập kho thành công!", "success")
    return redirect("/")

# ===== XUẤT KHO =====
@app.route("/xuat")
def xuat():
    # Gom tổng tồn theo sản phẩm
    product_stock = {}
    for item in inventory:
        product_stock[item["product"]] = product_stock.get(item["product"], 0) + item["quantity"]
    
    return render_template(
        "xuat.html", 
        stock_data=product_stock,
        active_page="xuat"
    )

@app.route("/export", methods=["POST"])
def export_goods():
    product = request.form["product"]
    export_qty = int(request.form["quantity"])

    batches = sorted(
        [i for i in inventory if i["product"] == product],
        key=lambda x: x["expiry"]
    )

    total_stock = sum(i["quantity"] for i in batches)

    if export_qty > total_stock:
        return "Xuất quá số lượng tồn!", 400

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
    return redirect("/export-success")

@app.route("/export-success")
def export_success():
    return render_template(
        "export_success.html",
        active_page="xuat"
    )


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

@app.route("/export-pdf")
def export_pdf():
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4
    y = height - 40

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(40, y, "BÁO CÁO TỒN KHO FEFO")
    y -= 30

    pdf.setFont("Helvetica", 10)
    today = datetime.now().strftime("%d/%m/%Y")
    pdf.drawString(40, y, f"Ngày xuất báo cáo: {today}")
    y -= 30

    # Header bảng
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(40, y, "Sản phẩm")
    pdf.drawString(160, y, "Số lượng")
    pdf.drawString(240, y, "Hạn dùng")
    pdf.drawString(330, y, "Ngày còn")
    pdf.drawString(410, y, "Trạng thái")
    y -= 15

    pdf.setFont("Helvetica", 10)

    update_inventory()

    for item in inventory:
        if y < 50:
            pdf.showPage()
            y = height - 40

        pdf.drawString(40, y, item["product"])
        pdf.drawString(170, y, str(item["quantity"]))
        pdf.drawString(240, y, item["expiry"].strftime("%d/%m/%Y"))
        pdf.drawString(340, y, str(item["days_left"]))

        status_text = {
            "critical": "Nguy hiểm",
            "danger": "Sắp hết hạn",
            "warning": "Theo dõi",
            "safe": "An toàn"
        }

        pdf.drawString(410, y, status_text[item["status"]])
        y -= 15

    pdf.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="bao_cao_fefo.pdf",
        mimetype="application/pdf"
    )

if __name__ == "__main__":
    app.run(debug=True)
