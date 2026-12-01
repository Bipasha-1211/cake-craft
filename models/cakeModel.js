const cakes = [
  {
    id: 1,
    name: "Strawberry Dream",
    category: "Celebration",
    price: 42,
    description: "Vanilla sponge layered with fresh strawberries and soft vanilla cream.",
    image: "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=1000&q=85",
    tag: "Bestseller"
  },
  {
    id: 2,
    name: "Midnight Chocolate",
    category: "Classics",
    price: 38,
    description: "A rich chocolate cake finished with smooth dark chocolate ganache.",
    image: "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?auto=format&fit=crop&w=1000&q=85"
  },
  {
    id: 3,
    name: "Lemon Cloud",
    category: "Mini Treats",
    price: 8,
    description: "A bright little lemon treat with a cloud of soft meringue.",
    image: "https://images.unsplash.com/photo-1488477181946-6428a0291777?auto=format&fit=crop&w=1000&q=85",
    tag: "Little joy"
  },
  {
    id: 4,
    name: "Blush Birthday",
    category: "Celebration",
    price: 48,
    description: "Raspberry cream and vanilla bean in a pretty party-ready cake.",
    image: "https://images.unsplash.com/photo-1558301211-0d8c8dbee6ec?auto=format&fit=crop&w=1000&q=85"
  },
  {
    id: 5,
    name: "Garden Party",
    category: "Classics",
    price: 40,
    description: "A light cake topped with seasonal fruit and whipped cream.",
    image: "https://images.unsplash.com/photo-1565958011703-44f9829ba187?auto=format&fit=crop&w=1000&q=85"
  },
  {
    id: 6,
    name: "Party Cupcakes",
    category: "Mini Treats",
    price: 16,
    description: "A box of four seasonal cupcakes, made for sharing.",
    image: "https://images.unsplash.com/photo-1486427944299-d1955d23e34d?auto=format&fit=crop&w=1000&q=85",
    tag: "Box of 4"
  }
];

function getAllCakes() {
  return cakes;
}

function getCakeById(id) {
  return cakes.find(cake => cake.id === Number(id));
}

module.exports = { getAllCakes, getCakeById };
