#!/usr/bin/env python3
"""
FoodDash synthetic dataset generator (seed 2026).

Everything here is SYNTHETIC. No real person, restaurant or rider is used.
Step 1: build a clean "ground truth" set of customers, restaurants, riders and orders.
Step 2: copy it into RAW files and plant common data quality problems on purpose
        (duplicates, missing values, wrong types, mixed date formats, spelling variants,
        out of range numbers, broken references).
Step 3: write the raw JSON files and a manifest that lists how many problems were planted.

Run:  python3 generate_dataset.py data/raw
"""
import copy
import datetime as dt
import json
import os
import random
import sys

SEED = 2026
rnd = random.Random(SEED)
OUT = sys.argv[1] if len(sys.argv) > 1 else "data/raw"
os.makedirs(OUT, exist_ok=True)

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

CITIES = {
    "Delhi": [("Connaught Place", "110001"), ("Saket", "110017"), ("Lajpat Nagar", "110024"),
              ("Karol Bagh", "110005"), ("Dwarka", "110075"), ("Rohini", "110085")],
    "Gurugram": [("DLF Phase 3", "122002"), ("Sector 56", "122011"),
                 ("Golf Course Road", "122002"), ("Sohna Road", "122018")],
    "Noida": [("Sector 18", "201301"), ("Sector 62", "201309"),
              ("Sector 137", "201305"), ("Greater Noida West", "201306")],
}
CITY_LIST = ["Delhi", "Gurugram", "Noida"]
STATE_CODE = {"Delhi": "DL", "Gurugram": "HR", "Noida": "UP"}
RTO = {"Delhi": ["01", "02", "08", "09", "10"], "Gurugram": ["26", "51"], "Noida": ["16", "14"]}

FIRST = ["Aarav", "Vivaan", "Aditya", "Arjun", "Rohan", "Karan", "Rahul", "Amit", "Sandeep", "Vikas",
         "Priya", "Ananya", "Neha", "Pooja", "Sneha", "Kavya", "Riya", "Isha", "Meera", "Divya",
         "Rajesh", "Suresh", "Manish", "Nikhil", "Saurabh", "Shreya", "Tanvi", "Komal", "Ritu", "Harsh"]
LAST = ["Sharma", "Verma", "Gupta", "Singh", "Kumar", "Yadav", "Mishra", "Jha", "Chaudhary", "Agarwal",
        "Mehta", "Kapoor", "Malhotra", "Bansal", "Saxena", "Tiwari", "Pandey", "Joshi", "Khanna", "Arora"]

