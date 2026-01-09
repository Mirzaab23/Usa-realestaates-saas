# Vercel Deployment Checklist

Use this checklist to ensure everything is ready for deployment.

## ✅ Pre-Deployment Checks

### Backend Configuration
- [x] `api/index.py` created with Mangum handler
- [x] `requirements.txt` includes all dependencies including `mangum`
- [x] FastAPI app configured with CORS
- [x] Environment variables handled correctly
- [x] Error handling in place

### Frontend Configuration
- [x] `vite.config.js` updated (React plugin removed)
- [x] `package.json` updated (React dependencies removed, vercel-build script added)
- [x] API base URL set to `window.location.origin` for production
- [x] Build command configured (`vite build`)

### Vercel Configuration
- [x] `vercel.json` configured for monorepo
- [x] Routes configured for API (`/api/*`) and static files
- [x] Builds configured for Python and Node.js
- [x] `.vercelignore` created

### Files
- [x] `.gitignore` updated
- [x] `VERCEL_DEPLOYMENT.md` created with instructions
- [x] No test/unused files in deployment

## 🔑 Environment Variables Required

Before deploying, ensure you have:

1. **RENTCAST_API_KEY**
   - Required: Yes
   - Description: Your RentCast API key
   - Where to get it: RentCast Dashboard
   - Where to set: Vercel Dashboard → Project Settings → Environment Variables

## 📝 Deployment Steps

1. **Commit all changes**
   ```bash
   git add .
   git commit -m "Ready for Vercel deployment"
   git push origin main
   ```

2. **Set Environment Variable on Vercel**
   - Go to Vercel Dashboard
   - Select your project (or create new)
   - Go to Settings → Environment Variables
   - Add: `RENTCAST_API_KEY` = `your_key_here`
   - Apply to: Production, Preview, Development

3. **Deploy**
   - If using GitHub: Push will trigger auto-deployment
   - If using CLI: Run `vercel --prod`

4. **Verify Deployment**
   - Test API: `https://your-app.vercel.app/api/test`
   - Test Frontend: Visit `https://your-app.vercel.app`
   - Test Property Search functionality

## 🧪 Post-Deployment Testing

### API Endpoints to Test
- [ ] `GET /api/test` - Should return `{"status": "ok", "provider": "RentCast"}`
- [ ] `GET /api/property?address=...` - Should return property data
- [ ] `GET /api/market/rentals/by-bedrooms?zip_code=...` - Should return rental market data
- [ ] `GET /api/listings/rentals?zip_code=...` - Should return rental listings

### Frontend to Test
- [ ] Page loads correctly
- [ ] Property search works
- [ ] Rental market data displays
- [ ] Rental listings display
- [ ] No console errors

## 🐛 Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| 500 errors on API | Check `RENTCAST_API_KEY` is set in Vercel environment variables |
| Frontend can't connect to API | Verify API routes are working, check CORS settings |
| Build fails | Check `requirements.txt` and `package.json` dependencies |
| Static files 404 | Verify `frontend/dist/` exists after build, check `vercel.json` routes |
| Import errors | Check Python path in `api/index.py` |

## 📊 Monitoring

After deployment:
- Check Vercel Function Logs for errors
- Monitor API response times
- Check error rates in Vercel Analytics
- Test all endpoints regularly

## 🔄 Updating After Deployment

1. Make changes to code
2. Commit and push to Git
3. Vercel automatically redeploys
4. Test the new deployment
5. Monitor for errors

---

**Ready to deploy?** Follow the steps in `VERCEL_DEPLOYMENT.md`
