const express = require("express");
const router = express.Router();

router.get("/about", (req, res) => {
  res.render("about", { pageTitle: "Our story | Sweet Craft" });
});

router.get("/contact", (req, res) => {
  res.render("contact", { pageTitle: "Contact | Sweet Craft", sent: false });
});

router.post("/contact", (req, res) => {
  // Demo only: connect an email provider to receive real messages.
  console.log("Contact enquiry:", req.body);
  res.render("contact", { pageTitle: "Contact | Sweet Craft", sent: true });
});

module.exports = router;
