import requests
import json
from tabulate import tabulate
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

RENTCAST_API_KEY = os.getenv("RENTCAST_API_KEY")
if not RENTCAST_API_KEY:
    raise RuntimeError("RENTCAST_API_KEY missing from environment variables")

RENTCAST_BASE = "https://api.rentcast.io/v1"

HEADERS = {
    "Accept": "application/json",
    "X-Api-Key": RENTCAST_API_KEY
}

# Fetch market data by ZIP code
def fetch_market_data(zip_code: str):
    try:
        response = requests.get(
            f"{RENTCAST_BASE}/markets",
            headers=HEADERS,
            params={"zipCode": zip_code},
            timeout=10
        )
        if response.status_code != 200:
            print(f"❌ API Error: {response.status_code} - {response.text}")
            return None
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching market data: {e}")
        return None

# Extract bedroom-specific data
def get_data_by_bedrooms(market_data: dict):
    if not market_data:
        return None
    
    sale_data = market_data.get("saleData", {})
    by_bedrooms = sale_data.get("dataByBedrooms", [])
    
    if not by_bedrooms:
        print("⚠️  No bedroom data available")
        return None
    
    return by_bedrooms

# Format data for tabulate
def format_bedroom_data(bedroom_data: list):
    if not bedroom_data:
        return None
    
    table_data = []
    for item in bedroom_data:
        bedrooms = item.get("bedrooms")
        table_data.append([
            bedrooms if bedrooms is not None else "Studio",
            f"${item.get('averagePrice', 0):,}" if item.get('averagePrice') else "N/A",
            f"${item.get('medianPrice', 0):,}" if item.get('medianPrice') else "N/A",
            f"${item.get('minPrice', 0):,}" if item.get('minPrice') else "N/A",
            f"${item.get('maxPrice', 0):,}" if item.get('maxPrice') else "N/A",
            item.get('averageDaysOnMarket', 'N/A'),
            item.get('medianDaysOnMarket', 'N/A'),
            item.get('totalListings', 'N/A'),
            item.get('newListings', 'N/A')
        ])
    
    return table_data

# Display bedroom data in readable table
def display_bedroom_data(zip_code: str):
    print("\n" + "="*70)
    print(f"🏠 MARKET DATA BY BEDROOMS - ZIP CODE: {zip_code}")
    print("="*70)
    
    print(f"\n📡 Fetching data from RentCast API...")
    market_data = fetch_market_data(zip_code)
    
    if not market_data:
        print("❌ Failed to fetch market data")
        return None
    
    sale_data = market_data.get("saleData", {})
    print(f"\n📊 MARKET SUMMARY:")
    print(f"   ZIP Code: {zip_code}")
    print(f"   Last Updated: {sale_data.get('lastUpdatedDate', 'N/A')}")
    print(f"   Total Listings: {sale_data.get('totalListings', 'N/A')}")
    print(f"   Median Price: ${sale_data.get('medianPrice', 0):,}" if sale_data.get('medianPrice') else "   Median Price: N/A")
    
    bedroom_data = get_data_by_bedrooms(market_data)
    if not bedroom_data:
        print("\n⚠️  No bedroom-specific data available")
        return None
    
    print(f"\n🛏️  DATA BY BEDROOM COUNT:")
    print("-"*70)
    
    table_data = format_bedroom_data(bedroom_data)
    if table_data:
        headers = [
            "Bedrooms",
            "Avg Price",
            "Median Price",
            "Min Price",
            "Max Price",
            "Avg DOM",
            "Median DOM",
            "Total Listings",
            "New Listings"
        ]
        print(tabulate(
            table_data,
            headers=headers,
            tablefmt="psql",
            numalign="right",
            stralign="center"
        ))
    
    # Save raw data as JSON
    output_file = f"market_data_bedrooms_{zip_code}.json"
    with open(output_file, 'w') as f:
        json.dump({
            "zip_code": zip_code,
            "summary": {
                "lastUpdatedDate": sale_data.get('lastUpdatedDate'),
                "totalListings": sale_data.get('totalListings'),
                "medianPrice": sale_data.get('medianPrice'),
                "averagePrice": sale_data.get('averagePrice')
            },
            "by_bedrooms": bedroom_data
        }, f, indent=2)
    
    print(f"\n💾 Raw data saved to '{output_file}'")
    
    return bedroom_data

# Get stats for a specific bedroom count
def get_bedroom_stats(bedroom_data: list, bedrooms: int):
    if not bedroom_data:
        return None
    
    for item in bedroom_data:
        if item.get("bedrooms") == bedrooms:
            return item
    return None

# Run example
if __name__ == "__main__":
    test_zip = "29611"
    
    bedroom_data = display_bedroom_data(test_zip)
    
    if bedroom_data:
        print("\n" + "="*70)
        print("📋 EXAMPLE: Get stats for 3 bedrooms")
        print("="*70)
        three_bed_stats = get_bedroom_stats(bedroom_data, 3)
        if three_bed_stats:
            print(json.dumps(three_bed_stats, indent=2))
        else:
            print("No data available for 3 bedrooms")