REST = [
    ("Spice Route", ["North Indian"]), ("Tandoor Tales", ["North Indian", "Biryani"]),
    ("Dosa Junction", ["South Indian"]), ("Wok This Way", ["Chinese"]),
    ("Pizza Piazza", ["Italian", "Fast Food"]), ("Biryani Bazaar", ["Biryani"]),
    ("Burger Barn", ["Fast Food"]), ("Sweet Tooth Studio", ["Desserts"]),
    ("Green Bowl Kitchen", ["Healthy"]), ("Delhi Darbar", ["North Indian", "Chinese"]),
    ("Madras Cafe", ["South Indian"]), ("Dragon Palace", ["Chinese"]),
    ("Little Italy Express", ["Italian"]), ("Nawabi Dum", ["Biryani", "North Indian"]),
    ("Snack Stop", ["Fast Food"]), ("Cake Walk", ["Desserts"]),
    ("Fresh Fork", ["Healthy", "Italian"]), ("Punjabi Dhaba", ["North Indian"]),
    ("Idli Express", ["South Indian", "Fast Food"]), ("Noodle Nation", ["Chinese", "Fast Food"]),
    ("Crust and Co", ["Italian"]), ("Hyderabad House", ["Biryani"]),
    ("Wrap It Up", ["Fast Food", "Healthy"]), ("Frozen Spoon", ["Desserts"]),
]
MENU = {
    "North Indian": [("Butter Chicken", 320), ("Paneer Tikka", 260), ("Dal Makhani", 220), ("Garlic Naan", 60),
                     ("Chicken Tikka", 300), ("Rajma Chawal", 180), ("Veg Thali", 250)],
    "South Indian": [("Masala Dosa", 140), ("Idli Sambar", 100), ("Medu Vada", 90), ("Uttapam", 150),
                     ("Filter Coffee", 60), ("Mysore Dosa", 160)],
    "Chinese": [("Veg Hakka Noodles", 180), ("Chilli Chicken", 280), ("Veg Manchurian", 200), ("Fried Rice", 190),
                ("Spring Rolls", 160), ("Chicken Momos", 170)],
    "Italian": [("Margherita Pizza", 350), ("Penne Alfredo", 330), ("Garlic Bread", 150), ("Pesto Pasta", 340),
                ("Farmhouse Pizza", 420)],
    "Biryani": [("Chicken Biryani", 300), ("Veg Biryani", 240), ("Mutton Biryani", 420), ("Raita", 50),
                ("Kebab Platter", 380)],
    "Fast Food": [("Veg Burger", 120), ("Chicken Burger", 170), ("French Fries", 100), ("Cheese Sandwich", 130),
                  ("Chicken Wrap", 180), ("Cold Coffee", 110)],
    "Desserts": [("Chocolate Brownie", 140), ("Gulab Jamun", 90), ("Ice Cream Sundae", 160), ("Cheesecake", 220),
                 ("Rasmalai", 130)],
    "Healthy": [("Quinoa Salad", 280), ("Grilled Chicken Bowl", 340), ("Smoothie Bowl", 260), ("Green Juice", 150),
                ("Paneer Wrap", 230)],
}
CANCEL_REASONS = ["Customer changed mind", "Restaurant closed", "Payment failed", "Rider not available"]

manifest = {}


def rdate(a, b):
    return a + dt.timedelta(days=rnd.randint(0, (b - a).days))


def fmt_date(d, style):
    if style == 0:
        return d.strftime("%Y-%m-%d")
    if style == 1:
        return d.strftime("%d/%m/%Y")
    return f"{d.day} {MON[d.month - 1]} {d.year}"


def fmt_dt(t, style):
    if style == 0:
        return t.strftime("%Y-%m-%dT%H:%M:%S")
    if style == 1:
        return t.strftime("%d/%m/%Y %H:%M")
    return f"{t.day} {MON[t.month - 1]} {t.year} {t.strftime('%H:%M')}"


def pick_style(weights=(0.6, 0.25, 0.15)):
    return rnd.choices([0, 1, 2], weights=weights)[0]


def title(s):
    return " ".join(w.capitalize() for w in s.split())


# ---------------------------------------------------------------- 1. clean ground truth
# customers
names = set()
customers = []
phones = set()
for i in range(1, 121):
    while True:
        nm = f"{rnd.choice(FIRST)} {rnd.choice(LAST)}"
        if nm not in names:
            names.add(nm)
            break
    while True:
        ph = str(rnd.choice([6, 7, 8, 9])) + "".join(str(rnd.randint(0, 9)) for _ in range(9))
        if ph not in phones:
            phones.add(ph)
            break
    city = rnd.choices(CITY_LIST, weights=[50, 25, 25])[0]
    area, pin = rnd.choice(CITIES[city])
    first = nm.split()[0].lower()
    last = nm.split()[1].lower()
    customers.append({
        "_id": f"C{i:03d}", "name": nm, "phone": ph,
        "email": f"{first}.{last}{rnd.randint(1, 99)}@example.com",
        "city": city, "address": {"area": area, "pincode": pin},
        "signup_date": rdate(dt.date(2024, 1, 1), dt.date(2026, 2, 20)),
        "is_premium": rnd.random() < 0.25,
    })

