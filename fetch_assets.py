import urllib.request, re, html, pathlib, json

FILES = {
    "burger": "Hamburger (black bg).jpg",
    "cheese": "In-N-Out Burger cheeseburger and fries.jpg",
    "shawarma": "Chicken Shawarma (2215717857).jpg",
    "shawarma2": "CHICKEN SHAWARMA.jpg",
    "hotdog": "Hot Dog (5076302395).jpg",
    "burger2": "The Giant hamburger, fries and soda - Quick.jpg",
    "burger3": "In-N-Out Burger cheeseburgers, Animal Style fries and standard fries.jpg",
    "burger4": "DSC 7297 A juicy cheeseburger stacked with lettuce tomato and melted cheese served with a side of crinkle-cut fries on a wooden board at a busy restaurant.jpg",
    "fries": "French Fries.JPG",
    "pasta": "Spaghetti Carbonara with Japanese Raw Egg.jpg",
    "pasta2": "Spaghetti carbonara - Trishhhh.jpg",
    "coffee": "Cappuccino big.jpg",
    "coffee2": "Cappuccino (36491866).jpeg",
    "nuggets": "Chicken nuggets on a plate.jpg",
    "wings": "Chicken wings in a tray.jpg",
    "sandwich": "Chicken Sandwich.jpg",
    "tenders": "Chicken tenders.jpg",
    "rings": "Onion Rings.jpg",
    "rings2": "Onion rings.jpg",
    "prep": "Liat Portal for Foodie Disorder - Homemade Mini Burger Patties Preparation.jpg",
    "wok": "Chicken Chow Mein.JPG",
    "wok2": "Chicken Chow Mein (2411270286).jpg",
    "shrimp": "Shrimp Pasta.jpg",
    "cheesesticks": "Mozzarella sticks.jpg",
    "chickenfries": "Chicken and fries.jpg",
}
dest = pathlib.Path("assets/food")
dest.mkdir(parents=True, exist_ok=True)
credit_file = pathlib.Path("assets/credits.json")
credits = json.loads(credit_file.read_text(encoding="utf-8")) if credit_file.exists() else {}
for key, name in FILES.items():
    url = "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(name.replace(" ", "_"))
    if (dest / (key + ".jpg")).exists() and key in credits:
        continue
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "FoodstationWebsite/1.0"})
        page = urllib.request.urlopen(req, timeout=30).read().decode()
        match = re.search(r'<meta property="og:image" content="([^"]+)', page)
        if not match:
            match = re.search(r'class="fullImageLink"[^>]*>\s*<a href="([^"]+)', page)
        if not match: raise ValueError("No image URL")
        image_url = html.unescape(match.group(1))
        data = urllib.request.urlopen(urllib.request.Request(image_url, headers={"User-Agent":"FoodstationWebsite/1.0"}), timeout=40).read()
        (dest / (key + ".jpg")).write_bytes(data)
        credits[key] = {"title": name, "source": url}
        print(key, len(data), flush=True)
    except Exception as e:
        print(key, str(e), flush=True)
pathlib.Path("assets/credits.json").write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")
