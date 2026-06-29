/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./templates/**/*.html",
    "./apps/**/*.html",
    "./apps/**/templates/**/*.html",
  ],
  theme: {
    extend: {
      colors: {
        forest: "#0B2E23",
        earth: "#8A5A2B",
        sand: "#E9D8B8",
        sun: "#F2C14E",
        water: "#78A6B8",
        "warm-white": "#FFF9EF",
        ink: "#17211C",
      },
    },
  },
  plugins: [],
};
