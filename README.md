# Sweet Craft — Full Streamlit + Python App

Includes a cake shop website, SQLite database, customer registration/login, password hashing, cake order requests, order history, contact form storage, and an admin dashboard.

## Folder structure

```text
sweet_craft_full_app/
├── app.py
├── auth.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
└── data/
    └── (sweet_craft.db is created automatically)
```

## 1. Open in VS Code

Extract the ZIP, then use **File → Open Folder** and choose `sweet_craft_full_app`.

## 2. Create and activate a virtual environment (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can skip activation and run `py -m pip` commands below.

## 3. Install dependencies

```powershell
py -m pip install -r requirements.txt
```

## 4. Optional: configure the admin account

Before starting Streamlit, set admin credentials in the same PowerShell terminal. Use your own email and a strong password of at least 12 characters:

```powershell
$env:SWEET_CRAFT_ADMIN_EMAIL="admin@example.com"
$env:SWEET_CRAFT_ADMIN_PASSWORD="Choose-A-Strong-Password-123!"
```

The admin account is created or promoted when the app starts. If you don't set these variables, the app still works for normal customer registration and login, but no admin user is created automatically.

## 5. Start the website

```powershell
py -m streamlit run app.py
```

Open `http://localhost:8501` if the browser does not open automatically.

## Features

- Customer registration and login
- Passwords stored as PBKDF2-SHA256 hashes (not plain text)
- SQLite database created automatically in `data/sweet_craft.db`
- Cake catalogue and category filtering
- Authenticated cake order requests
- Customer order history
- Contact messages saved in the database
- Admin dashboard with order status management and contact messages

## Database tables

- `users`: customer/admin account details and password hashes
- `cakes`: cake catalogue
- `orders`: order requests and statuses
- `contact_messages`: contact form submissions

## Important security and deployment notes

- This is a local learning/demo project. Before public deployment, add HTTPS, CSRF/session protections appropriate to your hosting setup, rate limiting, secure secrets management, database backups, and a production-grade authentication review.
- Streamlit session state is used to keep the current user signed in for the active session. It is not a full enterprise authentication provider.
- The admin credentials should be configured using environment variables, never hard-coded into source code or committed to Git.
- The app saves orders and contact messages locally in SQLite. It does not process payments or send email.
- Cake photos load from Unsplash, so an internet connection is needed for images.
