# Cake Craft — Real Photo Cake Shop

A complete local cake-shop website built with Python, Streamlit, and SQLite. The cake catalogue uses **original photorealistic cake images** bundled in the `images` folder. The images are local files, so the cake cards do not depend on external image websites.

## Features

- Home page with a photographic cake hero banner
- Cake catalogue with real cake photos, category filters, and search
- Working View Details, Add to Cart, and Order Now buttons
- Shopping cart with quantity controls and remove buttons
- Customer registration, login, and logout
- Password hashing (PBKDF2-SHA256)
- Order submission and customer order history
- Contact form with messages saved to SQLite
- Admin dashboard with order status updates
- Local SQLite database created automatically

## Run on Windows in VS Code

**Important:** Extract the ZIP, then open the extracted `cake_craft_real_photos` folder in VS Code. `app.py` must be directly inside the folder you opened (not inside another nested folder).

Open VS Code Terminal → New Terminal. Run these commands from the folder containing `app.py`:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

Open the address printed by Streamlit, normally **http://localhost:8501**.

If PowerShell blocks activation, use this instead:

```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

### One-click start

Double-click `run_cake_craft.bat`. It creates the virtual environment if needed, installs the requirements, and launches the app.

## Optional admin account

Before launching the app in PowerShell, set an email and a strong password of at least 12 characters:

```powershell
$env:CAKE_CRAFT_ADMIN_EMAIL="your-admin-email@example.com"
$env:CAKE_CRAFT_ADMIN_PASSWORD="Your-Own-Strong-Password-123!"
py -m streamlit run app.py
```

The configured admin account is created on startup. If that email already exists, its password must match the configured password before it is promoted to admin. The variables apply to that PowerShell session only.

## Database and limitations

The database is created at `data/cake_craft.db`. Keep the `data` folder to preserve account, order, and contact records. The order form stores order requests; it does not process payments. Contact messages are stored locally; emails are not sent automatically. This is a local learning/demo project—review security, HTTPS, privacy, backups, and hosting before any public deployment.
