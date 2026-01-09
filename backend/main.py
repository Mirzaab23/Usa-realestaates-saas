from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import requests
import os


load_dotenv()

app = FastAPI(title="RentCast Property Dashboard API")

# -----------------------
# CORS
# -----------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------
# ENV
# -----------------------
RENTCAST_API_KEY = os.getenv("RENTCAST_API_KEY")
if not RENTCAST_API_KEY:
    raise RuntimeError("RENTCAST_API_KEY missing")

RENTCAST_BASE = "https://api.rentcast.io/v1"

HEADERS = {
    "Accept": "application/json",
    "X-Api-Key": RENTCAST_API_KEY
}

# -----------------------
# HELPERS
# -----------------------
def api_fail():
    return "N/A"

def safe(val):
    return val if val not in [None, "", []] else api_fail()

def money(val):
    if val in [None, "", []]:
        return api_fail()
    try:
        return f"${int(val):,}"
    except:
        return api_fail()



def rentcast_get(endpoint, params=None):
    """
    Unified helper function to make RentCast API requests
    Handles errors consistently and returns normalized data
    Prevents duplicate API calls by centralizing request logic
    """
    try:
        r = requests.get(
            f"{RENTCAST_BASE}{endpoint}",
            headers=HEADERS,
            params=params or {},
            timeout=10
        )
        if r.status_code != 200:
            return None
        data = r.json()
        # Handle list responses (API sometimes returns list)
        return data[0] if isinstance(data, list) and len(data) > 0 else data
    except requests.exceptions.RequestException:
        return None
    except Exception:
        return None
    

# -----------------------
# MAIN ENDPOINT
# -----------------------
@app.get("/api/property")
async def get_property(address: str):

    data = rentcast_get("/properties", {"address": address})
    if not data:
        return {"success": False, "error": "Property not found"}

    return {
        "success": True,

        # -----------------------
        # ADDRESS / LOCATION
        # -----------------------
        "address": {
            "formatted": safe(data.get("formattedAddress")),
            "line1": safe(data.get("addressLine1")),
            "line2": safe(data.get("addressLine2")),
            "city": safe(data.get("city")),
            "state": safe(data.get("state")),
            "stateFips": safe(data.get("stateFips")),
            "zip": safe(data.get("zipCode")),
            "county": safe(data.get("county")),
            "countyFips": safe(data.get("countyFips")),
            "latitude": safe(data.get("latitude")),
            "longitude": safe(data.get("longitude")),
        },

        # -----------------------
        # PROPERTY CORE
        # -----------------------
        "property": {
            "id": safe(data.get("id")),
            "type": safe(data.get("propertyType")),
            "bedrooms": safe(data.get("bedrooms")),
            "bathrooms": safe(data.get("bathrooms")),
            "square_feet": safe(data.get("squareFootage")),
            "lot_size": safe(data.get("lotSize")),
            "year_built": safe(data.get("yearBuilt")),
            "zoning": safe(data.get("zoning")),
            "subdivision": safe(data.get("subdivision")),
            "assessor_id": safe(data.get("assessorID")),
            "legal_description": safe(data.get("legalDescription")),
            "last_sale_date": safe(data.get("lastSaleDate")),
            "last_sale_price": money(data.get("lastSalePrice")),
        },

        # -----------------------
        # HOA
        # -----------------------
        "hoa": {
            "monthly_fee": money(data.get("hoa", {}).get("fee"))
        },

        # -----------------------
        # FEATURES
        # -----------------------
        "features": data.get("features", {}),

        # -----------------------
        # PROPERTY TAXES
        # -----------------------
        "property_taxes": {
            year: {
                "year": v.get("year"),
                "total": money(v.get("total"))
            }
            for year, v in data.get("propertyTaxes", {}).items()
        },

        # -----------------------
        # SALE HISTORY
        # -----------------------
        "history": {
            date: {
                "event": v.get("event"),
                "date": v.get("date"),
                "price": money(v.get("price"))
            }
            for date, v in data.get("history", {}).items()
        },

        # -----------------------
        # OWNER
        # -----------------------
        "owner": {
            "names": safe(", ".join(data.get("owner", {}).get("names", []))),
            "type": safe(data.get("owner", {}).get("type")),
            "owner_occupied": safe(data.get("ownerOccupied")),
            "mailing_address": data.get("owner", {}).get("mailingAddress", {})
        }
    }


