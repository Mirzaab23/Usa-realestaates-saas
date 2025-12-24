from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import requests
import os

load_dotenv()

app = FastAPI()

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
SMARTY_AUTH_ID = os.getenv("SMARTY_AUTH_ID")
SMARTY_AUTH_TOKEN = os.getenv("SMARTY_AUTH_TOKEN")

if not SMARTY_AUTH_ID or not SMARTY_AUTH_TOKEN:
    raise RuntimeError("Smarty credentials missing")

SMARTY_BASE = "https://us-enrichment.api.smarty.com/lookup/search"

# -----------------------
# HELPERS
# -----------------------
def parse_address(address: str):
    parts = [p.strip() for p in address.split(",")]
    if len(parts) < 3:
        return None

    street = parts[0]
    city = parts[1]
    state_zip = parts[2].split()

    if len(state_zip) < 1:
        return None

    state = state_zip[0]
    zipcode = state_zip[1] if len(state_zip) > 1 else ""

    return {
        "street": street,
        "city": city,
        "state": state,
        "zipcode": zipcode
    }


def smarty_get(dataset, params):
    url = f"{SMARTY_BASE}/{dataset}"
    params = params.copy()
    params["auth-id"] = SMARTY_AUTH_ID
    params["auth-token"] = SMARTY_AUTH_TOKEN
    params["license"] = "us-property-data-principal-cloud"
    params["features"] = "financial"
    try:
        res = requests.get(
            url,
            params=params,
            timeout=10
        )
        res.raise_for_status()
        return res.json()
    except Exception as e:
        return {"error": str(e)}


def get_attr(attrs, key):
    value = attrs.get(key)
    return value if value not in [None, "", 0] else "API failed"


def fmt_currency(v):
    try:
        return f"${float(v):,.2f}"
    except:
        return "API failed"


def fmt_int(v):
    try:
        return f"{int(v):,}"
    except:
        return "API failed"

# -----------------------
# MAIN ENDPOINT
# -----------------------
@app.get("/api/property")
def get_property(address: str):
    response = {
        "success": False,
        "address": address,
        "section8": {},
        "property_info": {},
        "errors": [],
        "warnings": []
    }
    parsed = parse_address(address)
    if not parsed:
        response["errors"].append("Invalid address format")
        return response
    params = {
        "street": parsed["street"],
        "city": parsed["city"],
        "state": parsed["state"],
        "zipcode": parsed["zipcode"]
    }
    data = smarty_get("property/principal", params)
    if isinstance(data, dict) and "error" in data:
        response["errors"].append("Property API failed")
        return response
    if not isinstance(data, list) or not data:
        response["errors"].append("No property data found")
        return response
    # Pass through the raw API response for frontend rendering
    response["raw"] = data
    # Extract attributes for UI
    attrs = data[0].get("attributes", {})
    response["property_info"] = {
        "bedrooms": attrs.get("bedrooms", "-"),
        "bath": attrs.get("bathrooms_total", attrs.get("bathrooms", "-")),
        "property_apn": attrs.get("parcel_raw_number", "-"),
        "year_built": attrs.get("year_built", "-"),
        "property_square_feet": attrs.get("lot_sqft", attrs.get("lot_size_sqft", "-")),
        "building_square_feet": attrs.get("building_sqft", "-"),
        "assessed_value": attrs.get("assessed_value", "-"),
        "market_value": attrs.get("total_market_value", attrs.get("market_value", "-")),
        "tax_amount": attrs.get("tax_billed_amount", "-"),
        "last_sale": attrs.get("assessor_last_update", attrs.get("last_sale_date", "-")),
        "tax_rate_code": attrs.get("tax_rate_area", "-"),
        "fireplace": attrs.get("fireplace", "-"),
    }
    # Section 8 rent estimation
    try:
        mv = float(response["property_info"]["market_value"])
        monthly = (mv * 0.005) / 12
        response["section8"] = {
            "studio": f"${monthly * 0.7:,.2f}",
            "1_bedroom": f"${monthly * 0.85:,.2f}",
            "2_bedrooms": f"${monthly:,.2f}",
            "3_bedrooms": f"${monthly * 1.2:,.2f}",
            "4_bedrooms": f"${monthly * 1.4:,.2f}",
            "source": "Estimated"
        }
    except:
        response["section8"] = {
            "studio": "API failed",
            "1_bedroom": "API failed",
            "2_bedrooms": "API failed",
            "3_bedrooms": "API failed",
            "4_bedrooms": "API failed",
            "source": "Estimation failed"
        }
    response["success"] = True
    return response


# -----------------------
# HEALTH CHECK
# -----------------------
@app.get("/api/test")
def test():
    return {"status": "ok"}


@app.get("/")
def root():
    return {
        "message": "Property Dashboard API",
        "endpoint": "/api/property?address="
    }
