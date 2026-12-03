from datetime import date
from html import escape

import streamlit as st

from auth import authenticate_user, ensure_default_admin, is_admin, logout_user, register_user
from database import (
    create_orders,
    get_all_orders,
    get_cakes,
    get_contact_messages,
    get_dashboard_stats,
    get_user_orders,
    init_db,
    save_contact_message,
    update_order_status,
)

st.set_page_config(
    page_title="Sweet Craft | Bakery & Cake Studio",
    page_icon="🎂",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()
ensure_default_admin()

STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');
:root { --ink:#302520; --rose:#d88982; --cream:#fffaf5; --sage:#59664f; }
.stApp { background:var(--cream); color:var(--ink); }
.block-container { max-width:1220px; padding-top:1.35rem; padding-bottom:3rem; }
h1,h2,h3 { font-family:'Playfair Display',serif !important; color:var(--ink); }
p, label, [data-testid="stMarkdownContainer"] { font-family:'DM Sans',sans-serif; }
div.stButton > button, div.stFormSubmitButton > button {
    background:var(--ink); color:white; border:1px solid var(--ink);
    border-radius:8px; min-height:2.55rem; font-weight:600;
}
div.stButton > button:hover, div.stFormSubmitButton > button:hover {
    background:var(--sage); color:white; border-color:var(--sage);
}
div.stButton > button:focus, div.stFormSubmitButton > button:focus {
    box-shadow:0 0 0 .15rem #d8898270;
}
.top-brand { font-family:'Playfair Display',serif; font-size:2rem; font-weight:700; color:var(--ink); }
.eyebrow { color:var(--rose); font-size:.75rem; font-weight:700; letter-spacing:.18em; }
.hero {
    background:linear-gradient(120deg,#f6e5df 0%,#fdf1e8 100%);
    border:1px solid #efd8d0; border-radius:22px; padding:2.5rem;
}
.hero-title { font-family:'Playfair Display',serif; font-size:clamp(2.7rem,6vw,5.1rem); line-height:1.04; color:var(--ink); }
.hero-title span { color:var(--rose); font-style:italic; }
.hero-note { color:#6f5f58; font-size:1.05rem; max-width:36rem; }
.cake-art {
    height:142px; display:flex; align-items:center; justify-content:center;
    border-radius:14px; font-size:5rem; margin-bottom:.8rem;
    background:linear-gradient(135deg,#f9e1dc,#f8eee2);
}
.cake-price { color:#bd706b; font-size:1.18rem; font-weight:700; }
.soft-panel { padding:1rem 1.15rem; border:1px solid #eadfd7; border-radius:14px; background:#fff; }
div[data-testid="stMetric"] { background:white; border:1px solid #eadfd7; padding:14px; border-radius:12px; }
footer { visibility:hidden; }
</style>
"""
st.markdown(STYLE, unsafe_allow_html=True)

def init_state():
    defaults = {
        "user": None,
        "nav_page": "Home",
        "selected_cake_id": None,
        "cart": {},
        "flash_message": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_state()

def go_to(page: str):
    st.session_state.nav_page = page

def add_to_cart(cake_id: int):
    cart = dict(st.session_state.get("cart", {}))
    cart[cake_id] = int(cart.get(cake_id, 0)) + 1
    st.session_state.cart = cart
    st.session_state.flash_message = "Cake added to your cart."

def choose_cake(cake_id: int):
    st.session_state.selected_cake_id = cake_id
    st.session_state.nav_page = "Cake details"

def start_order(cake_id: int):
    st.session_state.selected_cake_id = cake_id
    st.session_state.nav_page = "Place an order"

def cake_emoji(category: str) -> str:
    return {
        "Celebration": "🎂",
        "Classics": "🍰",
        "Mini Treats": "🧁",
        "Wedding": "💍",
    }.get(category, "🍰")

def money(amount: float) -> str:
    return f"€{amount:,.2f}"

def render_header():
    left, right = st.columns([2, 3])
    with left:
        st.markdown('<div class="top-brand">✿ sweet craft</div>', unsafe_allow_html=True)
        st.caption("BAKERY & CAKE STUDIO")
    with right:
        if st.session_state.user:
            u = st.session_state.user
            st.markdown(
                f"<div style='text-align:right;padding-top:12px'>Hello, <b>{escape(u['name'])}</b> · {escape(u['role'].title())}</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                "<div style='text-align:right;padding-top:16px'>Handcrafted cakes · Made with love</div>",
                unsafe_allow_html=True,
            )
    st.markdown(
        "<div style='background:#f1d8d1;text-align:center;padding:10px;border-radius:9px;font-size:13px'>"
        "A little sweetness goes a long way ✿ Freshly prepared for your special moments"
        "</div>",
        unsafe_allow_html=True,
    )

def render_cake_card(cake):
    with st.container(border=True):
        st.markdown(
            f"<div class='cake-art'>{cake_emoji(cake['category'])}</div>",
            unsafe_allow_html=True,
        )
        st.subheader(cake["name"])
        st.caption(cake["description"])
        st.markdown(f"<div class='cake-price'>{money(cake['price'])}</div>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        c1.button(
            "View details",
            key=f"details_{cake['id']}",
            use_container_width=True,
            on_click=choose_cake,
            args=(cake["id"],),
        )
        c2.button(
            "Add to cart",
            key=f"add_{cake['id']}",
            use_container_width=True,
            on_click=add_to_cart,
            args=(cake["id"],),
        )
        st.button(
            "Order now",
            key=f"order_{cake['id']}",
            use_container_width=True,
            on_click=start_order,
            args=(cake["id"],),
        )

def home_page():
    left, right = st.columns([1.1, 0.9], gap="large")
    with left:
        st.markdown('<div class="hero">', unsafe_allow_html=True)
        st.markdown('<div class="eyebrow">MADE FRESH. MADE WITH LOVE.</div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-title">Every day deserves a <span>little cake.</span></div>', unsafe_allow_html=True)
        st.markdown(
            '<p class="hero-note">Thoughtful bakes, joyful colours, and cakes made to bring everyone together. '
            'Choose a favourite and let us make your moment sweeter.</p>',
            unsafe_allow_html=True,
        )
        st.markdown("★★★★★  Baked with care, finished by hand")
        st.button("Explore our cakes", on_click=go_to, args=("Our cakes",), key="home_explore")
        st.markdown("</div>", unsafe_allow_html=True)
    with right:
        st.markdown(
            "<div style='height:390px;border-radius:22px;background:linear-gradient(145deg,#f5d6cd,#f8ead8);"
            "display:flex;align-items:center;justify-content:center;font-size:11rem'>🎂</div>",
            unsafe_allow_html=True,
        )
    st.write("")
    st.subheader("Customer favourites")
    cakes = get_cakes()[:3]
    if not cakes:
        st.info("Our cake menu is being prepared. Please check back soon.")
    else:
        cols = st.columns(3)
        for col, cake in zip(cols, cakes):
            with col:
                with st.container(border=True):
                    st.markdown(
                        f"<div class='cake-art'>{cake_emoji(cake['category'])}</div>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(f"**{cake['name']}**")
                    st.markdown(f"<span class='cake-price'>{money(cake['price'])}</span>", unsafe_allow_html=True)
                    st.button(
                        "See this cake",
                        key=f"fav_{cake['id']}",
                        use_container_width=True,
                        on_click=choose_cake,
                        args=(cake["id"],),
                    )

def catalogue_page():
    st.markdown('<p class="eyebrow">FRESH FROM OUR KITCHEN</p>', unsafe_allow_html=True)
    st.title("Our cakes")
    all_cakes = get_cakes()
    if not all_cakes:
        st.info("No cakes are available right now.")
        return
    categories = ["All cakes"] + sorted({cake["category"] for cake in all_cakes})
    category = st.radio("Filter cakes", categories, horizontal=True, label_visibility="collapsed")
    query = st.text_input("Search cakes", placeholder="Search by cake name...")
    shown = all_cakes
    if category != "All cakes":
        shown = [cake for cake in shown if cake["category"] == category]
    if query.strip():
        shown = [cake for cake in shown if query.casefold() in cake["name"].casefold()]
    if not shown:
        st.warning("No cakes match that search. Try another name or category.")
        return
    for start in range(0, len(shown), 3):
        cols = st.columns(3)
        for col, cake in zip(cols, shown[start:start + 3]):
            with col:
                render_cake_card(cake)

def cake_details_page():
    cake_id = st.session_state.get("selected_cake_id")
    cake = next((item for item in get_cakes() if item["id"] == cake_id), None)
    if cake is None:
        st.info("Choose a cake from Our cakes to view its details.")
        st.button("Browse cakes", on_click=go_to, args=("Our cakes",))
        return
    st.markdown('<p class="eyebrow">A LITTLE SOMETHING SPECIAL</p>', unsafe_allow_html=True)
    st.title(cake["name"])
    left, right = st.columns([1, 1.2], gap="large")
    with left:
        st.markdown(
            f"<div class='cake-art' style='height:300px;font-size:9rem'>{cake_emoji(cake['category'])}</div>",
            unsafe_allow_html=True,
        )
    with right:
        st.subheader(money(cake["price"]))
        st.write(cake["description"])
        st.write(f"**Category:** {cake['category']}")
        st.caption("Please tell us about any allergies or dietary requirements in the order notes.")
        a, b = st.columns(2)
        a.button(
            "Add to cart",
            key=f"detail_add_{cake['id']}",
            use_container_width=True,
            on_click=add_to_cart,
            args=(cake["id"],),
        )
        b.button(
            "Order this cake",
            key=f"detail_order_{cake['id']}",
            use_container_width=True,
            on_click=start_order,
            args=(cake["id"],),
        )
    st.button("← Back to all cakes", on_click=go_to, args=("Our cakes",))

def cart_page():
    st.markdown('<p class="eyebrow">YOUR SWEET SELECTION</p>', unsafe_allow_html=True)
    st.title("Shopping cart")
    cart = dict(st.session_state.get("cart", {}))
    cakes = {cake["id"]: cake for cake in get_cakes()}
    cart = {cake_id: qty for cake_id, qty in cart.items() if cake_id in cakes and qty > 0}
    st.session_state.cart = cart
    if not cart:
        st.info("Your cart is empty. Add a cake from Our cakes to get started.")
        st.button("Browse cakes", on_click=go_to, args=("Our cakes",))
        return
    total = 0.0
    for cake_id, quantity in list(cart.items()):
        cake = cakes[cake_id]
        row = st.columns([3, 1, 1, 1])
        row[0].markdown(f"**{cake['name']}**")
        row[0].caption(money(cake["price"]) + " each")
        new_qty = row[1].number_input(
            "Qty", min_value=1, max_value=20, value=int(quantity), key=f"cart_qty_{cake_id}"
        )
        line_total = cake["price"] * new_qty
        total += line_total
        row[2].markdown(f"**{money(line_total)}**")
        if row[3].button("Remove", key=f"remove_{cake_id}"):
            updated = dict(st.session_state.cart)
            updated.pop(cake_id, None)
            st.session_state.cart = updated
            st.rerun()
        if int(new_qty) != int(quantity):
            updated = dict(st.session_state.cart)
            updated[cake_id] = int(new_qty)
            st.session_state.cart = updated
    st.divider()
    st.markdown(f"### Cart total: {money(total)}")
    a, b = st.columns(2)
    a.button("Continue shopping", on_click=go_to, args=("Our cakes",), use_container_width=True)
    b.button("Proceed to order", on_click=go_to, args=("Place an order",), use_container_width=True)

def auth_page():
    st.markdown('<p class="eyebrow">YOUR SWEET CRAFT ACCOUNT</p>', unsafe_allow_html=True)
    st.title("Welcome to Sweet Craft")
    login_tab, register_tab = st.tabs(["Log in", "Create account"])
    with login_tab:
        with st.form("login_form", clear_on_submit=False):
            email = st.text_input("Email address", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            login_submitted = st.form_submit_button("Log in", use_container_width=True)
        if login_submitted:
            user = authenticate_user(email, password)
            if user:
                st.session_state.user = user
                st.session_state.flash_message = f"Welcome back, {user['name']}!"
                st.session_state.nav_page = "Home"
                st.rerun()
            else:
                st.error("Email or password is incorrect.")
    with register_tab:
        with st.form("register_form", clear_on_submit=True):
            name = st.text_input("Full name", key="register_name")
            new_email = st.text_input("Email address", key="register_email")
            new_password = st.text_input("Password (at least 8 characters)", type="password", key="register_password")
            confirm_password = st.text_input("Confirm password", type="password", key="register_confirm")
            register_submitted = st.form_submit_button("Create account", use_container_width=True)
        if register_submitted:
            if new_password != confirm_password:
                st.error("The passwords do not match.")
            else:
                ok, message = register_user(name, new_email, new_password)
                if ok:
                    st.success(message + " You can now log in.")
                else:
                    st.error(message)
    st.caption("Your account lets you submit cake orders and view their status.")

def order_page():
    st.markdown('<p class="eyebrow">DREAM IT, WE’LL BAKE IT</p>', unsafe_allow_html=True)
    st.title("Place an order")
    if not st.session_state.user:
        st.warning("Please log in or create an account before placing an order.")
        auth_page()
        return
    all_cakes = get_cakes()
    cakes_by_id = {cake["id"]: cake for cake in all_cakes}
    cart = dict(st.session_state.get("cart", {}))
    cart_items = [(cake_id, qty) for cake_id, qty in cart.items() if cake_id in cakes_by_id]
    if cart_items:
        estimate = sum(cakes_by_id[cake_id]["price"] * qty for cake_id, qty in cart_items)
        st.info(f"Your order includes {len(cart_items)} cake selection(s). Estimated total: {money(estimate)}")
        for cake_id, qty in cart_items:
            st.write(f"• {cakes_by_id[cake_id]['name']} × {qty}")
    else:
        if not all_cakes:
            st.warning("There are currently no cakes available to order.")
            return
        selected_id = st.session_state.get("selected_cake_id")
        index = next((i for i, cake in enumerate(all_cakes) if cake["id"] == selected_id), 0)
        chosen_name = st.selectbox("Choose a cake", [cake["name"] for cake in all_cakes], index=index)
        chosen_cake = next(cake for cake in all_cakes if cake["name"] == chosen_name)
        st.markdown(f"**Price:** {money(chosen_cake['price'])}")
        single_quantity = st.number_input("Quantity", min_value=1, max_value=20, value=1, key="single_order_qty")
    with st.form("order_submit_form"):
        needed_date = st.date_input("Date needed", min_value=date.today())
        occasion = st.text_input("Occasion (birthday, wedding, etc.)")
        notes = st.text_area("Customisation, allergy information, or other notes")
        submitted = st.form_submit_button("Submit order request", use_container_width=True)
    if submitted:
        if cart_items:
            order_lines = [(cake_id, qty) for cake_id, qty in cart_items]
        else:
            order_lines = [(chosen_cake["id"], int(single_quantity))]
        try:
            order_ids = create_orders(
                st.session_state.user["id"],
                order_lines,
                str(needed_date),
                occasion,
                notes,
            )
            st.session_state.cart = {}
            st.session_state.flash_message = "Your order request has been saved."
            st.session_state.nav_page = "My orders"
            st.success("Order request saved. We will contact you to confirm the details.")
            st.write("Order reference(s): " + ", ".join(f"#{order_id}" for order_id in order_ids))
        except (ValueError, RuntimeError) as exc:
            st.error(str(exc))

def orders_page():
    st.title("My orders")
    if not st.session_state.user:
        st.warning("Please log in to view your orders.")
        auth_page()
        return
    orders = get_user_orders(st.session_state.user["id"])
    if not orders:
        st.info("You haven't placed an order yet.")
        st.button("Browse cakes", on_click=go_to, args=("Our cakes",))
        return
    for order in orders:
        with st.container(border=True):
            a, b, c = st.columns([3, 1, 1])
            a.markdown(f"**Order #{order['id']} · {order['cake_name']}**")
            a.caption(f"Needed: {order['needed_date']} · Quantity: {order['quantity']}")
            a.write(money(order["total"]))
            c.info(order["status"])
            if order["occasion"]:
                a.caption(f"Occasion: {order['occasion']}")

def contact_page():
    st.markdown('<p class="eyebrow">WE’D LOVE TO HEAR FROM YOU</p>', unsafe_allow_html=True)
    st.title("Contact us")
    user = st.session_state.user
    with st.form("contact_form", clear_on_submit=True):
        name = st.text_input("Your name", value=user["name"] if user else "")
        email = st.text_input("Email address", value=user["email"] if user else "")
        message = st.text_area("Your message")
        submitted = st.form_submit_button("Send message", use_container_width=True)
    if submitted:
        if not name.strip() or not email.strip() or not message.strip():
            st.error("Please complete all fields.")
        elif "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            st.error("Please enter a valid email address.")
        else:
            save_contact_message(name, email, message)
            st.success("Thank you! Your message has been saved.")

def admin_page():
    if not is_admin(st.session_state.user):
        st.error("Administrator access is required.")
        return
    st.markdown('<p class="eyebrow">STORE MANAGEMENT</p>', unsafe_allow_html=True)
    st.title("Admin dashboard")
    stats = get_dashboard_stats()
    a, b, c = st.columns(3)
    a.metric("Registered users", stats["users"])
    b.metric("Orders", stats["orders"])
    c.metric("Contact messages", stats["messages"])
    st.subheader("Cake orders")
    orders = get_all_orders()
    if not orders:
        st.info("No orders have been placed yet.")
    statuses = ["Pending", "Confirmed", "Preparing", "Completed", "Cancelled"]
    for order in orders:
        with st.container(border=True):
            a, b, c = st.columns([3, 2, 2])
            a.markdown(f"**Order #{order['id']} · {order['cake_name']}**")
            a.caption(f"{order['customer_name']} · {order['email']}")
            b.write(f"{order['quantity']} × {money(order['unit_price'])} = {money(order['total'])}")
            current_index = statuses.index(order["status"]) if order["status"] in statuses else 0
            status = c.selectbox(
                "Order status",
                statuses,
                index=current_index,
                key=f"admin_status_{order['id']}",
            )
            if c.button("Save status", key=f"save_status_{order['id']}", use_container_width=True):
                update_order_status(order["id"], status)
                st.success(f"Order #{order['id']} updated.")
                st.rerun()
    st.subheader("Contact messages")
    messages = get_contact_messages()
    if not messages:
        st.info("No contact messages yet.")
    for message in messages:
        with st.expander(f"{message['name']} · {message['email']} · {message['created_at']}"):
            st.write(message["message"])

render_header()

if st.session_state.flash_message:
    st.success(st.session_state.flash_message)
    st.session_state.flash_message = ""

with st.sidebar:
    st.markdown("### Menu")
    pages = ["Home", "Our cakes", "Cake details", "Shopping cart", "Place an order", "My orders", "Contact"]
    if st.session_state.user:
        if is_admin(st.session_state.user):
            pages.append("Admin")
        st.caption(f"Signed in as **{st.session_state.user['name']}**")
        st.caption(st.session_state.user["email"])
        if st.button("Log out", use_container_width=True):
            logout_user()
            st.rerun()
    else:
        pages.append("Login / Register")
    st.radio("Navigate", pages, key="nav_page", label_visibility="collapsed")
    cart_count = sum(int(qty) for qty in st.session_state.cart.values())
    st.markdown(f"**Cart:** {cart_count} item(s)")
    st.button("Open cart", on_click=go_to, args=("Shopping cart",), use_container_width=True)

st.divider()
page = st.session_state.nav_page
if page == "Home":
    home_page()
elif page == "Our cakes":
    catalogue_page()
elif page == "Cake details":
    cake_details_page()
elif page == "Shopping cart":
    cart_page()
elif page == "Place an order":
    order_page()
elif page == "My orders":
    orders_page()
elif page == "Contact":
    contact_page()
elif page == "Login / Register":
    auth_page()
elif page == "Admin":
    admin_page()

st.divider()
st.caption("© 2026 Sweet Craft · Local demo application. Orders and messages are stored in the local SQLite database.")
