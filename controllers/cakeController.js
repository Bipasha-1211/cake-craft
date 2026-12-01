const Cake = require("../models/cakeModel");

exports.showHome = (req, res) => {
  res.render("home", {
    pageTitle: "Sweet Craft | Cakes made with love",
    featuredCakes: Cake.getAllCakes().slice(0, 3)
  });
};

exports.showMenu = (req, res) => {
  res.render("menu", {
    pageTitle: "Our cakes | Sweet Craft",
    cakes: Cake.getAllCakes()
  });
};

exports.showCakeDetails = (req, res) => {
  const cake = Cake.getCakeById(req.params.id);
  if (!cake) {
    return res.status(404).render("error", {
      pageTitle: "Cake not found",
      message: "That cake has sold out or doesn't exist. Browse our menu for more treats."
    });
  }
  res.render("details", { pageTitle: `${cake.name} | Sweet Craft`, cake });
};
