import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

const local = join(__dirname, ".env.local");
const branded = process.env.VITE_BRAND_NAME ||
  (existsSync(local) && /^VITE_BRAND_NAME=.+/m.test(readFileSync(local, "utf8")));

const system = { 200: "#E4DFD5", 300: "#22D3EE", 400: "#22D3EE", 500: "#0E7490", 600: "#0E7490" };
const human = { 200: "#F4F1EA", 300: "#E4DFD5", 400: "#F4F1EA", 500: "#A85D28", 600: "#A85D28" };

/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: branded ? {
      colors: {
        slate: {
          950: "#16181A", 900: "#252525", 800: "#3B3834", 700: "#57524B",
          600: "#BEB9B0", 500: "#BEB9B0", 400: "#CBC6BD",
          300: "#E4DFD5", 200: "#E4DFD5", 100: "#F4F1EA",
        },
        sky: system, indigo: system, violet: system, emerald: system,
        amber: human, rose: human,
      },
      fontFamily: { mono: ['"JetBrains Mono Variable"', "monospace"] },
      fontSize: { xs: ["0.875rem", "1.5"] },
    } : {},
  },
  plugins: [],
};
