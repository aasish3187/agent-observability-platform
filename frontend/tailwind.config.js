/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      "colors": {
        "text-primary": "#e2e8f0",
        "surface-bright": "#31394d",
        "on-error": "#690005",
        "success": "#10b981",
        "on-tertiary-fixed-variant": "#6a3b00",
        "inverse-surface": "#dae2fd",
        "surface": "#1e293b",
        "primary-container": "#06b6d4",
        "on-tertiary": "#4b2800",
        "outline-variant": "#3d494c",
        "secondary": "#c0c1ff",
        "tertiary-fixed-dim": "#ffb873",
        "on-surface": "#dae2fd",
        "secondary-container": "#3131c0",
        "on-secondary-fixed-variant": "#2f2ebe",
        "on-surface-variant": "#bcc9cd",
        "on-secondary": "#1000a9",
        "surface-container-lowest": "#060e20",
        "inverse-on-surface": "#283044",
        "primary": "#4cd7f6",
        "surface-tint": "#4cd7f6",
        "surface-container-low": "#131b2e",
        "border-muted": "#334155",
        "on-primary-fixed": "#001f26",
        "inverse-primary": "#00687a",
        "border-input": "#475569",
        "error-container": "#93000a",
        "on-primary-fixed-variant": "#004e5c",
        "on-tertiary-fixed": "#2d1600",
        "tertiary-fixed": "#ffdcbf",
        "on-tertiary-container": "#5b3200",
        "surface-container": "#171f33",
        "on-primary-container": "#00424f",
        "surface-dim": "#0b1326",
        "outline": "#869397",
        "primary-fixed": "#acedff",
        "tertiary": "#ffb873",
        "surface-container-highest": "#2d3449",
        "surface-variant": "#2d3449",
        "tertiary-container": "#e89337",
        "secondary-fixed-dim": "#c0c1ff",
        "text-secondary": "#cbd5e1",
        "text-contrast": "#f8fafc",
        "primary-fixed-dim": "#4cd7f6",
        "on-secondary-container": "#b0b2ff",
        "on-primary": "#003640",
        "on-background": "#dae2fd",
        "secondary-fixed": "#e1e0ff",
        "on-secondary-fixed": "#07006c",
        "error": "#f43f5e",
        "on-error-container": "#ffdad6",
        "warning": "#f59e0b",
        "surface-container-high": "#222a3d",
        "background": "#0b1326"
      },
      "borderRadius": {
        "DEFAULT": "0.375rem",
        "md": "0.5rem",
        "lg": "0.75rem",
        "xl": "1rem",
        "2xl": "1.5rem",
        "3xl": "2rem",
        "full": "9999px"
      },
      "spacing": {
        "gap-tight": "8px",
        "container-max": "1400px",
        "sidebar-collapsed": "64px",
        "sidebar-expanded": "256px",
        "gap-standard": "16px",
        "gap-section": "24px",
        "base": "8px"
      },
      "fontFamily": {
        "mono-data": [
          "JetBrains Mono"
        ],
        "headline-h1-mobile": [
          "Inter"
        ],
        "metric-lg": [
          "Inter"
        ],
        "heading-h2": [
          "Inter"
        ],
        "label-sm": [
          "Inter"
        ],
        "headline-h1": [
          "Inter"
        ],
        "subheading-h3": [
          "Inter"
        ],
        "body-md": [
          "Inter"
        ]
      },
      "fontSize": {
        "mono-data": [
          "12px",
          {
            "lineHeight": "16px",
            "fontWeight": "400"
          }
        ],
        "headline-h1-mobile": [
          "24px",
          {
            "lineHeight": "32px",
            "fontWeight": "700"
          }
        ],
        "metric-lg": [
          "48px",
          {
            "lineHeight": "56px",
            "letterSpacing": "-0.02em",
            "fontWeight": "700"
          }
        ],
        "heading-h2": [
          "24px",
          {
            "lineHeight": "32px",
            "fontWeight": "600"
          }
        ],
        "label-sm": [
          "12px",
          {
            "lineHeight": "16px",
            "fontWeight": "500"
          }
        ],
        "headline-h1": [
          "32px",
          {
            "lineHeight": "40px",
            "fontWeight": "700"
          }
        ],
        "subheading-h3": [
          "18px",
          {
            "lineHeight": "24px",
            "fontWeight": "600"
          }
        ],
        "body-md": [
          "14px",
          {
            "lineHeight": "20px",
            "fontWeight": "400"
          }
        ]
      }
    }
  },
  plugins: [],
}
