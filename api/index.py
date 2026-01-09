"""
Vercel serverless function handler for FastAPI
This file is required for Vercel deployment
"""
import sys
import os

# Add project root to Python path for imports
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

try:
    from mangum import Mangum
    from backend.main import app
    
    # Create ASGI handler for Vercel serverless functions
    handler = Mangum(app, lifespan="off")
except ImportError as e:
    # Fallback if imports fail - useful for debugging
    print(f"Import error: {e}")
    raise
except Exception as e:
    # Handle any other initialization errors
    print(f"Initialization error: {e}")
    raise