# restaurants
restaurants = []
for i, (nm, cuisines) in enumerate(REST):
    city = CITY_LIST[i % 3]
    area, _ = rnd.choice(CITIES[city])
    pool = []
    for c in cuisines:
        pool += MENU[c]
    chosen = rnd.sample(pool, min(6, len(pool)))
    menu = {it: int(round(p * rnd.choice([0.9, 1.0, 1.05, 1.1]) / 5.0) * 5) for it, p in chosen}
    restaurants.append({
        "_id": f"R{i + 1:02d}", "name": nm, "cuisines": cuisines, "city": city, "area": area,
        "rating_avg": round(rnd.uniform(3.4, 4.8), 1), "avg_prep_minutes": rnd.randint(10, 30),
        "is_active": i not in (6, 19), "opened_on": rdate(dt.date(2022, 1, 1), dt.date(2025, 12, 31)),
        "_menu": menu, "_pop": rnd.randint(1, 5),
    })

# riders
riders = []
statuses = ["Active"] * 26 + ["Inactive"] * 2 + ["On leave"] * 2
rnd.shuffle(statuses)
vtypes = ["Bike"] * 18 + ["Scooter"] * 8 + ["Bicycle"] * 4
rnd.shuffle(vtypes)
rphones = set(phones)
for i in range(1, 31):
    city = CITY_LIST[(i - 1) % 3]
    while True:
        ph = str(rnd.choice([6, 7, 8, 9])) + "".join(str(rnd.randint(0, 9)) for _ in range(9))
        if ph not in rphones:
            rphones.add(ph)
            break
    vt = vtypes[i - 1]
    num = None
    if vt != "Bicycle":
        num = f"{STATE_CODE[city]}{rnd.choice(RTO[city])}{rnd.choice('ABCDEFGHJKLMNPRSTUVWXYZ')}{rnd.choice('ABCDEFGHJKLMNPRSTUVWXYZ')}{rnd.randint(1000, 9999)}"
    riders.append({
        "_id": f"D{i:02d}", "name": f"{rnd.choice(FIRST)} {rnd.choice(LAST)}", "phone": ph, "city": city,
        "vehicle": {"type": vt, "number": num}, "joined_on": rdate(dt.date(2024, 6, 1), dt.date(2026, 2, 15)),
        "status": statuses[i - 1],
    })

# orders
HOUR_W = {11: 3, 12: 9, 13: 10, 14: 6, 15: 2, 16: 2, 17: 3, 18: 5, 19: 9, 20: 11, 21: 9, 22: 5, 23: 2}
cust_w = [8 if i < 15 else (2 if i < 108 else 0) for i in range(120)]
orders = []
cust_by_id = {c["_id"]: c for c in customers}
for _ in range(600):
    c = rnd.choices(customers, weights=cust_w)[0]
    rs = [r for r in restaurants if r["city"] == c["city"] and r["is_active"]]
    r = rnd.choices(rs, weights=[x["_pop"] for x in rs])[0]
    rd = [d for d in riders if d["city"] == c["city"] and d["status"] == "Active"]
    d = rnd.choice(rd)
    day = dt.date(2026, 3, 1) + dt.timedelta(days=rnd.randint(0, 91))
    hour = rnd.choices(list(HOUR_W), weights=list(HOUR_W.values()))[0]
    placed = dt.datetime(day.year, day.month, day.day, hour, rnd.randint(0, 59))
    dist = min(12.0, max(0.6, round(rnd.lognormvariate(1.1, 0.6), 1)))
    menu = r["_menu"]
    names_ = rnd.sample(list(menu), rnd.randint(1, min(4, len(menu))))
    items = [{"item_name": n, "qty": rnd.choices([1, 2, 3], weights=[60, 30, 10])[0], "unit_price": menu[n]}
             for n in names_]
    value = sum(i["qty"] * i["unit_price"] for i in items)
    fee = 0 if (c["is_premium"] and value >= 300) else int(15 + 5 * round(dist))
    method = rnd.choices(["UPI", "Card", "COD", "Wallet"], weights=[50, 20, 20, 10])[0]
    delivered = rnd.random() < 0.88
    o = {"customer_id": c["_id"], "restaurant_id": r["_id"], "placed_at": placed, "items": items,
         "order_value": value, "delivery_fee": fee, "distance_km": dist}
    if delivered:
        prep = r["avg_prep_minutes"] + rnd.randint(-3, 6)
        travel = 4 + dist * 3.2 + rnd.uniform(0, 8) + (6 if hour in (19, 20, 21) else 0)
        mins = max(15, min(85, int(round(prep + travel))))
        rating = None
        if rnd.random() < 0.7:
            rating = int(max(1, min(5, round(5 - max(0, mins - 32) / 10 + rnd.gauss(0, 0.7)))))
        o.update({"rider_id": d["_id"], "status": "Delivered", "payment": {"method": method, "status": "Paid"},
                  "delivered_at": placed + dt.timedelta(minutes=mins), "delivery_minutes": mins,
                  "rating": rating, "cancel_reason": None})
    else:
        reason = rnd.choice(CANCEL_REASONS)
        if reason == "Payment failed":
            pst = "Failed"
        elif method == "COD":
            pst = "Not charged"
        else:
            pst = "Refunded"
        o.update({"rider_id": None, "status": "Cancelled", "payment": {"method": method, "status": pst},
                  "delivered_at": None, "delivery_minutes": None, "rating": None, "cancel_reason": reason})
    orders.append(o)

