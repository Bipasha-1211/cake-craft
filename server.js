const express = require("express");
const path = require("path");

const cakeRoutes = require("./routes/cakeRoutes");
const orderRoutes = require("./routes/orderRoutes");
const infoRoutes = require("./routes/infoRoutes");

const app = express();
const PORT = process.env.PORT || 3000;

app.disable("x-powered-by");
app.set("view engine", "ejs");
app.set("views", path.join(__dirname, "views"));

app.use(express.urlencoded({ extended: true }));
app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));

app.use("/", cakeRoutes);
app.use("/orders", orderRoutes);
app.use("/", infoRoutes);

app.use((req, res) => {
  res.status(404).render("error", {
    pageTitle: "Page not found",
    message: "We couldn't find that page. Let's get you back to something sweet."
  });
});

app.use((err, req, res, next) => {
  console.error(err);
  res.status(500).render("error", {
    pageTitle: "Something went wrong",
    message: "Sorry! Please try again in a moment."
  });
});

app.listen(PORT, () => {
  console.log(`Sweet Craft is running at http://localhost:${PORT}`);
});
