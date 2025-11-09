import streamlit as st
import requests
from functools import lru_cache
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

# =========================================
# PAGE SETTINGS
# =========================================
st.set_page_config(
    page_title="Infinity Cart",
    page_icon="🛍️",
    layout="wide"
)

# =========================================
# THEMES (Light & Dark)
# =========================================
THEMES = {
    "Light": {
        "bg": "#F7F8FA",
        "surface": "#FFFFFF",
        "text": "#000000",
        "muted": "#444444",
        "accent": "#4C7CF3"
    },
    "Dark": {
        "bg": "#0F1116",
        "surface": "#171A21",
        "text": "#EAEAEA",
        "muted": "#B5B9C4",
        "accent": "#8AB4FF"
    }
}

# =========================================
# SIDEBAR
# =========================================
with st.sidebar:
    st.markdown("## 🛍️ Infinity Cart")
    theme_name = st.radio("Theme", ["Light", "Dark"])
    page = st.radio("Navigation", ["Browse", "Cart", "Favourites"])

C = THEMES[theme_name]

# =========================================
# GLOBAL CSS (text always readable)
# =========================================
st.markdown(
    f"""
    <style>
        .stApp {{
            background-color: {C['bg']} !important;
            color: {C['text']} !important;
        }}

        h1, h2, h3, h4, h5, h6, p, span, div, label {{
            color: {C['text']} !important;
        }}

        input, select, textarea {{
            color: {C['text']} !important;
        }}

        .hero {{
            background: linear-gradient(135deg, rgba(76,124,243,0.18), rgba(248,36,121,0.10));
            padding: 22px 26px;
            border-radius: 20px;
            margin-bottom: 20px;
        }}

        .card {{
            background: {C['surface']};
            border-radius: 16px;
            padding: 14px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.12);
            margin-bottom: 20px;
        }}
    </style>
    """,
    unsafe_allow_html=True
)

# =========================================
# SESSION STATE
# =========================================
if "cart" not in st.session_state:
    st.session_state.cart = []

if "fav" not in st.session_state:
    st.session_state.fav = []

# =========================================
# LOAD PRODUCTS
# =========================================
@lru_cache(maxsize=1)
def load_products():
    res = requests.get("https://dummyjson.com/products?limit=200")
    return res.json()["products"]

products = load_products()

# Quick filter groups
QUICK = {
    "Fashion": ["mens-shirts", "tops", "womens-dresses", "womens-bags", "womens-shoes"],
    "Beauty": ["fragrances", "skin-care"],
    "Electronics": ["smartphones", "laptops", "tablets", "lighting"],
    "Footwear": ["mens-shoes", "womens-shoes"]
}

# =========================================
# PRICE SIMULATION
# =========================================
def store_prices(base):
    return {
        "Amazon": round(base * 1.02, 2),
        "Flipkart": round(base * 0.97, 2),
        "Snapdeal": round(base * 1.00, 2),
    }

def best_deal(prices):
    s = min(prices, key=prices.get)
    return s, prices[s]

def cheaper_alts(all_p, current, limit=2):
    cat = current["category"]
    price = current["price"]
    alts = [p for p in all_p if p["category"] == cat and p["id"] != current["id"] and p["price"] < price]
    return sorted(alts, key=lambda x: x["price"])[:limit]

# =========================================
# HEADER
# =========================================
st.markdown(
    f"""
    <div class="hero">
        <h1>Infinity Cart</h1>
        <p>Discover. Save. Shop. Repeat.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# =========================================
# PAGE: BROWSE
# =========================================
if page == "Browse":

    colA, colB, colC, colD = st.columns([2, 1.3, 1.3, 1])
    with colA:
        search = st.text_input("Search", placeholder="Try: men t shirts, bags, laptops, perfume...")
    with colB:
        category = st.selectbox("Category", ["All"] + sorted({p["category"] for p in products}))
    with colC:
        quick = st.selectbox("Quick Filters", ["None"] + list(QUICK.keys()))
    with colD:
        per_row = st.selectbox("Cards per row", [3, 4, 5], index=1)

    # Flexible search logic (✅ FIXED)
    def match(p):
        text_ok = True

        if search:
            words = search.lower().replace("-", " ").split()
            title = p["title"].lower()
            brand = (p.get("brand", "") or "").lower()
            desc = p.get("description", "").lower()

            text_ok = any(w in title or w in brand or w in desc for w in words)

        cat_ok = category == "All" or p["category"] == category
        quick_ok = True if quick == "None" else p["category"] in QUICK[quick]

        return text_ok and cat_ok and quick_ok

    filtered = [p for p in products if match(p)]

    st.write(f"**Results: {len(filtered)} item(s)**")
    if not filtered:
        st.info("No items found. Try a simpler search (e.g., 'shirt' instead of 'men t shirts').")

    # GRID
    cols = st.columns(per_row)

    for idx, item in enumerate(filtered):
        with cols[idx % per_row]:
            st.markdown('<div class="card">', unsafe_allow_html=True)

            st.image(item["thumbnail"], use_column_width=True)
            st.markdown(f"### {item['title']}")
            st.write(f"**₹ {item['price']}**")

            # Prices
            prices = store_prices(item["price"])
            best_store, best_price = best_deal(prices)
            worst_price = max(prices.values())
            saving = worst_price - best_price

            st.success(f"Buy on **{best_store}** and save **₹{saving:.2f}**")

            st.write("**Store Prices:**")
            for s, pr in prices.items():
                st.write(f"- {s}: ₹{pr}")

            # Alternatives
            alts = cheaper_alts(products, item)
            if alts:
                st.write("**Cheaper alternatives:**")
                for a in alts:
                    st.write(f"- {a['title']} — ₹{a['price']}")

            # Buttons
            c1, c2 = st.columns(2)
            with c1:
                if st.button("🛒 Add", key=f"a{item['id']}"):
                    st.session_state.cart.append(item)
            with c2:
                if st.button("⭐ Fav", key=f"f{item['id']}"):
                    st.session_state.fav.append(item)

            st.markdown('</div>', unsafe_allow_html=True)

# =========================================
# PAGE: CART
# =========================================
elif page == "Cart":
    st.markdown("## 🛒 Your Cart")

    if not st.session_state.cart:
        st.info("Your cart is empty.")
    else:
        total = 0
        for it in st.session_state.cart:
            st.markdown(
                f"""
                <div class="card">
                    <strong>{it['title']}</strong><br>
                    ₹ {it['price']}
                </div>
                """,
                unsafe_allow_html=True
            )
            total += it["price"]

        st.markdown(f"### ✅ Total: ₹ {total}")

# =========================================
# PAGE: FAVOURITES
# =========================================
elif page == "Favourites":
    st.markdown("## ⭐ Your Favourites")

    if not st.session_state.fav:
        st.info("No favourites yet.")
    else:
        for it in st.session_state.fav:
            st.markdown(
                f"""
                <div class="card">
                    <strong>{it['title']}</strong><br>
                    ₹ {it['price']}
                </div>
                """,
                unsafe_allow_html=True
            )
