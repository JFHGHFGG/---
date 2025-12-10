# app.py
import os
import json
import threading
import time
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import Flask, render_template, jsonify, request, session, redirect, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "user_data")
CITIES_FILE = os.path.join(BASE_DIR, "cities.json")
USERS_FILE = os.path.join(BASE_DIR, "users.json")
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")
SENSORS_FILE = os.path.join(BASE_DIR, "sensors.json")

os.makedirs(DATA_DIR, exist_ok=True)

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = os.environ.get("SMARTCTL_SECRET") or "change_this_secret_to_random"

# defaults
DEFAULT_DEVICES = [
    {"id": i, "name": f"קונטקטור {i}", "state": False, "schedule": None, "manual_override": False}
    for i in range(1, 6)
]

# files helpers
def get_user_data_file(username):
    return os.path.join(DATA_DIR, f"data_{username}.json")

def load_devices(username):
    path = get_user_data_file(username)
    if os.path.isfile(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[ERROR] load_devices({username}):", e)
    # create default for new user
    save_devices(username, DEFAULT_DEVICES)
    return json.loads(json.dumps(DEFAULT_DEVICES))

def save_devices(username, devices):
    try:
        with open(get_user_data_file(username), "w", encoding="utf-8") as f:
            json.dump(devices, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[ERROR] save_devices({username}):", e)

# users & settings
if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump({"admin": {"password": "1234", "role": "admin"}}, f, ensure_ascii=False, indent=2)

def load_users():
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_users(data):
    try:
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("[ERROR] save_users:", e)

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {"theme": "dark", "primaryColor": "#d4af37", "lang": "he", "poll": 1500}

def save_settings(data):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("[ERROR] save_settings:", e)

# sensors storage (global simple)
if not os.path.exists(SENSORS_FILE):
    with open(SENSORS_FILE, "w", encoding="utf-8") as f:
        json.dump({}, f, ensure_ascii=False, indent=2)

def load_sensors():
    try:
        with open(SENSORS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_sensors(data):
    try:
        with open(SENSORS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("[ERROR] save_sensors:", e)

# auth decorators
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper

def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            return "אין לך גישה לדף זה", 403
        return f(*args, **kwargs)
    return wrapper

# routes
@app.route("/")
@login_required
def index():
    username = session["username"]
    devices = load_devices(username)
    return render_template("index.html", devices=devices, username=username)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        users = load_users()
        if username in users and users[username]["password"] == password:
            session["username"] = username
            session["role"] = users[username].get("role", "user")
            return redirect(url_for("index"))
        return render_template("login.html", error="שם משתמש או סיסמה שגויים")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/admin")
@login_required
@admin_required
def admin_panel():
    users = load_users()
    return render_template("admin.html", users=users)

# admin API endpoints
@app.route("/admin/add_user", methods=["POST"])
@login_required
@admin_required
def add_user():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    role = request.form.get("role", "user")
    if not username or not password:
        return jsonify(success=False, message="יש להזין שם משתמש וסיסמה")
    users = load_users()
    if username in users:
        return jsonify(success=False, message="משתמש קיים כבר")
    users[username] = {"password": password, "role": role}
    save_users(users)
    save_devices(username, DEFAULT_DEVICES)
    return jsonify(success=True)

@app.route("/admin/delete_user", methods=["POST"])
@login_required
@admin_required
def delete_user():
    username = request.form.get("username", "")
    if username == "admin":
        return jsonify(success=False, message="אי אפשר למחוק את האדמין")
    users = load_users()
    if username in users:
        del users[username]
        save_users(users)
        user_file = get_user_data_file(username)
        if os.path.exists(user_file):
            os.remove(user_file)
        return jsonify(success=True)
    return jsonify(success=False, message="משתמש לא נמצא")

@app.route("/admin/change_password", methods=["POST"])
@login_required
@admin_required
def change_password():
    username = request.form.get("username", "").strip()
    new_pw = request.form.get("password", "")
    if not username or not new_pw:
        return jsonify(success=False, message="חסרים פרמטרים")
    users = load_users()
    if username in users:
        users[username]["password"] = new_pw
        save_users(users)
        return jsonify(success=True)
    return jsonify(success=False, message="משתמש לא נמצא")

@app.route("/admin/change_role", methods=["POST"])
@login_required
@admin_required
def change_role():
    username = request.form.get("username", "").strip()
    role = request.form.get("role", "user")
    users = load_users()
    if username in users:
        users[username]["role"] = role
        save_users(users)
        return jsonify(success=True)
    return jsonify(success=False, message="משתמש לא נמצא")

# device APIs
@app.route("/api/get_status")
@login_required
def get_status():
    username = session["username"]
    return jsonify(load_devices(username))

@app.route("/api/userinfo")
@login_required
def api_userinfo():
    return jsonify({"username": session.get("username"), "is_admin": session.get("role") == "admin"})

@app.route("/api/systems")
@login_required
@admin_required
def api_systems():
    users = load_users()
    return jsonify(list(users.keys()))

@app.route("/api/toggle", methods=["POST"])
@app.route("/api/toggle/<int:device_id>", methods=["POST"])
@login_required
def toggle(device_id=None):
    username = session["username"]
    data = request.get_json(silent=True) or {}
    if device_id is None:
        device_id = data.get("id")
    try:
        device_id = int(device_id)
    except Exception:
        return jsonify(success=False, message="invalid id"), 400
    devices = load_devices(username)
    for d in devices:
        if d["id"] == device_id:
            d["state"] = not d["state"]
            d["manual_override"] = True
            save_devices(username, devices)
            print(f"[MANUAL] user={username} device={device_id} -> state={d['state']}")
            return jsonify(success=True, id=device_id, state=d["state"])
    return jsonify(success=False, message="מכשיר לא נמצא")

@app.route("/api/rename/<int:device_id>", methods=["POST"])
@login_required
def rename_device(device_id):
    username = session["username"]
    data = request.get_json(silent=True) or {}
    new_name = data.get("name")
    if not new_name:
        return jsonify(success=False, message="No name provided"), 400
    devices = load_devices(username)
    for d in devices:
        if d["id"] == device_id:
            d["name"] = new_name
            save_devices(username, devices)
            return jsonify(success=True, id=device_id, name=new_name)
    return jsonify(success=False, message="מכשיר לא נמצא"), 404

@app.route("/api/add_device", methods=["POST"])
@login_required
def api_add_device():
    username = session["username"]
    data = request.get_json(silent=True) or {}
    name = data.get("name") or "קונטקטור חדש"
    devices = load_devices(username)
    max_id = max([d["id"] for d in devices], default=0)
    new_id = max_id + 1
    new_dev = {"id": new_id, "name": name, "state": False, "schedule": None, "manual_override": False}
    devices.append(new_dev)
    save_devices(username, devices)
    print(f"[DEVICE ADD] user={username} device={new_id} name={name}")
    return jsonify(success=True, device=new_dev)

@app.route("/api/schedule/<int:device_id>", methods=["POST"])
@login_required
def save_schedule(device_id):
    username = session["username"]
    data = request.get_json(silent=True)
    devices = load_devices(username)
    for d in devices:
        if d["id"] == device_id:
            d["schedule"] = data
            if data:
                d["manual_override"] = False
            save_devices(username, devices)
            print(f"[SCHEDULE SAVE] user={username} device={device_id} schedule={data}")
            return jsonify(success=True)
    return jsonify(success=False, message="מכשיר לא נמצא")

@app.route("/api/get_schedules", methods=["GET"])
@login_required
def get_schedules():
    username = session["username"]
    devices = load_devices(username)
    schedules = {d["id"]: d.get("schedule", {}) for d in devices}
    return jsonify(schedules)

@app.route("/api/settings", methods=["GET", "POST"])
def get_or_save_settings():
    if request.method == "GET":
        return jsonify(load_settings())
    data = request.get_json(silent=True) or {}
    save_settings(data)
    return jsonify({"status": "ok"})

@app.route("/api/cities")
@login_required
def api_cities():
    try:
        if os.path.exists(CITIES_FILE):
            with open(CITIES_FILE, "r", encoding="utf-8") as f:
                cities = json.load(f)
            return jsonify(cities)
    except Exception as e:
        print("[ERROR] api_cities:", e)
    return jsonify([])

# sensors
@app.route("/api/sensors", methods=["GET", "POST"])
@login_required
def api_sensors():
    if request.method == "GET":
        return jsonify(load_sensors())
    data = request.get_json(silent=True) or {}
    s = load_sensors()
    s.update(data)
    save_sensors(s)
    return jsonify({"status": "ok", "sensors": s})

# scheduler loop
use_astral = False
try:
    from astral import LocationInfo
    from astral.sun import sun
    use_astral = True
except Exception as e:
    print("[WARN] astral not available. smart schedules disabled until pip install astral")

def python_weekday_to_js_day(py_weekday):
    return (py_weekday + 1) % 7

def in_month_range(today_month, months):
    # months: list of 1-12 ints
    if not months:
        return True
    return today_month in months

def scheduler_loop():
    print("Scheduler started (checking schedules every 1s)")
    while True:
        now = datetime.now().astimezone()
        sensors = load_sensors()
        for fname in os.listdir(DATA_DIR):
            if not fname.startswith("data_") or not fname.endswith(".json"):
                continue
            username = fname[len("data_"):-5]
            devices = load_devices(username)
            changed = False
            for d in devices:
                sched = d.get("schedule")
                if not sched:
                    continue

                # respect manual override flag
                if d.get("manual_override"):
                    continue

                mode = sched.get("mode", "fixed")

                # check allowed days-of-week if provided
                days = sched.get("days", []) or []
                js_today = python_weekday_to_js_day(now.weekday())
                if days and (js_today not in days):
                    continue

                # check months constraint if provided (for monthly or others)
                months = sched.get("months", []) or []
                if months and not in_month_range(now.month, months):
                    continue

                try:
                    if mode == "fixed":
                        start = sched.get("start")
                        end = sched.get("end")
                        if not start or not end:
                            continue
                        s_h, s_m = map(int, start.split(":"))
                        e_h, e_m = map(int, end.split(":"))
                        start_dt = now.replace(hour=s_h, minute=s_m, second=0, microsecond=0)
                        end_dt = now.replace(hour=e_h, minute=e_m, second=0, microsecond=0)
                        # handle overnight ranges
                        if start_dt <= end_dt:
                            should_be_on = (start_dt <= now <= end_dt)
                        else:
                            should_be_on = not (end_dt < now < start_dt)
                        if d.get("state") != should_be_on:
                            d["state"] = bool(should_be_on)
                            changed = True
                            print(f"[SCHEDULE] user={username} device={d['id']} mode=fixed -> state={d['state']} (start={start} end={end})")

                    elif mode == "smart" and use_astral:
                        city_name = sched.get("city")
                        event_on = sched.get("event_on", "sunset")
                        event_off = sched.get("event_off", "sunrise")
                        on_offset = sched.get("on_offset_min", 0)
                        off_offset = sched.get("off_offset_min", 0)

                        # find coords
                        city_lat = None
                        city_lon = None
                        if os.path.exists(CITIES_FILE):
                            try:
                                with open(CITIES_FILE, "r", encoding="utf-8") as f:
                                    city_list = json.load(f)
                                for c in city_list:
                                    if c.get("name") == city_name:
                                        city_lat = c.get("lat")
                                        city_lon = c.get("lon")
                                        break
                            except Exception as e:
                                print("[WARN] reading cities.json failed:", e)
                        if city_lat is None or city_lon is None:
                            continue

                        try:
                            loc = LocationInfo(name=city_name, region="", timezone=str(now.tzinfo) if now.tzinfo else "UTC", latitude=city_lat, longitude=city_lon)
                            s = sun(loc.observer, date=now.date(), tzinfo=now.tzinfo or timezone.utc)
                            event_map = {
                                "sunrise": "sunrise",
                                "sunset": "sunset",
                                "dawn": "dawn",
                                "dusk": "dusk",
                                "noon": "noon",
                                "midnight": "midnight"
                            }
                            on_time = s.get(event_map.get(event_on, event_on))
                            off_time = s.get(event_map.get(event_off, event_off))
                            if on_time:
                                on_time = on_time + timedelta(minutes=int(on_offset or 0))
                            if off_time:
                                off_time = off_time + timedelta(minutes=int(off_offset or 0))
                            if not on_time or not off_time:
                                continue

                            if on_time <= off_time:
                                should_be_on = (on_time <= now <= off_time)
                            else:
                                should_be_on = not (off_time < now < on_time)

                            if d.get("state") != should_be_on:
                                d["state"] = bool(should_be_on)
                                changed = True
                                print(f"[SCHEDULE] user={username} device={d['id']} mode=smart -> state={d['state']} (on={on_time} off={off_time})")

                        except Exception as e:
                            print("[WARN] smart schedule compute failed:", e)
                            continue

                    elif mode == "advanced":
                        sensor = sched.get("sensor")
                        on_below = sched.get("on_below")
                        off_above = sched.get("off_above")
                        current = sensors.get(sensor) if sensor else None
                        # if no sensor data, skip
                        if current is None:
                            continue
                        should_be_on = d.get("state")
                        if on_below is not None and current <= on_below:
                            should_be_on = True
                        if off_above is not None and current >= off_above:
                            should_be_on = False
                        if d.get("state") != should_be_on:
                            d["state"] = bool(should_be_on)
                            changed = True
                            print(f"[SCHEDULE] user={username} device={d['id']} mode=advanced -> state={d['state']} (sensor={sensor} val={current})")

                    elif mode == "monthly":
                        # monthly schedule supports:
                        # - start_day (1-31), end_day (1-31)  OR specific_days: [1,5,15]
                        # - optional months: [1..12]
                        # - optional time-of-day start_time / end_time (HH:MM)
                        start_day = sched.get("start_day")      # int or None
                        end_day = sched.get("end_day")          # int or None
                        specific_days = sched.get("specific_days", [])  # list of ints
                        start_time = sched.get("start_time")    # "HH:MM" or None
                        end_time = sched.get("end_time")        # "HH:MM" or None

                        today_day = now.day
                        active_day = False
                        if specific_days:
                            if today_day in specific_days:
                                active_day = True
                        elif start_day and end_day:
                            # allow wrap-around: e.g., start 25 end 5 => covers end of month into start of month
                            if start_day <= end_day:
                                active_day = (start_day <= today_day <= end_day)
                            else:
                                active_day = not (end_day < today_day < start_day)
                        else:
                            # if no day constraints, assume every day of month
                            active_day = True

                        # check months already above

                        if not active_day:
                            continue

                        # if times provided, also check hours
                        if start_time and end_time:
                            s_h, s_m = map(int, start_time.split(":"))
                            e_h, e_m = map(int, end_time.split(":"))
                            start_dt = now.replace(hour=s_h, minute=s_m, second=0, microsecond=0)
                            end_dt = now.replace(hour=e_h, minute=e_m, second=0, microsecond=0)
                            if start_dt <= end_dt:
                                should_be_on = (start_dt <= now <= end_dt)
                            else:
                                should_be_on = not (end_dt < now < start_dt)
                        else:
                            should_be_on = True

                        if d.get("state") != should_be_on:
                            d["state"] = bool(should_be_on)
                            changed = True
                            print(f"[SCHEDULE] user={username} device={d['id']} mode=monthly -> state={d['state']} (day-check OK)")

                    else:
                        # unknown mode: skip
                        continue

                except Exception as e:
                    print("[ERROR] scheduler loop device check:", e)
                    continue

            if changed:
                save_devices(username, devices)
        # sleep 1 second
        time.sleep(1)
# ==============================
# 📦 פונקציות נוספות לניהול קונטקטורים
# ==============================

    """
    הוספת קונטקטור חדש עם פרטים מלאים (שם, פין, עיר, מצב ראשוני)
    מבלי לפגוע בקוד הקיים
    """
    username = session["username"]
    data = request.get_json(silent=True) or {}
    name = data.get("name", "קונטקטור חדש")
    pin = data.get("pin")
    city = data.get("city", "")
    state = bool(data.get("state", False))

    devices = load_devices(username)
    max_id = max([d["id"] for d in devices], default=0)
    new_id = max_id + 1
    new_dev = {
        "id": new_id,
        "name": name,
        "pin": pin,
        "city": city,
        "state": state,
        "schedule": None,
        "manual_override": False
    }
    devices.append(new_dev)
    save_devices(username, devices)
    print(f"[DEVICE ADD FULL] user={username} device={new_id} name={name}")
    return jsonify(success=True, device=new_dev)

    """
    מחיקת קונטקטור לפי ID
    מבלי לשנות את שאר הקוד
    """
    username = session["username"]
    devices = load_devices(username)
    found = False
    new_list = []
    for d in devices:
        if d["id"] == device_id:
            found = True
            print(f"[DEVICE DELETE] user={username} device={device_id} name={d['name']}")
            continue
        new_list.append(d)
    if not found:
        return jsonify(success=False, message="קונטקטור לא נמצא"), 404
    save_devices(username, new_list)
    return jsonify(success=True, deleted=device_id)


@app.route("/api/reset_manual/<int:device_id>", methods=["POST"])
@login_required
def reset_manual(device_id):
    """
    איפוס מצב 'שליטה ידנית' עבור קונטקטור מסוים
    """
    username = session["username"]
    devices = load_devices(username)
    for d in devices:
        if d["id"] == device_id:
            d["manual_override"] = False
            save_devices(username, devices)
            print(f"[RESET MANUAL] user={username} device={device_id}")
            return jsonify(success=True)
    return jsonify(success=False, message="קונטקטור לא נמצא"), 404

@app.route("/api/get_user_system/<username>")
@login_required
@admin_required
def get_user_system(username):
    try:
        filename = get_user_data_file(username)
        if not os.path.exists(filename):
            return jsonify([])

        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)

        return jsonify(data)
    except:
        return jsonify([])

@app.route("/api/add_contact/<username>", methods=["POST"])
@login_required
@admin_required
def add_contact(username):
    filename = get_user_data_file(username)

    # טען רשימת קונטקטורים קיימים
    if os.path.exists(filename):
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = []

    # קבלת הנתונים מהלקוח
    req = request.get_json()
    name = req.get("name")
    state = req.get("state", False)

    # יצירת ID חדש
    max_id = max([d.get("id", 0) for d in data], default=0)
    new_id = max_id + 1

    # יצירת אובייקט מלא תקין – ללא PIN
    new_dev = {
        "id": new_id,
        "name": name,
        "state": state,
        "schedule": None,
        "manual_override": False
    }

    # הוספה ושמירה
    data.append(new_dev)

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return jsonify(success=True, device=new_dev)

@app.route("/api/admin_delete_device/<username>/<int:device_id>", methods=["DELETE"])
@login_required
@admin_required
def admin_delete_device(username, device_id):

    # טען את המערכת הרצויה
    devices = load_devices(username)

    # מצא את הקונטקטור
    new_list = [d for d in devices if d.get("id") != device_id]

    if len(new_list) == len(devices):
        return jsonify(success=False, message="קונטקטור לא נמצא")

    # שמירה חזרה
    save_devices(username, new_list)

    return jsonify(success=True)

if __name__ == "__main__":
    threading.Thread(target=scheduler_loop, daemon=True).start()
    print("✅ Flask רץ על פורט 5000")
    app.run(debug=True, port=5000)