orders.sort(key=lambda o: o["placed_at"])
for n, o in enumerate(orders):
    o["order_no"] = f"ORD-{10001 + n}"
manifest["clean_ground_truth"] = {"customers": len(customers), "restaurants": len(restaurants),
                                  "riders": len(riders), "orders": len(orders)}

# ---------------------------------------------------------------- 2. plant problems
used = set()


def take(n, cond=lambda o: True):
    cands = [i for i, o in enumerate(orders) if i not in used and cond(o)]
    got = rnd.sample(cands, n)
    used.update(got)
    return got


delivered_ = lambda o: o["status"] == "Delivered"
cancelled_ = lambda o: o["status"] == "Cancelled"
planted = {}

# 2a. duplicate people / restaurants / riders that real orders point at
dup_src = rnd.sample(range(15), 6)  # heavy customers
dup_customers = []
for k, si in enumerate(dup_src):
    src = copy.deepcopy(customers[si])
    src["_id"] = f"C{121 + k}"
    dup_customers.append(src)
    idx = take(2, lambda o, sid=customers[si]["_id"]: o["customer_id"] == sid and delivered_(o))
    for i in idx:
        orders[i]["customer_id"] = src["_id"]
planted["orders_pointing_to_duplicate_customers"] = 12

dup_rest_src = []  # first two restaurants that have enough delivered orders
for ri in range(len(restaurants)):
    rid = restaurants[ri]["_id"]
    if sum(1 for o in orders if o["restaurant_id"] == rid and delivered_(o)) >= 8 and len(dup_rest_src) < 2:
        dup_rest_src.append(ri)
dup_restaurants = []
for k, si in enumerate(dup_rest_src):
    src = copy.deepcopy(restaurants[si])
    src["_id"] = f"R{25 + k}"
    dup_restaurants.append(src)
    idx = take(3, lambda o, sid=restaurants[si]["_id"]: o["restaurant_id"] == sid and delivered_(o))
    for i in idx:
        orders[i]["restaurant_id"] = src["_id"]
planted["orders_pointing_to_duplicate_restaurants"] = 6

rider_src = None
for di, d in enumerate(riders):
    if d["status"] == "Active" and sum(1 for o in orders if o["rider_id"] == d["_id"]) >= 10:
        rider_src = di
        break
dup_rider = copy.deepcopy(riders[rider_src])
dup_rider["_id"] = "D31"
idx = take(3, lambda o: o["rider_id"] == riders[rider_src]["_id"])
for i in idx:
    orders[i]["rider_id"] = "D31"
planted["orders_pointing_to_duplicate_riders"] = 3

# 2b. logic problems on orders (disjoint sets)
swapped = take(6, delivered_)
for i in swapped:
    o = orders[i]
    o["placed_at"], o["delivered_at"] = o["delivered_at"], o["placed_at"]
wrong_mins = take(7, delivered_)
for i in wrong_mins:
    orders[i]["delivery_minutes"] += rnd.randint(8, 25)
bad_placed = take(4, delivered_)
for i in bad_placed:
    orders[i]["_bad_placed"] = True
