# Sweet Craft — Express + EJS Cake Website

This project uses a folder structure similar to the VS Code screenshot, with an Express server, route files, a cake model, EJS pages and shared header/footer partials.

## Folder structure

```text
sweet-craft/
├── controllers/
│   └── cakeController.js
├── models/
│   └── cakeModel.js
├── node_modules/             (created after npm install)
├── public/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── cakeControl.js
├── routes/
│   ├── cakeRoutes.js
│   ├── infoRoutes.js
│   └── orderRoutes.js
├── views/
│   ├── partials/
│   │   ├── footer.ejs
│   │   └── header.ejs
│   ├── about.ejs
│   ├── contact.ejs
│   ├── details.ejs
│   ├── error.ejs
│   ├── home.ejs
│   ├── menu.ejs
│   └── order.ejs
├── .gitignore
├── package.json
└── server.js
```

## Run in VS Code

1. Extract the ZIP file.
2. Open the extracted `sweet_craft_express` folder in VS Code.
3. Open Terminal → New Terminal.
4. Run `npm install`.
5. Run `npm start`.
6. Open `http://localhost:3000` in your browser.

For auto-restart while developing, run `npm run dev`.

## Pages

- `/` — Home
- `/menu` — Cake menu with category filters
- `/cakes/1` — Cake details (use IDs 1–6)
- `/orders` — Cake enquiry form
- `/about` — About the bakery
- `/contact` — Contact form

## Important

The order and contact forms are demo forms. They print submitted details in the terminal; they do not save to a database or send email. Cake photos and Google Fonts are loaded online.
