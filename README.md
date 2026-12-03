# Sweet Craft — complete Python + Streamlit cake shop

This project is a local cake-shop website built with Python, Streamlit and SQLite. It does not need Node.js, Express, or a separate database server.

## Included features

- Home page and cake catalogue
- Category filters and cake search
- Working **View details**, **Add to cart**, and **Order now** buttons
- Shopping cart with quantity changes and remove buttons
- Registration, login, and logout
- Passwords stored as PBKDF2-SHA256 hashes
- Order submission and customer order history
- Contact form with saved messages
- Optional admin dashboard with order status updates
- SQLite database created automatically

## Run on Windows (PowerShell)

1. Extract the ZIP file.
2. In VS Code, choose **File → Open Folder** and open the extracted `sweet_craft_final` folder.
3. Open Terminal → New Terminal. Make sure the terminal is inside that folder.
4. Run these commands one at a time:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

5. Open **http://localhost:8501** in your browser.

### If PowerShell blocks virtual-environment activation

You can skip activation and run:

```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

### One-click Windows launcher

You can also double-click `run_sweet_craft.bat`. It creates `.venv` if needed, installs the dependencies, and starts the app.

## Optional: create an admin login

In the same PowerShell window, before starting the app, set your own email and a strong password of at least 12 characters:

```powershell
$env:SWEET_CRAFT_ADMIN_EMAIL="your-admin-email@example.com"
$env:SWEET_CRAFT_ADMIN_PASSWORD="Your-Own-Strong-Password-123!"
py -m streamlit run app.py
```

The admin account is created the first time the app starts with those settings. If that email already has an account, the configured password must match its password before the account is promoted to admin. Do not share or commit your password.

## Database

The app automatically creates `data/sweet_craft.db` the first time it runs. The database is stored locally inside the project folder. Keep the `data` folder to preserve your users, orders, and contact messages.

## Notes

- Order submission saves order requests; it does not collect payment.
- Contact messages are saved locally; the app does not send emails.
- The demo uses local emoji artwork so the cake gallery does not depend on external image websites.
- This is a local learning/demo application. Review authentication, hosting, HTTPS, backups, rate limiting, and privacy requirements before deploying it publicly.
