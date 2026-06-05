# ShopLens India — Amazon Product Scraper

A premium web-based Amazon India product search tool with a stunning 3D UI, smooth animations, and accurate INR pricing.

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square)
![Flask](https://img.shields.io/badge/Flask-3.0-green?style=flat-square)

🔗 https://amazon-web-scarping.onrender.com/

## ✨ Features

- **Direct Amazon.in Scraping** — Searches Amazon India for native INR pricing (no exchange rate conversion)
- **3D Product Cards** — Interactive cards with mouse-tracking tilt, parallax depth, and shine effects
- **Glassmorphism UI** — Premium dark theme with frosted glass cards and gradient accents
- **Smooth Animations** — Staggered cascade entrance, skeleton loaders, animated price counters, ripple buttons
- **Particle Background** — Dynamic floating particles with connection lines
- **Excel Export** — Download styled `.xlsx` files with hyperlinks and formatted prices
- **Responsive Design** — Works on desktop, tablet, and mobile
- **Keyboard Shortcuts** — `Ctrl+K` to focus search

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Web App

```bash
python app.py
```

### 3. Open in Browser

Navigate to **http://localhost:5000**

## 📁 Project Structure

```
├── app.py              # Flask backend (amazon.in scraper + API)
├── Web-scraping.py     # Original CLI scraper (amazon.com, legacy)
├── requirements.txt    # Python dependencies
├── templates/
│   └── index.html      # Premium 3D web UI
├── static/
│   └── style.css       # Design system (glassmorphism + animations)
└── README.md           # This file
```

## 🎨 Design Highlights

| Feature | Technology |
|---------|-----------|
| 3D Card Tilt | CSS `perspective` + JS `mousemove` tracking |
| Glassmorphism | `backdrop-filter: blur()` + semi-transparent layers |
| Particle Background | HTML5 Canvas with connection lines |
| Cascade Animations | CSS `@keyframes` with staggered `animation-delay` |
| Price Counters | JS `requestAnimationFrame` with eased interpolation |
| Skeleton Loading | CSS shimmer gradient animation |

## 📸 Screenshot

  <img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/fb576a8c-5add-457b-afe5-9766cab6f565" />


## ⚠️ Notes

- Amazon may rate-limit or block automated requests. Use responsibly.
- For production use, consider the [Amazon Product Advertising API](https://affiliate-program.amazon.in/).
- The legacy `Web-scraping.py` scrapes amazon.com with a fixed exchange rate (₹84/USD). The web UI (`app.py`) is recommended for accurate India results.
