const express = require("express");
const router = express.Router();

router.get("/", (req, res) => {
  res.render("order", { pageTitle: "Order a cake | Sweet Craft", submitted: false });
});

router.post("/", (req, res) => {
  const { name, email, cake, date, message } = req.body;
  // Demo only: connect a database or email service to store/send real orders.
  console.log("New demo cake enquiry:", { name, email, cake, date, message });
  res.render("order", { pageTitle: "Order a cake | Sweet Craft", submitted: true });
});

module.exports = router;
