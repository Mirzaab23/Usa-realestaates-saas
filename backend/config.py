import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # Get API key from environment variable
    API_KEY = os.getenv('RENTCAST_API_KEY', '')
    BASE_URL = "https://api.rentcast.io/v1"
    
    # Headers for API requests
    HEADERS = {
        "accept": "application/json",
        "X-Api-Key": API_KEY
    }
    
    # Sample test data
    TEST_ADDRESS = "123 Main St"
    TEST_CITY = "Anytown"
    TEST_STATE = "CA"
    TEST_ZIP_CODE = "90210"
    TEST_PROPERTY_TYPE = "Single Family"
    
    @classmethod
    def validate_api_key(cls):
        if not cls.API_KEY or cls.API_KEY == "your_api_key_here":
            print("⚠️  WARNING: API key not found or using default!")
            print("Please set your RENTCAST_API_KEY in the .env file")
            return False
        return True