rating_bad = take(4, lambda o: delivered_(o) and o["rating"] is not None)
for i, v in zip(rating_bad, [0, 6, 9, -1]):
    orders[i]["rating"] = v
missing_rider = take(5, delivered_)
for k, i in enumerate(missing_rider):
    if k < 3:
        orders[i].pop("rider_id")
    else:
        orders[i]["rider_id"] = ""
broken_c = take(4)
for i, v in zip(broken_c, ["C999", "C1000", "C998", "C997"]):
    orders[i]["customer_id"] = v
broken_r = take(3)
for i, v in zip(broken_r, ["R77", "R78", "R79"]):
    orders[i]["restaurant_id"] = v
broken_d = take(3, delivered_)
for i, v in zip(broken_d, ["D88", "D89", "D90"]):
    orders[i]["rider_id"] = v
cancel_with_time = take(3, cancelled_)
for i in cancel_with_time:
    orders[i]["delivered_at"] = orders[i]["placed_at"] + dt.timedelta(minutes=25)

# 2c. range / type / missing problems
dist_neg = take(4)
for i in dist_neg:
    orders[i]["distance_km"] = -orders[i]["distance_km"]
dist_huge = take(3, lambda o: o["distance_km"] >= 5.2)
for i in dist_huge:
    orders[i]["distance_km"] = round(orders[i]["distance_km"] * 10, 1)
dist_missing = take(6)
for k, i in enumerate(dist_missing):
    if k < 3:
        orders[i]["distance_km"] = None
    else:
        orders[i].pop("distance_km")
qty_neg = take(3, lambda o: True)
for i in qty_neg:
    orders[i]["items"][0]["qty"] = -orders[i]["items"][0]["qty"]
qty_zero = take(2, lambda o: len(o["items"]) < 4)
for i in qty_zero:
    orders[i]["items"].append({"item_name": "Extra Napkins", "qty": 0, "unit_price": 0})
val_str = take(10)
dist_str = take(8, lambda o: o.get("distance_km") is not None)
qty_str = take(6)
rider_ws = take(5, lambda o: o.get("rider_id") not in (None, ""))

# 2d. format variants (random, may overlap with anything above)
STATUS_V = {"Delivered": ["delivered", "DELIVERED", "Delivered "], "Cancelled": ["cancelled", "CANCELLED", "canceled", "Canceled"]}
PAY_V = {"UPI": ["upi", "Upi", "GPay", "PhonePe", "google pay"], "Card": ["card", "Credit Card", "debit card", "CARD"],
         "COD": ["cod", "Cash", "cash on delivery", "COD "], "Wallet": ["wallet", "Paytm", "WALLET"]}
status_var = rnd.sample(range(len(orders)), 40)
pay_var = rnd.sample(range(len(orders)), 45)
cid_var = take(12, lambda o: True)
ono_var = rnd.sample(range(len(orders)), 6)

raw_orders = []
date_styles_count = {0: 0, 1: 0, 2: 0}
for i, o in enumerate(orders):
    st = pick_style((0.5, 0.3, 0.2))
    date_styles_count[st] += 1
    r = {
        "order_no": o["order_no"] + (" " if i in ono_var else ""),
        "customer_id": o["customer_id"], "restaurant_id": o["restaurant_id"],
    }
    if "rider_id" in o:
        r["rider_id"] = o["rider_id"]
    if i in rider_ws:
        r["rider_id"] = " " + o["rider_id"].lower() + " " if rnd.random() < 0.5 else o["rider_id"] + " "
    if i in cid_var:
        r["customer_id"] = rnd.choice([o["customer_id"].lower(), " " + o["customer_id"], o["customer_id"] + " "])
    if o.get("_bad_placed"):
        r["placed_at"] = f"31/02/2026 {o['placed_at'].strftime('%H:%M')}"
    else:
        r["placed_at"] = fmt_dt(o["placed_at"], st)
    status = o["status"]
    r["status"] = rnd.choice(STATUS_V[status]) if i in status_var else status
    r["items"] = [dict(x) for x in o["items"]]
    r["order_value"] = o["order_value"]
    r["delivery_fee"] = o["delivery_fee"]
    if "distance_km" in o:
        r["distance_km"] = o["distance_km"]
    pm = o["payment"]["method"]
    r["payment"] = {"method": rnd.choice(PAY_V[pm]) if i in pay_var else pm, "status": o["payment"]["status"]}
    r["delivered_at"] = fmt_dt(o["delivered_at"], st) if o["delivered_at"] else None
    r["delivery_minutes"] = o["delivery_minutes"]
    r["rating"] = o["rating"]
    r["cancel_reason"] = o["cancel_reason"]
    if i in val_str:
        r["order_value"] = rnd.choice([f"{o['order_value']}", f"Rs {o['order_value']}.00", f"{o['order_value']}.00"])
    if i in dist_str and r.get("distance_km") is not None:
        r["distance_km"] = f"{r['distance_km']} km"
    if i in qty_str:
        r["items"][0]["qty"] = str(r["items"][0]["qty"])
    raw_orders.append(r)

