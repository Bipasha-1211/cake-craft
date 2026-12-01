import streamlit as st
from datetime import date
from database import (
    init_db, get_cakes, get_cake, create_order, get_user_orders,
    get_all_orders, update_order_status, save_contact_message,
    get_dashboard_stats
)
from auth import register_user, authenticate_user, logout_user, is_admin, ensure_default_admin

st.set_page_config(page_title="Sweet Craft", page_icon="🎂", layout="wide")
init_db()
ensure_default_admin()

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');
.stApp{background:#fffaf5;color:#302520}
.block-container{max-width:1180px;padding-top:1.2rem;padding-bottom:3rem}
h1,h2,h3{font-family:'Playfair Display',serif!important;color:#302520}
p,label,div{font-family:'DM Sans',sans-serif}
.hero{background:#f5e5df;padding:2.2rem 2.4rem;border-radius:18px}
.eyebrow{color:#d88982;font-size:.72rem;font-weight:700;letter-spacing:.2em}
.hero-title{font-family:'Playfair Display',serif;font-size:clamp(2.6rem,6vw,5rem);line-height:1.04}
.hero-title em{color:#d88982}
div.stButton>button,div.stFormSubmitButton>button{background:#302520;color:white;border:0;border-radius:4px}
div.stButton>button:hover,div.stFormSubmitButton>button:hover{background:#59664f;color:white;border:0}
.price{color:#d88982;font-weight:700}
div[data-testid="stMetric"]{background:white;border:1px solid #eadfd7;padding:14px;border-radius:12px}
.small-muted{color:#7f716b;font-size:.9rem}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

def init_session():
    defaults = {"user": None, "page": "Home", "flash": ""}
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session()

def header():
    a, b = st.columns([2, 4])
    with a:
        st.markdown("## ✿ sweet **craft**")
        st.caption("BAKERY & CAKE STUDIO")
    with b:
        if st.session_state.user:
            u = st.session_state.user
            st.markdown(f"<div style='text-align:right;padding-top:12px'>Hello, <b>{u['name']}</b> · {u['role'].title()}</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='text-align:right;padding-top:12px'>Handcrafted cakes · Made with love</div>", unsafe_allow_html=True)
    st.markdown("<div style='background:#e8c1b9;text-align:center;padding:9px;border-radius:8px;font-size:12px'>A little sweetness goes a long way ✿ Free local delivery on orders over €60</div>", unsafe_allow_html=True)

def show_auth():
    st.markdown('<p class="eyebrow">YOUR SWEET CRAFT ACCOUNT</p>', unsafe_allow_html=True)
    st.title("Welcome to Sweet Craft")
    login_tab, register_tab = st.tabs(["Log in", "Create account"])
    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email address", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Log in", use_container_width=True)
        if submitted:
            user = authenticate_user(email, password)
            if user:
                st.session_state.user = user
                st.session_state.flash = f"Welcome back, {user['name']}!"
                st.rerun()
            else:
                st.error("Email or password is incorrect.")
    with register_tab:
        with st.form("register_form"):
            name = st.text_input("Full name", key="register_name")
            email = st.text_input("Email address", key="register_email")
            password = st.text_input("Password (at least 8 characters)", type="password", key="register_password")
            confirm = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create account", use_container_width=True)
        if submitted:
            if password != confirm:
                st.error("The passwords do not match.")
            else:
                ok, message = register_user(name, email, password)
                if ok:
                    st.success(message + " You can now log in.")
                else:
                    st.error(message)
    st.info("Create an account to submit cake orders and view your order history.")

def cake_catalog():
    st.markdown('<p class="eyebrow">FRESH FROM OUR KITCHEN</p>', unsafe_allow_html=True)
    st.title("Our cakes")
    categories = ["All cakes", "Celebration", "Classics", "Mini Treats"]
    category = st.radio("Filter", categories, horizontal=True, label_visibility="collapsed")
    cakes = get_cakes()
    if category != "All cakes":
        cakes = [c for c in cakes if c["category"] == category]
    for start in range(0, len(cakes), 3):
        cols = st.columns(3)
        for col, cake in zip(cols, cakes[start:start+3]):
            with col:
                with st.container(border=True):
                    st.image(cake["image"], use_container_width=True)
                    st.subheader(cake["name"])
                    st.caption(cake["description"])
                    st.markdown(f"<span class='price'>€{cake['price']:.2f}</span>", unsafe_allow_html=True)
                    if st.button("Order this cake", key=f"cake_{cake['id']}", use_container_width=True):
                        st.session_state.selected_cake = cake["id"]
                        st.session_state.page = "Place an order"
                        st.rerun()

def order_form():
    st.markdown('<p class="eyebrow">DREAM IT, WE’LL BAKE IT</p>', unsafe_allow_html=True)
    st.title("Place a cake order")
    if not st.session_state.user:
        st.warning("Please log in or create an account before placing an order.")
        show_auth()
        return
    cakes = get_cakes()
    cake_names = [c["name"] for c in cakes]
    selected_id = st.session_state.get("selected_cake")
    selected_name = next((c["name"] for c in cakes if c["id"] == selected_id), cake_names[0])
    with st.form("place_order_form"):
        cake_name = st.selectbox("Choose a cake", cake_names, index=cake_names.index(selected_name))
        qty = st.number_input("Quantity", min_value=1, max_value=20, value=1)
        needed = st.date_input("Date needed", min_value=date.today())
        occasion = st.text_input("Occasion (birthday, wedding, etc.)")
        notes = st.text_area("Customisation / additional notes")
        submitted = st.form_submit_button("Submit order request", use_container_width=True)
    if submitted:
        cake = next(c for c in cakes if c["name"] == cake_name)
        order_id = create_order(st.session_state.user["id"], cake["id"], qty, str(needed), occasion, notes)
        st.success(f"Order request #{order_id} saved. We will contact you to confirm details.")

def my_orders():
    st.title("My orders")
    if not st.session_state.user:
        st.warning("Log in to see your orders.")
        show_auth()
        return
    orders = get_user_orders(st.session_state.user["id"])
    if not orders:
        st.info("You haven't placed an order yet.")
    else:
        for order in orders:
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 1, 1])
                c1.markdown(f"**Order #{order['id']} · {order['cake_name']}**")
                c1.caption(f"Needed: {order['needed_date']} · Quantity: {order['quantity']}")
                c2.write(f"€{order['total']:.2f}")
                c3.info(order["status"])

def contact_page():
    st.markdown('<p class="eyebrow">WE’D LOVE TO HEAR FROM YOU</p>', unsafe_allow_html=True)
    st.title("Contact us")
    user = st.session_state.user
    with st.form("contact_form"):
        name = st.text_input("Your name", value=user["name"] if user else "")
        email = st.text_input("Email address", value=user["email"] if user else "")
        message = st.text_area("Your message")
        submitted = st.form_submit_button("Send message")
    if submitted:
        if name.strip() and email.strip() and message.strip():
            save_contact_message(name, email, message)
            st.success("Thank you! Your message has been saved.")
        else:
            st.error("Please complete all fields.")

def admin_page():
    if not is_admin(st.session_state.user):
        st.error("Administrator access is required.")
        return
    st.title("Admin dashboard")
    stats = get_dashboard_stats()
    a,b,c = st.columns(3)
    a.metric("Registered users", stats["users"])
    b.metric("Orders", stats["orders"])
    c.metric("Contact messages", stats["messages"])
    st.subheader("All cake orders")
    orders = get_all_orders()
    if orders:
        for order in orders:
            with st.container(border=True):
                a,b,c = st.columns([3,2,2])
                a.markdown(f"**#{order['id']} · {order['cake_name']}**")
                a.caption(f"{order['customer_name']} · {order['email']}")
                b.write(f"{order['quantity']} × €{order['unit_price']:.2f} = €{order['total']:.2f}")
                new_status = c.selectbox("Status", ["Pending", "Confirmed", "Preparing", "Completed", "Cancelled"],
                                         index=["Pending", "Confirmed", "Preparing", "Completed", "Cancelled"].index(order["status"]),
                                         key=f"status_{order['id']}")
                if new_status != order["status"] and c.button("Update", key=f"update_{order['id']}"):
                    update_order_status(order["id"], new_status)
                    st.rerun()
    else:
        st.info("No orders yet.")
    st.subheader("Contact messages")
    from database import get_contact_messages
    for msg in get_contact_messages():
        with st.expander(f"{msg['name']} · {msg['email']} · {msg['created_at']}"):
            st.write(msg["message"])

header()
if st.session_state.flash:
    st.success(st.session_state.flash)
    st.session_state.flash = ""

nav_items = ["Home", "Our cakes", "Place an order", "My orders", "Contact"]
if st.session_state.user and is_admin(st.session_state.user):
    nav_items.append("Admin")
if not st.session_state.user:
    nav_items.append("Login / Register")
nav = st.radio("Main menu", nav_items, horizontal=True, label_visibility="collapsed")
st.divider()

if nav == "Home":
    left, right = st.columns([1.05, .95], gap="large")
    with left:
        st.markdown('<div class="hero">', unsafe_allow_html=True)
        st.markdown('<div class="eyebrow">MADE FRESH. MADE WITH LOVE.</div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-title">Every day<br>deserves a <em>little cake.</em></div>', unsafe_allow_html=True)
        st.write("Thoughtful bakes, joyful colours and the kind of cake that makes everyone gather around the table.")
        st.markdown("★★★★★  Loved locally, baked daily")
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.image("https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=1200&q=85", use_container_width=True)
    st.write("")
    st.subheader("Customer favourites")
    cols = st.columns(3)
    for col, cake in zip(cols, get_cakes()[:3]):
        with col:
            st.image(cake["image"], use_container_width=True)
            st.markdown(f"**{cake['name']}** · €{cake['price']:.2f}")
    st.info("Good cake brings good people together. Every cake is prepared with care and finished by hand.")
elif nav == "Our cakes":
    cake_catalog()
elif nav == "Place an order":
    order_form()
elif nav == "My orders":
    my_orders()
elif nav == "Contact":
    contact_page()
elif nav == "Login / Register":
    show_auth()
elif nav == "Admin":
    admin_page()

if st.session_state.user:
    with st.sidebar:
        st.markdown(f"### Signed in as {st.session_state.user['name']}")
        st.caption(st.session_state.user["email"])
        if st.button("Log out", use_container_width=True):
            logout_user()
            st.rerun()

st.divider()
st.caption("© 2026 Sweet Craft · Demo bakery application. Order requests are saved locally in SQLite.")
