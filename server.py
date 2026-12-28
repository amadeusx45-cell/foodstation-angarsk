"""Local Foodstation server. Run with Python 3.10 or newer."""
import argparse
import json
import os
import smtplib
import sqlite3
import webbrowser
from email.message import EmailMessage
from functools import partial
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "foodstation.sqlite3"
MENU = json.loads((ROOT / "menu.json").read_text(encoding="utf-8-sig"))
ITEMS = {}
for group in MENU:
    for item in group["items"]:
        if not item.get("availability", True):
            continue
        if item.get("variants"):
            for variant in item["variants"]:
                ITEMS[variant["id"]] = {
                    **item, "id":variant["id"], "name":item["name"] + " · " + variant["label"],
                    "price":variant["price"], "weight":variant["weight"]
                }
        else:
            ITEMS[item["id"]] = item

@contextmanager
def connect():
    db = sqlite3.connect(DB, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()

def initialize():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS orders (
          id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT DEFAULT CURRENT_TIMESTAMP,
          name TEXT NOT NULL, phone TEXT NOT NULL, method TEXT NOT NULL,
          address TEXT, comment TEXT, items TEXT NOT NULL, total INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS reviews (
          id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT DEFAULT CURRENT_TIMESTAMP,
          name TEXT NOT NULL, rating INTEGER NOT NULL, text TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS order_notifications (
          order_id INTEGER PRIMARY KEY, sent TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """)

def notify_order(order_id):
    """Send an optional email after the order has been saved."""
    host = os.environ.get("SMTP_HOST")
    recipient = os.environ.get("ORDER_EMAIL")
    sender = os.environ.get("SMTP_FROM")
    if not all((host, recipient, sender)):
        return False
    with connect() as db:
        row = db.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
        sent = db.execute("SELECT 1 FROM order_notifications WHERE order_id=?", (order_id,)).fetchone()
    if not row or sent:
        return bool(sent)
    message = EmailMessage()
    message["Subject"] = f"Фудстанция · заказ № {order_id}"
    message["From"] = sender
    message["To"] = recipient
    items = json.loads(row["items"])
    lines = [f'{item["name"]} × {item["qty"]} — {item["price"] * item["qty"]} ₽' +
             (f' (соус: {item["sauce"]})' if item.get("sauce") else "") for item in items]
    method = "Самовывоз" if row["method"] == "pickup" else "Доставка"
    message.set_content("\n".join([f"Заказ № {order_id}", row["created"], row["name"], row["phone"],
        method, row["address"] or "", *lines, f'Итого: {row["total"]} ₽', row["comment"] or ""]))
    try:
        with smtplib.SMTP_SSL(host, int(os.environ.get("SMTP_PORT", "465")), timeout=10) as smtp:
            if os.environ.get("SMTP_USER"):
                smtp.login(os.environ["SMTP_USER"], os.environ.get("SMTP_PASSWORD", ""))
            smtp.send_message(message)
        with connect() as db:
            db.execute("INSERT OR IGNORE INTO order_notifications (order_id) VALUES (?)", (order_id,))
        return True
    except (OSError, ValueError, smtplib.SMTPException):
        return False

def field(data, key, limit, required=False):
    value = data.get(key, "")
    if not isinstance(value, str):
        raise ValueError("Некорректное поле: " + key)
    value = value.strip()
    if len(value) > limit or (required and not value):
        raise ValueError("Проверьте поле: " + key)
    return value

class Handler(SimpleHTTPRequestHandler):
    def reply(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/reviews":
            with connect() as db:
                rows = db.execute("SELECT name, rating, text FROM reviews ORDER BY id DESC LIMIT 100").fetchall()
            return self.reply(200, [dict(row) for row in rows])
        if self.path.startswith("/api/"):
            return self.reply(404, {"error": "Не найдено."})
        # Serve only the public website files.
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html", "/styles.css", "/app.js", "/sky.js", "/menu.json", "/assets/credits.json", "/assets/favicon.svg") or path.startswith("/assets/food/") or path in PUBLIC_PHOTOS:
            return super().do_GET()
        self.send_error(404)

    def do_POST(self):
        if self.path not in ("/api/orders", "/api/reviews"):
            return self.reply(404, {"error": "Не найдено."})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size < 1 or size > 20000:
                raise ValueError("Некорректный размер запроса.")
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError("Некорректные данные.")
            name = field(data, "name", 60, True)
            if self.path == "/api/reviews":
                rating = int(data.get("rating", 0))
                if rating not in range(1, 6):
                    raise ValueError("Выберите оценку от 1 до 5.")
                text = field(data, "text", 1000, True)
                with connect() as db:
                    db.execute("INSERT INTO reviews (name,rating,text) VALUES (?,?,?)", (name,rating,text))
                return self.reply(201, {"ok": True})
            phone = field(data, "phone", 30, True)
            if sum(c.isdigit() for c in phone) < 10:
                raise ValueError("Проверьте номер телефона.")
            method = field(data, "method", 20, True)
            if method not in ("pickup", "delivery"):
                raise ValueError("Выберите способ получения.")
            address = field(data, "address", 200, method == "delivery")
            comment = field(data, "comment", 1000)
            rows = data.get("items")
            if not isinstance(rows, list) or not 1 <= len(rows) <= 100:
                raise ValueError("Корзина пуста или заполнена неверно.")
            items, total = [], 0
            for row in rows:
                if not isinstance(row, dict):
                    raise ValueError("Некорректная позиция.")
                item_id, qty = row.get("id"), row.get("qty")
                if type(item_id) is not int or type(qty) is not int or not 1 <= qty <= 99:
                    raise ValueError("Некорректное количество.")
                item = ITEMS.get(item_id)
                if not item or item["price"] is None:
                    raise ValueError("Позиция недоступна.")
                sauce = row.get("sauce", "")
                allowed_sauces = {"Кетчуп", "Горчичный", "Сальса", "Чесночный", "Сырный", "BBQ"}
                if sauce and (not isinstance(sauce, str) or sauce not in allowed_sauces or
                              not (item.get("category") == "Наборы" or 39 <= item_id <= 41)):
                    raise ValueError("Проверьте выбранный соус.")
                items.append({"id":item_id, "name":item["name"], "price":item["price"], "qty":qty, "sauce":sauce})
                total += item["price"] * qty
            with connect() as db:
                cursor = db.execute("INSERT INTO orders (name,phone,method,address,comment,items,total) VALUES (?,?,?,?,?,?,?)",
                    (name,phone,method,address,comment,json.dumps(items,ensure_ascii=False),total))
                order_id = cursor.lastrowid
            notify_order(order_id)
            return self.reply(201, {"id":order_id})
        except (ValueError, TypeError, json.JSONDecodeError) as error:
            return self.reply(400, {"error": str(error)})
        except sqlite3.Error:
            return self.reply(500, {"error": "Не удалось сохранить данные."})

PUBLIC_PHOTOS = {"/photo_529191145448532501" + str(n) + "_y.jpg" for n in range(4, 9)}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--open", action="store_true", help="Open the site in the default browser")
    parser.add_argument("--orders", action="store_true", help="Print saved orders")
    parser.add_argument("--notify-pending", action="store_true", help="Send unsent orders using configured SMTP")
    args = parser.parse_args()
    initialize()
    if args.notify_pending:
        with connect() as db:
            ids = [row[0] for row in db.execute("SELECT id FROM orders WHERE id NOT IN (SELECT order_id FROM order_notifications)")]
        for order_id in ids:
            print(f"{order_id}: " + ("отправлено" if notify_order(order_id) else "ожидает отправки"))
    elif args.orders:
        with connect() as db:
            for row in db.execute("SELECT * FROM orders ORDER BY id DESC"):
                print(json.dumps(dict(row), ensure_ascii=False))
    else:
        server = ThreadingHTTPServer((args.host, args.port), partial(Handler, directory=str(ROOT)))
        print(f"Фудстанция: http://127.0.0.1:{args.port}", flush=True)
        if args.open:
            webbrowser.open(f"http://127.0.0.1:{args.port}/")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            server.server_close()