# 2e. exact duplicate rows (copies of untouched orders)
dup_rows = take(15)
base_rows = list(raw_orders)  # snapshot, so the copies are taken from the right rows
for i in dup_rows:
    pos = rnd.randint(0, len(raw_orders))
    raw_orders.insert(pos, copy.deepcopy(base_rows[i]))

# ---- customers raw
c_variants = {"Delhi": ["delhi", "DELHI", "New Delhi", "Delhi ", " delhi"],
              "Gurugram": ["Gurgaon", "gurgaon", "gurugram", "GURUGRAM", "Gurugram "],
              "Noida": ["noida", "NOIDA", "Noida "]}
dup_orig_ids = {customers[i]["_id"] for i in dup_src}
cust_pool = [c for c in customers if c["_id"] not in dup_orig_ids]
bad_phone9 = [c["_id"] for c in rnd.sample(cust_pool, 2)]
phone_fmt = [c["_id"] for c in rnd.sample([c for c in cust_pool if c["_id"] not in bad_phone9], 8)]
city_var = {c["_id"] for c in rnd.sample(customers, 35)}
city_missing = [c["_id"] for c in rnd.sample([c for c in cust_pool if c["_id"] not in city_var], 4)]
email_absent = [c["_id"] for c in rnd.sample(cust_pool, 4)]
email_empty = [c["_id"] for c in rnd.sample([c for c in cust_pool if c["_id"] not in email_absent], 5)]
email_upper = {c["_id"] for c in rnd.sample([c for c in cust_pool if c["_id"] not in email_absent + email_empty], 5)}
prem_str = {c["_id"] for c in rnd.sample(customers, 8)}
sd_bad = [c["_id"] for c in rnd.sample(cust_pool, 2)]
sd_null = [c["_id"] for c in rnd.sample([c for c in cust_pool if c["_id"] not in sd_bad], 3)]
name_var = {c["_id"] for c in rnd.sample(cust_pool, 6)}


def fmt_phone(p):
    return rnd.choice([f"+91 {p[:5]} {p[5:]}", f"{p[:5]}-{p[5:]}", f"+91{p}", f"{p[:5]} {p[5:]}"])


raw_customers = []
for c in customers + dup_customers:
    cid = c["_id"]
    r = {"_id": cid, "name": c["name"], "phone": c["phone"], "email": c["email"], "city": c["city"],
         "address": dict(c["address"]), "signup_date": fmt_date(c["signup_date"], pick_style()),
         "is_premium": c["is_premium"]}
    if cid in {d["_id"] for d in dup_customers}:
        r["name"] = rnd.choice([c["name"].lower(), c["name"].upper(), "  " + c["name"] + " "])
        r["phone"] = fmt_phone(c["phone"])
        r["email"] = c["email"].upper() if rnd.random() < 0.5 else c["email"]
    if cid in name_var:
        r["name"] = rnd.choice([c["name"].lower(), c["name"].upper(), c["name"] + "  "])
    if cid in bad_phone9:
        r["phone"] = c["phone"][:9]
    if cid in phone_fmt:
        r["phone"] = fmt_phone(c["phone"])
    if cid in city_var or cid in {d["_id"] for d in dup_customers}:
        r["city"] = rnd.choice(c_variants[c["city"]])
    if cid in city_missing:
        r.pop("city")
    if cid in email_absent:
        r.pop("email")
    if cid in email_empty:
        r["email"] = ""
    if cid in email_upper:
        r["email"] = c["email"].upper()
    if cid in prem_str:
        r["is_premium"] = (("Yes" if rnd.random() < 0.5 else "Y") if c["is_premium"]
                           else ("No" if rnd.random() < 0.5 else "N"))
    if cid in sd_bad:
        r["signup_date"] = "31/02/2025"
    if cid in sd_null:
        r["signup_date"] = None
    raw_customers.append(r)