@app.get("/api/listings")
async def get_listings(
    zip_code: str,
    listing_type: str = "sale",
    limit: int = 10,
    offset: int = 0
):
    """Get property listings by ZIP code (sale or rental)"""
    endpoint = "/listings/sale" if listing_type == "sale" else "/listings/rental/long-term"
    
    data = rentcast_get(
        endpoint,
        {
            "zipCode": zip_code,
            "limit": limit,
            "offset": offset
        }
    )

    if data is None:
        return {"success": False, "error": "Listings not found"}

    return {
        "success": True,
        "listings": data if isinstance(data, list) else [data],
        "limit": limit,
        "offset": offset
    }


@app.get("/api/listing/{listing_id}")
async def get_listing_detail(listing_id: str, type: str = "sale"):
    """Get detailed information for a specific listing"""
    endpoint = f"/listings/sale/{listing_id}" if type == "sale" else f"/listings/rental/long-term/{listing_id}"
    
    data = rentcast_get(endpoint)
    
    if data is None:
        return {"success": False, "error": "Listing not found"}

    return {"success": True, "data": data}

@app.get("/api/market")
async def get_market(zip_code: str):
    """Get sale market data by ZIP code"""
    data = rentcast_get("/markets", {"zipCode": zip_code})
    
    if data is None:
        return {"success": False, "error": "Market data not found"}

    sale = data.get("saleData", {})

    return {
        "success": True,
        "zip": zip_code,
        "summary": {
            "last_updated": sale.get("lastUpdatedDate"),
            "average_price": sale.get("averagePrice"),
            "median_price": sale.get("medianPrice"),
            "min_price": sale.get("minPrice"),
            "max_price": sale.get("maxPrice"),
            "average_days_on_market": sale.get("averageDaysOnMarket"),
            "median_days_on_market": sale.get("medianDaysOnMarket"),
            "total_listings": sale.get("totalListings"),
            "new_listings": sale.get("newListings")
        },
        "by_property_type": sale.get("dataByPropertyType", []),
        "by_bedrooms": sale.get("dataByBedrooms", []),
        "history": sale.get("history", {})
    }

@app.get("/api/market/rentals")
async def get_rental_market(zip_code: str = Query(...)):
    """
    Returns medianRent and medianRentPerSquareFoot for Studio, 1BR, 2BR, 3BR, 4BR+ from RentCast Market Data
    """
    data = rentcast_get("/markets", {"zipCode": zip_code})
    if not data:
        return {"success": False, "error": "No market data found"}

    # RentCast structure: rentalData
    rental_data = data.get("rentalData", {})

    rental_snapshot = {
        "studio": {"medianRent": None, "medianRentPerSqFt": None},
        "1br": {"medianRent": None, "medianRentPerSqFt": None},
        "2br": {"medianRent": None, "medianRentPerSqFt": None},
        "3br": {"medianRent": None, "medianRentPerSqFt": None},
        "4br": {"medianRent": None, "medianRentPerSqFt": None},
    }

    for beds, stats in rental_data.get("dataByBedrooms", {}).items():
        if not stats:
            continue
        median_rent = stats.get("medianRent")
        median_psf = stats.get("medianRentPerSquareFoot")

        if beds == "0":
            rental_snapshot["studio"] = {"medianRent": median_rent, "medianRentPerSqFt": median_psf}
        elif beds == "1":
            rental_snapshot["1br"] = {"medianRent": median_rent, "medianRentPerSqFt": median_psf}
        elif beds == "2":
            rental_snapshot["2br"] = {"medianRent": median_rent, "medianRentPerSqFt": median_psf}
        elif beds == "3":
            rental_snapshot["3br"] = {"medianRent": median_rent, "medianRentPerSqFt": median_psf}
        elif beds == "4":
            rental_snapshot["4br"] = {"medianRent": median_rent, "medianRentPerSqFt": median_psf}

    return {
        "success": True,
        "zip_code": zip_code,
        "rentalSnapshot": rental_snapshot
    }

