import requests
import json
from datetime import datetime
from tabulate import tabulate
import pandas as pd
from backend.config import Config

class RentCastAPITester:
    def __init__(self):
        self.base_url = Config.BASE_URL
        self.headers = Config.HEADERS
        
    def make_request(self, endpoint, params=None):
        """Make API request with error handling"""
        url = f"{self.base_url}/{endpoint}"
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as err:
            print(f"❌ HTTP Error: {err}")
            print(f"Response: {response.text if 'response' in locals() else 'No response'}")
            return None
        except Exception as e:
            print(f"❌ Error making request to {endpoint}: {e}")
            return None
    
    def test_property_search(self, address=None, city=None, state=None):
        """Test property search endpoint"""
        print("\n" + "="*60)
        print("🏠 TESTING PROPERTY SEARCH ENDPOINT")
        print("="*60)
        
        params = {
            "address": address or Config.TEST_ADDRESS,
            "city": city or Config.TEST_CITY,
            "state": state or Config.TEST_STATE
        }
        
        data = self.make_request("properties", params)
        if data:
            print(f"✅ Found {len(data) if isinstance(data, list) else 1} property record(s)")
            print("\n📋 Sample Property Data Structure:")
            
            if isinstance(data, list) and len(data) > 0:
                property_data = data[0]
            elif data:
                property_data = data
            else:
                print("No data returned")
                return
                
            # Display key property information in table format
            property_info = [
                ["Address", f"{property_data.get('formattedAddress', 'N/A')}"],
                ["Property Type", property_data.get('propertyType', 'N/A')],
                ["Bedrooms", property_data.get('bedrooms', 'N/A')],
                ["Bathrooms", property_data.get('bathrooms', 'N/A')],
                ["Square Feet", property_data.get('squareFootage', 'N/A')],
                ["Lot Size", property_data.get('lotSize', 'N/A')],
                ["Year Built", property_data.get('yearBuilt', 'N/A')],
                ["Last Sale Price", f"${property_data.get('lastSalePrice', 'N/A')}" if property_data.get('lastSalePrice') else 'N/A'],
                ["Last Sale Date", property_data.get('lastSaleDate', 'N/A')],
                ["Property Tax", f"${property_data.get('propertyTax', 'N/A')}" if property_data.get('propertyTax') else 'N/A'],
                ["Owner", property_data.get('owner', {}).get('name', 'N/A')],
                ["Owner Type", property_data.get('owner', {}).get('type', 'N/A')]
            ]
            
            print(tabulate(property_info, headers=["Field", "Value"], tablefmt="grid"))
            
            # Save sample to file
            with open('property_sample.json', 'w') as f:
                json.dump(property_data, f, indent=2)
            print(f"\n💾 Full sample saved to 'property_sample.json'")
            
        return data
    
    def test_rent_estimates(self, address=None, city=None, state=None):
        """Test rent valuation endpoint"""
        print("\n" + "="*60)
        print("💰 TESTING RENT ESTIMATES ENDPOINT")
        print("="*60)
        
        params = {
            "address": address or Config.TEST_ADDRESS,
            "city": city or Config.TEST_CITY,
            "state": state or Config.TEST_STATE
        }
        
        data = self.make_request("properties/rent-valuation", params)
        if data:
            print("📊 Rent Estimate Details:")
            
            rent_info = [
                ["Rent Estimate", f"${data.get('rent', 'N/A')}" if data.get('rent') else 'N/A'],
                ["Estimate Low", f"${data.get('rentLow', 'N/A')}" if data.get('rentLow') else 'N/A'],
                ["Estimate High", f"${data.get('rentHigh', 'N/A')}" if data.get('rentHigh') else 'N/A'],
                ["Confidence Score", f"{data.get('confidence', 'N/A')}/10"],
                ["Date of Estimate", data.get('date', 'N/A')]
            ]
            
            print(tabulate(rent_info, headers=["Metric", "Value"], tablefmt="grid"))
            
            # Check for comparable properties
            if 'comparables' in data and data['comparables']:
                print(f"\n📈 Found {len(data['comparables'])} comparable properties")
                
                comps_data = []
                for comp in data['comparables'][:5]:  # Show first 5
                    comps_data.append([
                        comp.get('address', 'N/A'),
                        f"${comp.get('rent', 'N/A')}",
                        comp.get('bedrooms', 'N/A'),
                        comp.get('bathrooms', 'N/A'),
                        f"{comp.get('squareFootage', 'N/A')} sqft",
                        comp.get('distance', 'N/A')
                    ])
                
                print("\nTop Comparable Properties:")
                print(tabulate(comps_data, 
                             headers=["Address", "Rent", "Beds", "Baths", "Size", "Distance (mi)"], 
                             tablefmt="grid"))
            
        return data
    
    def test_market_trends(self, zip_code=None):
        """Test market trends endpoint"""
        print("\n" + "="*60)
        print("📈 TESTING MARKET TRENDS ENDPOINT")
        print("="*60)
        
        zip_code = zip_code or Config.TEST_ZIP_CODE
        endpoint = f"markets/rental/{zip_code}"
        
        data = self.make_request(endpoint)
        if data:
            print(f"📍 Market Data for ZIP Code: {zip_code}")
            
            # Display summary stats
            summary = [
                ["Average Rent", f"${data.get('averageRent', 'N/A')}" if data.get('averageRent') else 'N/A'],
                ["Median Rent", f"${data.get('medianRent', 'N/A')}" if data.get('medianRent') else 'N/A'],
                ["Rent Per SqFt", f"${data.get('averageRentPerSqFt', 'N/A')}" if data.get('averageRentPerSqFt') else 'N/A'],
                ["Number of Listings", data.get('numberOfListings', 'N/A')],
                ["Data Date", data.get('date', 'N/A')]
            ]
            
            print(tabulate(summary, headers=["Market Metric", "Value"], tablefmt="grid"))
            
            # Display by property type if available
            if 'breakdownByPropertyType' in data and data['breakdownByPropertyType']:
                print("\n🏘️  Rent by Property Type:")
                type_data = []
                for prop_type, stats in data['breakdownByPropertyType'].items():
                    type_data.append([
                        prop_type,
                        f"${stats.get('averageRent', 'N/A')}",
                        f"${stats.get('medianRent', 'N/A')}",
                        stats.get('numberOfListings', 'N/A')
                    ])
                
                print(tabulate(type_data, 
                             headers=["Property Type", "Avg Rent", "Median Rent", "Listings"], 
                             tablefmt="grid"))
            
            # Display by bedroom count if available
            if 'breakdownByBedroom' in data and data['breakdownByBedroom']:
                print("\n🛏️  Rent by Bedroom Count:")
                bedroom_data = []
                for beds, stats in data['breakdownByBedroom'].items():
                    if beds != 'null':  # Skip null entries
                        bedroom_data.append([
                            f"{beds} BR",
                            f"${stats.get('averageRent', 'N/A')}",
                            f"${stats.get('medianRent', 'N/A')}",
                            stats.get('numberOfListings', 'N/A')
                        ])
                
                print(tabulate(bedroom_data, 
                             headers=["Bedrooms", "Avg Rent", "Median Rent", "Listings"], 
                             tablefmt="grid"))
            
        return data
    
    def test_active_listings(self, city=None, state=None, limit=10):
        """Test active rental listings endpoint"""
        print("\n" + "="*60)
        print("🏘️ TESTING ACTIVE LISTINGS ENDPOINT")
        print("="*60)
        
        params = {
            "city": city or Config.TEST_CITY,
            "state": state or Config.TEST_STATE,
            "status": "active",
            "limit": limit,
            "type": "for_rent"
        }
        
        data = self.make_request("listings", params)
        if data and isinstance(data, list):
            print(f"✅ Found {len(data)} active rental listings")
            
            # Prepare table data
            listings_data = []
            for i, listing in enumerate(data[:5], 1):  # Show first 5
                listings_data.append([
                    i,
                    listing.get('address', {}).get('line1', 'N/A')[:30],
                    f"${listing.get('price', 'N/A')}",
                    listing.get('property', {}).get('bedrooms', 'N/A'),
                    listing.get('property', {}).get('bathrooms', 'N/A'),
                    f"{listing.get('property', {}).get('squareFootage', 'N/A')}",
                    listing.get('daysOnMarket', 'N/A'),
                    listing.get('listingStatus', 'N/A')
                ])
            
            print("\n📋 Active Rental Listings:")
            print(tabulate(listings_data, 
                         headers=["#", "Address", "Price", "Beds", "Baths", "SqFt", "DOM", "Status"], 
                         tablefmt="grid"))
            
            # Save sample listing
            if data:
                with open('listing_sample.json', 'w') as f:
                    json.dump(data[0], f, indent=2)
                print(f"\n💾 Sample listing saved to 'listing_sample.json'")
            
        return data
    
    def run_comprehensive_test(self, test_address=None, test_city=None, test_state=None, test_zip=None):
        """Run all tests"""
        print("🚀 Starting Comprehensive RentCast API Test")
        print("="*60)
        
        # Validate API key first
        if not Config.API_KEY or Config.API_KEY == "your_api_key_here":
            print("❌ API key not configured. Please update your .env file.")
            print("   RENTCAST_API_KEY=your_actual_api_key_here")
            return
        
        results = {}
        
        # Test endpoints
        results['property'] = self.test_property_search(test_address, test_city, test_state)
        results['rent_estimate'] = self.test_rent_estimates(test_address, test_city, test_state)
        results['market_trends'] = self.test_market_trends(test_zip)
        results['listings'] = self.test_active_listings(test_city, test_state)
        
        # Generate summary report
        self.generate_test_report(results)
        
        return results
    
    def generate_test_report(self, results):
        """Generate a summary test report"""
        print("\n" + "="*60)
        print("📋 TEST SUMMARY REPORT")
        print("="*60)
        
        summary_data = []
        
        # Count successful tests
        successful_tests = sum(1 for key, value in results.items() if value is not None)
        total_tests = len(results)
        
        summary_data.append(["✅ Successful Tests", f"{successful_tests}/{total_tests}"])
        
        # API Usage (approximate)
        api_calls = total_tests  # Each test makes at least 1 API call
        summary_data.append(["📊 API Calls Used", f"~{api_calls} calls"])
        
        # Data categories available
        data_categories = []
        if results.get('property'): data_categories.append("Property Records")
        if results.get('rent_estimate'): data_categories.append("Rent Estimates")
        if results.get('market_trends'): data_categories.append("Market Trends")
        if results.get('listings'): data_categories.append("Active Listings")
        
        summary_data.append(["🗂️  Data Categories", ", ".join(data_categories)])
        
        print(tabulate(summary_data, headers=["Metric", "Value"], tablefmt="grid"))
        
        # Recommendations
        print("\n💡 RECOMMENDATIONS FOR SECTION8PRO-LIKE APPLICATION:")
        print("-" * 50)
        
        recommendations = [
            ["1", "Market Analysis", "Use 'Market Trends' endpoint for area rent standards"],
            ["2", "Property Valuation", "Use 'Rent Estimates' for fair market rent analysis"],
            ["3", "Listing Database", "Use 'Active Listings' to find available properties"],
            ["4", "Owner Info", "Use 'Property Records' for owner contact information"],
            ["5", "Comps Analysis", "Use 'Rent Estimates' comparables for rent justification"]
        ]
        
        print(tabulate(recommendations, headers=["#", "Feature", "RentCast Endpoint"], tablefmt="plain"))