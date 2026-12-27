/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        st: {
          bg: "var(--st-bg)",
          surface: "var(--st-surface)",
          card: "var(--st-card)",
          muted: "var(--st-muted)",
          fg: "var(--st-fg)",
          stone: "var(--st-stone)",
          "muted-fg": "var(--st-muted-fg)",
          border: "var(--st-border)",
          "border-strong": "var(--st-border-strong)",
          copper: "var(--st-copper)",
          "copper-soft": "var(--st-copper-soft)",
          mission: "var(--st-accent-mission)",
          ops: "var(--st-accent-ops)",
          success: "var(--st-success)",
          warning: "var(--st-warning)",
          danger: "var(--st-danger)",
        },
      },
      fontFamily: {
        display: ["var(--st-font-display)"],
        sans: ["var(--st-font-sans)"],
        mono: ["var(--st-font-mono)"],
      },
    },
  },
  plugins: [],
};
