# Vercel Deployment Guide

This project is configured for deployment on Vercel with both backend (FastAPI) and frontend (Vite/HTML).

## 📋 Prerequisites

1. A Vercel account ([sign up here](https://vercel.com/signup))
2. Git repository (GitHub, GitLab, or Bitbucket)
3. RentCast API key

## 🚀 Deployment Steps

### Option 1: Deploy via Vercel Dashboard (Recommended)

1. **Push your code to GitHub/GitLab/Bitbucket**
   ```bash
   git add .
   git commit -m "Prepare for Vercel deployment"
   git push origin main
   ```

2. **Import Project on Vercel**
   - Go to [Vercel Dashboard](https://vercel.com/dashboard)
   - Click "Add New Project"
   - Import your Git repository
   - Vercel will automatically detect the `vercel.json` configuration

3. **Configure Environment Variables**
   - In Project Settings → Environment Variables
   - Add the following:
     ```
     RENTCAST_API_KEY=your_rentcast_api_key_here
     ```
   - Make sure to add it for all environments (Production, Preview, Development)

4. **Deploy**
   - Click "Deploy"
   - Wait for the build to complete
   - Your app will be live at `https://your-project.vercel.app`

### Option 2: Deploy via Vercel CLI

1. **Install Vercel CLI**
   ```bash
   npm i -g vercel
   ```

2. **Login to Vercel**
   ```bash
   vercel login
   ```

3. **Set Environment Variables**
   ```bash
   vercel env add RENTCAST_API_KEY
   ```
   Enter your API key when prompted.

4. **Deploy**
   ```bash
   vercel
   ```
   For production deployment:
   ```bash
   vercel --prod
   ```

## 📁 Project Structure

```
├── api/
│   └── index.py          # Vercel serverless function handler
├── backend/
│   └── main.py           # FastAPI application
├── frontend/
│   ├── src/
│   │   └── index.html    # Main frontend file
│   ├── package.json
│   └── vite.config.js
├── vercel.json           # Vercel configuration
├── requirements.txt      # Python dependencies
└── .vercelignore        # Files to ignore during deployment
```

## 🔧 Configuration Files

### vercel.json
- Routes `/api/*` requests to the FastAPI backend
- Serves static files from `frontend/dist/`
- Configures builds for both Python and Node.js

### api/index.py
- ASGI adapter using Mangum for FastAPI
- Handles all API routes

### Frontend
- Automatically uses `window.location.origin` for API calls
- Works in both development and production

## 🌍 Environment Variables

Required environment variable:
- `RENTCAST_API_KEY` - Your RentCast API key

To add environment variables:
1. Go to Vercel Dashboard → Your Project → Settings → Environment Variables
2. Add the variable with the appropriate scope (Production, Preview, Development)
3. Redeploy if the app is already deployed

## 🔍 Testing the Deployment

1. **Test the API**
   ```
   https://your-project.vercel.app/api/test
   ```
   Should return: `{"status": "ok", "provider": "RentCast"}`

2. **Test a Property Search**
   ```
   https://your-project.vercel.app/api/property?address=5500%20Grand%20Lake%20Dr,%20San%20Antonio,%20TX%2078244
   ```

3. **Test Frontend**
   - Visit `https://your-project.vercel.app`
   - Try searching for a property address

## 🐛 Troubleshooting

### API returns 500 errors
- Check that `RENTCAST_API_KEY` is set in Vercel environment variables
- Verify the API key is valid
- Check Vercel function logs for detailed error messages

### Frontend can't connect to API
- Verify the API routes are working (test `/api/test`)
- Check browser console for CORS errors
- Ensure API_BASE_URL is set correctly (should be `window.location.origin`)

### Build fails
- Check that all dependencies are in `requirements.txt`
- Verify `package.json` has correct build script
- Check Vercel build logs for specific errors

### Static files not loading
- Verify `frontend/dist/` directory exists after build
- Check `vercel.json` routes configuration
- Ensure file paths are correct

## 📝 Important Notes

1. **Python Dependencies**: All Python packages must be listed in `requirements.txt`
2. **Node Dependencies**: Frontend dependencies are in `frontend/package.json`
3. **Build Time**: First deployment may take longer as Vercel installs dependencies
4. **Cold Starts**: Serverless functions may have a cold start delay on first request
5. **File Size Limits**: Keep individual files under 50MB

## 🔄 Updating the Deployment

Simply push changes to your Git repository:
```bash
git add .
git commit -m "Update application"
git push origin main
```

Vercel will automatically trigger a new deployment.

## 📚 Additional Resources

- [Vercel Documentation](https://vercel.com/docs)
- [FastAPI on Vercel](https://vercel.com/docs/concepts/functions/serverless-functions/runtimes/python)
- [Vite Deployment](https://vitejs.dev/guide/static-deploy.html)

## 🆘 Support

If you encounter issues:
1. Check Vercel deployment logs
2. Review function logs in Vercel dashboard
3. Verify all environment variables are set
4. Test API endpoints individually
5. Check browser console for frontend errors
