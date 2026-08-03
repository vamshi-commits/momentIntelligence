import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#0a0d14",
        card: "#121824",
        border: "#1e293b",
        primary: {
          DEFAULT: "#10b981",
          hover: "#059669",
          foreground: "#ffffff",
        },
        cyan: {
          accent: "#06b6d4"
        },
        secondary: "#1e293b",
        muted: "#64748b",
      },
      fontFamily: {
        sans: ["Inter", "sans-serif"],
      },
    },
  },
  plugins: [],
};
export default config;
