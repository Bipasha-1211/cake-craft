const express = require("express");
const router = express.Router();
const cakeController = require("../controllers/cakeController");

router.get("/", cakeController.showHome);
router.get("/menu", cakeController.showMenu);
router.get("/cakes/:id", cakeController.showCakeDetails);

module.exports = router;
