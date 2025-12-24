# Instructions for deploying to Vercel

1. In the Vercel dashboard, select "Add New Project" and import your GitHub repo.
2. When prompted for the project root, select the `frontend` folder.
3. Set the build command to:
   npm run build
4. Set the output directory to:
   dist
5. If your backend is deployed elsewhere, update the API URL in your frontend code to point to the live backend URL.
6. Deploy!

# If you need to use environment variables in your frontend, add them in the Vercel dashboard under Project Settings > Environment Variables.