@app.get("/api/market/rentals/by-bedrooms")
async def get_rental_market_by_bedrooms(zip_code: str = Query(...)):
    """
    Returns rental market data by bedroom count with detailed statistics
    This is the main endpoint used by the frontend for rental market analysis
    """
    data = rentcast_get("/markets", {"zipCode": zip_code})
    
    if data is None:
        return {"success": False, "error": f"Market data not found for ZIP code {zip_code}"}
    
    rental_data = data.get("rentalData", {})
    
    if not rental_data:
        return {"success": False, "error": f"No rental data available for ZIP code {zip_code}"}
    
    # Handle dataByBedrooms - rental data uses dict format (unlike sale data which uses list)
    by_bedrooms_raw = rental_data.get("dataByBedrooms", {})
    by_bedrooms_list = []
    
    # Rental dataByBedrooms is a dict with bedroom count as keys
    if isinstance(by_bedrooms_raw, dict):
        for bedrooms_str, stats in by_bedrooms_raw.items():
            if not stats or not isinstance(stats, dict):
                continue
            # Convert bedroom string to int, handle "0" as studio
            try:
                bedrooms_int = int(bedrooms_str) if bedrooms_str and str(bedrooms_str).isdigit() else None
            except (ValueError, TypeError):
                bedrooms_int = None
            
            bedroom_item = {
                "bedrooms": bedrooms_int,
                "averageRent": stats.get("averageRent"),
                "medianRent": stats.get("medianRent"),
                "minRent": stats.get("minRent"),
                "maxRent": stats.get("maxRent"),
                "averageRentPerSquareFoot": stats.get("averageRentPerSquareFoot"),
                "medianRentPerSquareFoot": stats.get("medianRentPerSquareFoot"),
                "averageDaysOnMarket": stats.get("averageDaysOnMarket"),
                "medianDaysOnMarket": stats.get("medianDaysOnMarket"),
                "totalListings": stats.get("totalListings") or stats.get("numberOfListings"),
                "newListings": stats.get("newListings")
            }
            by_bedrooms_list.append(bedroom_item)
    elif isinstance(by_bedrooms_raw, list):
        # Handle case where it might be a list (like sale data)
        by_bedrooms_list = by_bedrooms_raw
    else:
        by_bedrooms_list = []
    
    # Sort by bedrooms (handle None values)
    by_bedrooms_list.sort(key=lambda x: x.get("bedrooms") if x.get("bedrooms") is not None else -1)

    return {
        "success": True,
        "zip_code": zip_code,
        "summary": {
            "last_updated": rental_data.get("lastUpdatedDate"),
            "total_listings": rental_data.get("totalListings"),
            "median_rent": rental_data.get("medianRent"),
            "average_rent": rental_data.get("averageRent")
        },
        "by_bedrooms": by_bedrooms_list
    }

@app.get("/api/listings/rentals")
async def get_rental_listings(zip_code: str = Query(...), limit: int = 10, offset: int = 0):
    """
    Returns active rental listings from RentCast
    Simplified format for frontend display
    """
    listings = rentcast_get(
        "/listings/rental/long-term",
        {
            "zipCode": zip_code,
            "status": "Active",
            "limit": limit,
            "offset": offset
        }
    )

    if listings is None:
        return {"success": False, "error": "No rental listings found"}

    # Ensure listings is a list
    if not isinstance(listings, list):
        listings = [listings] if listings else []

    # Extract only fields needed for frontend display
    simplified = [
        {
            "id": item.get("id"),
            "address": item.get("formattedAddress"),
            "rent": item.get("rent"),
            "bedrooms": item.get("bedrooms"),
            "bathrooms": item.get("bathrooms"),
            "sqft": item.get("squareFootage"),
            "status": item.get("status"),
            "last_seen": item.get("lastSeenDate")
        }
        for item in listings
    ]

    return {"success": True, "listings": simplified, "limit": limit, "offset": offset}

# -----------------------
# HEALTH
# -----------------------
@app.get("/api/test")
async def test():
    return {"status": "ok", "provider": "RentCast"}
