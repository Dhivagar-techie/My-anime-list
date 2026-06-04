"""
ShopLens India - Flask Backend
Scrapes Amazon India (amazon.in) for product search results.
Serves a premium 3D web UI and exports results to Excel.
"""

import re
import io
import requests
from bs4 import BeautifulSoup
from flask import Flask, render_template, request, jsonify, send_file


app = Flask(__name__)

# ============================================
# AMAZON INDIA SCRAPER
# ============================================

HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/125.0.0.0 Safari/537.36'
    ),
    'Accept-Language': 'en-IN,en-GB;q=0.9,en-US;q=0.8,en;q=0.7,hi;q=0.6',
    'Accept-Encoding': 'gzip, deflate, br',
    'Accept': (
        'text/html,application/xhtml+xml,application/xml;q=0.9,'
        'image/avif,image/webp,image/apng,*/*;q=0.8'
    ),
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
    'Cache-Control': 'max-age=0',
}


def scrape_amazon_india(search_query, price_from=None, price_to=None):
    """
    Scrape Amazon India (amazon.in) search results.
    Prices are natively in INR -- no exchange rate conversion needed.
    """
    # Build the search URL for amazon.in
    query_encoded = search_query.replace(' ', '+')
    url = f'https://www.amazon.in/s?k={query_encoded}'

    # Add price range filters (already in INR on amazon.in)
    if price_from is not None:
        url += f'&low-price={int(price_from)}'
    if price_to is not None:
        url += f'&high-price={int(price_to)}'

    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None, str(e)

    soup = BeautifulSoup(response.text, 'html.parser')
    products = []

    # Find all product result items
    result_items = soup.find_all('div', {'data-component-type': 's-search-result'})

    if not result_items:
        # Fallback: try the older class-based selector
        result_items = soup.find_all('div', {'class': 's-result-item'})

    for item in result_items:
        try:
            # Extract title
            title_tag = item.find('h2')
            if not title_tag:
                continue
            title = title_tag.get_text(strip=True)

            # Skip sponsored/ad results without useful data
            if not title or len(title) < 5:
                continue

            # Extract price (INR, native on amazon.in)
            price_inr = None

            # Method 1: Look for the whole price span
            price_whole = item.find('span', {'class': 'a-price-whole'})
            if price_whole:
                price_text = price_whole.get_text(strip=True).replace(',', '').replace('.', '')
                try:
                    price_inr = float(price_text)
                except ValueError:
                    pass

            # Method 2: Fallback to a-offscreen
            if price_inr is None:
                price_offscreen = item.find('span', {'class': 'a-offscreen'})
                if price_offscreen:
                    raw = price_offscreen.get_text(strip=True)
                    match = re.search(r'[\d,]+\.?\d*', raw.replace(',', ''))
                    if match:
                        try:
                            price_inr = float(match.group(0))
                        except ValueError:
                            pass

            # Extract product link
            link_tag = item.find('a', {'class': 'a-link-normal'})
            if not link_tag:
                link_tag = item.find('a', href=True)

            link = ''
            if link_tag and 'href' in link_tag.attrs:
                href = link_tag['href']
                if href.startswith('/'):
                    link = 'https://www.amazon.in' + href
                elif href.startswith('http'):
                    link = href

            # Extract rating (optional)
            rating = None
            rating_tag = item.find('span', {'class': 'a-icon-alt'})
            if rating_tag:
                rating_text = rating_tag.get_text(strip=True)
                rating_match = re.search(r'([\d.]+)\s*out\s*of\s*5', rating_text)
                if rating_match:
                    rating = float(rating_match.group(1))

            # Extract review count (optional)
            reviews = None
            review_tag = item.find('span', {'class': 'a-size-base', 'dir': 'auto'})
            if review_tag:
                review_text = review_tag.get_text(strip=True).replace(',', '')
                if review_text.isdigit():
                    reviews = int(review_text)

            # Extract image (photo)
            image_url = ''
            image_tag = item.find('img', {'class': 's-image'})
            if not image_tag:
                image_tag = item.find('img')
            if image_tag and 'src' in image_tag.attrs:
                image_url = image_tag['src']

            # Only add if we have at least title and link
            if title and link:
                product = {
                    'Title': title,
                    'Price (INR)': price_inr,
                    'Link': link,
                    'Photo': image_url
                }
                if rating:
                    product['Rating'] = rating
                if reviews:
                    product['Reviews'] = reviews

                products.append(product)

        except Exception as e:
            print(f"Error parsing product: {e}")
            continue

    return products, None





# ============================================
# FLASK ROUTES
# ============================================

@app.route('/')
def index():
    """Serve the premium 3D web UI."""
    return render_template('index.html')


@app.route('/api/search')
def api_search():
    """
    Search Amazon India products.
    Query params: query (required), price_from (optional), price_to (optional)
    """
    query = request.args.get('query', '').strip()
    if not query:
        return jsonify({'error': 'Please enter a search query.'}), 400

    price_from = request.args.get('price_from', type=float)
    price_to = request.args.get('price_to', type=float)

    products, error = scrape_amazon_india(query, price_from, price_to)

    if error:
        return jsonify({
            'error': f'Failed to fetch results: {error}',
            'products': []
        })

    if products is None:
        products = []

    return jsonify({
        'products': products,
        'count': len(products),
        'query': query,
    })





# ============================================
# MAIN
# ============================================

if __name__ == '__main__':
    print("\n[*] ShopLens India -- Starting server...")
    print("[>] Open http://localhost:5000 in your browser\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