# ---- restaurants raw
CUIS_V = {"North Indian": ["north indian", "NORTH INDIAN", "North-Indian", "NorthIndian"],
          "South Indian": ["south indian", "SOUTH INDIAN", "South-Indian"],
          "Chinese": ["chinese", "CHINESE"], "Italian": ["italian", "ITALIAN"],
          "Biryani": ["biryani", "BIRYANI"], "Fast Food": ["fast food", "Fastfood", "Fast-food", "FAST FOOD"],
          "Desserts": ["desserts", "DESSERTS"], "Healthy": ["healthy", "HEALTHY"]}
r_city_var = {r["_id"] for r in rnd.sample(restaurants, 8)}
r_cuis_var = {r["_id"] for r in rnd.sample(restaurants, 10)}
r_cuis_str = {r["_id"] for r in rnd.sample([r for r in restaurants if len(r["cuisines"]) > 1], 4)}
r_rating_str = {r["_id"] for r in rnd.sample(restaurants, 4)}
r_rating_bad = dict(zip([r["_id"] for r in rnd.sample([x for x in restaurants if x["_id"] not in r_rating_str], 3)],
                        [45, 7.5, -1]))
r_rating_missing = [r["_id"] for r in rnd.sample([x for x in restaurants if x["_id"] not in r_rating_str and x["_id"] not in r_rating_bad], 3)]
r_prep_bad = dict(zip([r["_id"] for r in rnd.sample(restaurants, 2)], [0, -15]))
r_act_str = {r["_id"] for r in rnd.sample(restaurants, 5)}
r_name_ws = {r["_id"] for r in rnd.sample(restaurants, 3)}
dup_rest_ids = {d["_id"] for d in dup_restaurants}
raw_restaurants = []
for r in restaurants + dup_restaurants:
    rid = r["_id"]
    cu = list(r["cuisines"])
    if rid in r_cuis_var or rid in dup_rest_ids:
        cu = [rnd.choice(CUIS_V[x]) for x in cu]
    if rid in r_cuis_str:
        cu = ", ".join(cu)
    x = {"_id": rid, "name": r["name"], "cuisines": cu,
         "city": rnd.choice(c_variants[r["city"]]) if (rid in r_city_var or rid in dup_rest_ids) else r["city"],
         "area": r["area"], "rating_avg": r["rating_avg"], "avg_prep_minutes": r["avg_prep_minutes"],
         "is_active": r["is_active"], "opened_on": fmt_date(r["opened_on"], pick_style())}
    if rid in dup_rest_ids:
        x["name"] = rnd.choice([r["name"].lower(), r["name"].upper(), r["name"] + " "])
    if rid in r_name_ws:
        x["name"] = " " + r["name"] + " "
    if rid in r_rating_str:
        x["rating_avg"] = str(r["rating_avg"])
    if rid in r_rating_bad:
        x["rating_avg"] = r_rating_bad[rid]
    if rid in r_rating_missing:
        x.pop("rating_avg")
    if rid in r_prep_bad:
        x["avg_prep_minutes"] = r_prep_bad[rid]
    if rid in r_act_str:
        x["is_active"] = ("Y" if rnd.random() < 0.5 else "yes") if r["is_active"] else ("N" if rnd.random() < 0.5 else "no")
    raw_restaurants.append(x)

# ---- riders raw
VT_V = {"Bike": ["bike", "BIKE", "Bike ", "motorcycle", "Motorbike"], "Scooter": ["scooter", "Scooty", "scooty", "SCOOTER"],
        "Bicycle": ["bicycle", "Cycle", "cycle", "BICYCLE"]}
