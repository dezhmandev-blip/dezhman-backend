# -*- coding: utf-8 -*-
"""
دژمان - سرور بکند (Flask)
مدیریت لیدربورد، کدهای هدیه، و محصولات درون‌برنامه‌ای
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import hashlib
import time
import os

from game_data import GIFT_CODES, SHOP_ITEMS, DIFFICULTY

app = Flask(__name__)
CORS(app)  # اجازه‌ی اتصال از مرورگر

DB_PATH = "dezhman.db"

# ==================== ساخت دیتابیس ====================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # جدول لیدربورد
    c.execute("""
        CREATE TABLE IF NOT EXISTS leaderboard (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT    NOT NULL,
            score     INTEGER NOT NULL,
            wave      INTEGER NOT NULL DEFAULT 0,
            kills     INTEGER NOT NULL DEFAULT 0,
            difficulty TEXT   NOT NULL DEFAULT 'normal',
            submitted_at INTEGER NOT NULL
        )
    """)

    # جدول استفاده از کدهای هدیه (جلوگیری از تقلب)
    c.execute("""
        CREATE TABLE IF NOT EXISTS used_codes (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id  TEXT    NOT NULL,
            code       TEXT    NOT NULL,
            used_at    INTEGER NOT NULL,
            UNIQUE(player_id, code)
        )
    """)

    conn.commit()
    conn.close()
    print("✅ دیتابیس آماده شد.")


# ==================== لیدربورد ====================

@app.route("/api/leaderboard", methods=["GET"])
def get_leaderboard():
    """دریافت ۱۰ نفر برتر"""
    difficulty = request.args.get("difficulty", "all")

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    if difficulty == "all":
        c.execute("""
            SELECT name, score, wave, kills, difficulty, submitted_at
            FROM leaderboard
            ORDER BY score DESC
            LIMIT 10
        """)
    else:
        c.execute("""
            SELECT name, score, wave, kills, difficulty, submitted_at
            FROM leaderboard
            WHERE difficulty = ?
            ORDER BY score DESC
            LIMIT 10
        """, (difficulty,))

    rows = c.fetchall()
    conn.close()

    result = []
    for i, row in enumerate(rows, 1):
        result.append({
            "rank":       i,
            "name":       row[0],
            "score":      row[1],
            "wave":       row[2],
            "kills":      row[3],
            "difficulty": row[4],
            "date":       row[5],
        })

    return jsonify({"ok": True, "leaderboard": result})


@app.route("/api/leaderboard/submit", methods=["POST"])
def submit_score():
    """ثبت امتیاز جدید"""
    data = request.get_json()

    # اعتبارسنجی ورودی
    name  = str(data.get("name", "")).strip()[:20]
    score = int(data.get("score", 0))
    wave  = int(data.get("wave", 0))
    kills = int(data.get("kills", 0))
    diff  = data.get("difficulty", "normal")

    if not name:
        return jsonify({"ok": False, "error": "نام لازم است"}), 400
    if score < 0 or score > 10_000_000:
        return jsonify({"ok": False, "error": "امتیاز نامعتبر"}), 400
    if diff not in DIFFICULTY:
        return jsonify({"ok": False, "error": "سطح نامعتبر"}), 400

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO leaderboard (name, score, wave, kills, difficulty, submitted_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, score, wave, kills, diff, int(time.time())))
    conn.commit()
    conn.close()

    return jsonify({"ok": True, "message": "امتیاز ثبت شد! 🎉"})


# ==================== کدهای هدیه ====================

@app.route("/api/redeem", methods=["POST"])
def redeem_code():
    """استفاده از کد هدیه"""
    data      = request.get_json()
    code      = str(data.get("code", "")).strip()
    player_id = str(data.get("player_id", "")).strip()

    if not code or not player_id:
        return jsonify({"ok": False, "error": "کد یا شناسه‌ی بازیکن ناقص است"}), 400

    # بررسی وجود کد
    if code not in GIFT_CODES:
        return jsonify({"ok": False, "error": "کد نامعتبر است ❌"}), 404

    # بررسی تکراری نبودن
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute("""
            INSERT INTO used_codes (player_id, code, used_at)
            VALUES (?, ?, ?)
        """, (player_id, code, int(time.time())))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"ok": False, "error": "این کد قبلاً استفاده شده ⚠️"}), 409

    conn.close()

    reward = GIFT_CODES[code]
    return jsonify({
        "ok":      True,
        "message": "کد با موفقیت فعال شد! 🎁",
        "reward":  reward,
    })


# ==================== اطلاعات محصولات ====================

@app.route("/api/shop", methods=["GET"])
def get_shop():
    """دریافت لیست محصولات فروشگاه"""
    return jsonify({"ok": True, "shop": SHOP_ITEMS})


@app.route("/api/shop/verify", methods=["POST"])
def verify_purchase():
    """تأیید خرید (برای اتصال به مایکت یا کافه‌بازار در آینده)"""
    data = request.get_json()
    sku  = data.get("sku", "")
    # اینجا می‌توانی با API مایکت/کافه‌بازار اتصال برقرار کنی
    # فعلاً فقط بررسی می‌کنیم که SKU معتبر باشد
    all_skus = []
    for cat in SHOP_ITEMS.values():
        for item in cat.values():
            all_skus.append(item["sku"])

    if sku in all_skus:
        return jsonify({"ok": True, "verified": True})
    return jsonify({"ok": False, "verified": False, "error": "SKU نامعتبر"})


# ==================== اجرا ====================

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    print(f"🎮 سرور دژمان روی پورت {port} شروع به کار کرد")
    app.run(host="0.0.0.0", port=port, debug=False)
