# RentCast Property Dashboard

A full-stack property dashboard application built with FastAPI (backend) and vanilla JavaScript (frontend), deployed on Vercel.

## 🚀 Quick Start

### Local Development

1. **Backend Setup**
   ```bash
   # Create virtual environment
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Set environment variable
   echo "RENTCAST_API_KEY=your_key_here" > .env
   
   # Run backend
   uvicorn backend.main:app --reload
   ```

2. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

### Vercel Deployment

See [VERCEL_DEPLOYMENT.md](./VERCEL_DEPLOYMENT.md) for detailed deployment instructions.

**Quick Deploy:**
1. Push code to GitHub
2. Import project on Vercel
3. Add `RENTCAST_API_KEY` environment variable
4. Deploy!

## 📁 Project Structure

```
├── api/
│   └── index.py              # Vercel serverless function handler
├── backend/
│   ├── main.py               # FastAPI application
│   ├── config.py             # Configuration (for testing)
│   ├── api_tester.py         # API testing utilities
│   └── testdata.py           # Test data utilities
├── frontend/
│   ├── src/
│   │   └── index.html        # Main frontend application
│   ├── dist/                 # Build output (generated)
│   ├── package.json
│   └── vite.config.js
├── vercel.json               # Vercel configuration
├── requirements.txt          # Python dependencies
└── .vercelignore            # Files to ignore on Vercel
```

## 🛠️ Features

- **Property Search**: Search properties by address
- **Property Details**: View comprehensive property information
- **Rental Market Data**: View rental market statistics by bedroom count
- **Rental Listings**: Browse active rental listings by ZIP code
- **Sale Market Data**: View sale market statistics

## 🔑 Environment Variables

- `RENTCAST_API_KEY` (Required): Your RentCast API key

## 📚 API Endpoints

- `GET /api/test` - Health check
- `GET /api/property?address=...` - Get property details
- `GET /api/listings?zip_code=...` - Get property listings
- `GET /api/market?zip_code=...` - Get sale market data
- `GET /api/market/rentals/by-bedrooms?zip_code=...` - Get rental market data by bedrooms
- `GET /api/listings/rentals?zip_code=...` - Get rental listings

## 🧪 Testing

```bash
# Test backend API
python -m pytest

# Test API manually
python backend/testdata.py
```

## 📝 Documentation

- [Vercel Deployment Guide](./VERCEL_DEPLOYMENT.md)
- [Deployment Checklist](./DEPLOYMENT_CHECKLIST.md)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is private and proprietary.

## 🆘 Support

For issues or questions:
1. Check the [Deployment Checklist](./DEPLOYMENT_CHECKLIST.md)
2. Review Vercel logs
3. Check API endpoint responses
4. Verify environment variables

---

Built with ❤️ using FastAPI, Vite, and RentCast API