ST_V = {"Active": ["active", "ACTIVE", "Active "], "Inactive": ["inactive", "Inactive "],
        "On leave": ["on leave", "On Leave", "on_leave"]}
rd_vt_var = {d["_id"] for d in rnd.sample(riders, 12)}
rd_num_var = {d["_id"] for d in rnd.sample([x for x in riders if x["vehicle"]["number"]], 6)}
rd_st_var = {d["_id"] for d in rnd.sample(riders, 8)}
raw_riders = []
for d in riders + [dup_rider]:
    did = d["_id"]
    x = {"_id": did, "name": d["name"], "phone": d["phone"], "city": d["city"],
         "vehicle": {"type": d["vehicle"]["type"], "number": d["vehicle"]["number"]},
         "joined_on": fmt_date(d["joined_on"], pick_style()), "status": d["status"]}
    if did in rd_vt_var:
        x["vehicle"]["type"] = rnd.choice(VT_V[d["vehicle"]["type"]])
    if did in rd_num_var and d["vehicle"]["number"]:
        n = d["vehicle"]["number"]
        x["vehicle"]["number"] = rnd.choice([n.lower(), f"{n[:2]} {n[2:4]} {n[4:-4]} {n[-4:]}", f"{n[:4]}-{n[4:]}"])
    if did in rd_st_var:
        x["status"] = rnd.choice(ST_V[d["status"]])
    if did == "D31":
        x["name"] = d["name"].lower()
        x["phone"] = fmt_phone(d["phone"])
        x["vehicle"]["number"] = d["vehicle"]["number"].lower() if d["vehicle"]["number"] else None
    raw_riders.append(x)


def dump(name, data):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)


dump("customers_raw.json", raw_customers)
dump("restaurants_raw.json", raw_restaurants)
dump("riders_raw.json", raw_riders)
dump("orders_raw.json", raw_orders)

manifest["raw_counts"] = {"customers": len(raw_customers), "restaurants": len(raw_restaurants),
                          "riders": len(raw_riders), "orders": len(raw_orders)}
manifest["planted"] = {
    "customers": {"duplicate_people": 6, "city_variants_extra_to_dups": len([1 for c in customers if c["_id"] in city_var]),
                  "city_missing": len(city_missing), "phone_format_variants": len(phone_fmt) + 6,
                  "phone_9_digits": len(bad_phone9), "email_absent": len(email_absent), "email_empty": len(email_empty),
                  "email_upper": len(email_upper), "is_premium_as_string": len(prem_str),
                  "signup_date_impossible": len(sd_bad), "signup_date_null": len(sd_null)},
    "restaurants": {"duplicates": 2, "rating_avg_as_string": len(r_rating_str), "rating_avg_out_of_range": 3,
                    "rating_avg_missing": 3, "prep_minutes_invalid": 2, "cuisines_as_string": len(r_cuis_str),
                    "is_active_as_string": len(r_act_str)},
    "riders": {"duplicates": 1},
    "orders": {"duplicate_rows": 15, "swapped_timestamps": 6, "wrong_delivery_minutes": 7, "invalid_placed_at": 4,
               "rating_out_of_range": 4, "delivered_missing_rider": 5, "broken_customer_ref": 4,
               "broken_restaurant_ref": 3, "broken_rider_ref": 3, "cancelled_with_delivered_at": 3,
               "distance_negative": 4, "distance_huge": 3, "distance_missing": 6, "qty_negative": 3, "qty_zero_items": 2,
               "order_value_as_string": 10, "distance_as_string": 8, "qty_as_string": 6, "rider_id_whitespace_case": 5,
               "customer_id_whitespace_case": 12, "status_variants": 40, "payment_variants": 45, "order_no_trailing_space": 6,
               "date_style_counts": date_styles_count},
}
with open(os.path.join(OUT, "..", "generator_manifest.json"), "w") as f:
    json.dump(manifest, f, indent=1)
print(json.dumps(manifest["raw_counts"]))
