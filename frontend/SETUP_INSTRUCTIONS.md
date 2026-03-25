# SQE Revision App - Frontend Setup & Deployment

## Prerequisites

- Node.js 16.x or higher
- npm or yarn package manager
- Backend API running at `http://localhost:8000`

## Quick Start (Development)

### 1. Install Dependencies
```bash
cd /sessions/charming-zen-heisenberg/sqe-app/frontend
npm install
```

### 2. Start Development Server
```bash
npm run dev
```

The app will be available at `http://localhost:5173` with automatic hot reload.

### 3. Open in Browser
Visit: `http://localhost:5173`

The Vite dev server automatically proxies `/api` calls to your backend at `http://localhost:8000`.

## Production Build

### Build for Production
```bash
npm run build
```

This creates an optimized build in the `dist/` directory (~150KB gzipped).

### Preview Production Build Locally
```bash
npm run preview
```

### Deploy to Production

1. **Static Hosting (Recommended)**
   - Deploy the `dist/` folder to any static host (Vercel, Netlify, S3, GitHub Pages)
   - Update the API proxy URL in `vite.config.js` to point to your production backend

2. **Update API Proxy**
   
   Edit `vite.config.js`:
   ```javascript
   // Development (already set)
   target: 'http://localhost:8000'
   
   // Production (update this):
   target: 'https://api.yourdomain.com'
   ```

3. **Environment-based Configuration (Optional)**
   
   Create `.env` file:
   ```
   VITE_API_URL=http://localhost:8000
   ```
   
   Use in your code:
   ```javascript
   const API_BASE = import.meta.env.VITE_API_URL || '/api'
   ```

## Project Structure

```
frontend/
├── package.json              # Dependencies & scripts
├── vite.config.js            # Vite configuration
├── index.html                # HTML entry point
├── src/
│   ├── main.jsx              # React mount point
│   ├── App.jsx               # Main app shell
│   ├── api.js                # API layer
│   ├── theme.css             # Global styles
│   └── components/
│       ├── Dashboard.jsx      # Dashboard view
│       ├── StudyView.jsx      # Study session
│       ├── QuestionCard.jsx   # Question UI
│       ├── BrowseView.jsx     # Browse questions
│       └── ImportView.jsx     # Import interface
└── dist/                     # Production build (after npm run build)
```

## Configuration

### API Endpoint
The app proxies all `/api` calls to the backend. Configure in `vite.config.js`:

```javascript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',  // Change this for production
      changeOrigin: true
    }
  }
}
```

### Theme Customization
Edit `src/theme.css` to customize colors:

```css
:root {
  --accent: #8b5cf6;        /* Change primary color */
  --bg-primary: #09090b;    /* Change background */
  --text-primary: #fafafa;  /* Change text color */
  /* ... etc */
}
```

### Browser Support
Modern browsers (Chrome 90+, Firefox 88+, Safari 14+, Edge 90+).

## Features

### Views

1. **Dashboard**
   - Welcome greeting with CTA
   - 6 key stat cards
   - Quick action buttons
   - Topic breakdown chart
   - Daily activity chart
   - Weak topics section

2. **Study Mode**
   - Question review sessions
   - Progress tracking
   - SM-2 spaced repetition
   - Session statistics
   - Multiple study modes (Due, Weak, Incorrect, Random)

3. **Browse**
   - Full-text search
   - Tag/topic filtering
   - Bookmarked-only toggle
   - Expandable question details

4. **Import**
   - JSON import interface
   - Format validation
   - Import statistics
   - Example templates

### Features

- Dark/Light mode toggle (localStorage persistence)
- Keyboard shortcuts (D, S, B, I, T)
- Responsive design (mobile-friendly)
- Beautiful animations (200ms)
- Icon library (Lucide React)
- Charts (Recharts)
- No authentication required

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| react | ^18.2.0 | UI framework |
| react-dom | ^18.2.0 | DOM rendering |
| lucide-react | ^0.263.1 | Icons |
| recharts | ^2.10.3 | Charts |
| vite | ^5.0.8 | Build tool |
| @vitejs/plugin-react | ^4.2.1 | React plugin |

All dependencies are specified in `package.json`.

## Performance

- Bundle size: ~150KB gzipped (production)
- No runtime overhead from theming (CSS variables)
- Efficient chart rendering
- Optimized images (SVG icons)
- Code splitting via Vite

## Troubleshooting

### Port Already in Use
```bash
# Vite uses port 5173 by default
# To use a different port:
npm run dev -- --port 3000
```

### API Connection Failed
1. Ensure backend is running at `http://localhost:8000`
2. Check browser console for CORS errors
3. Verify proxy configuration in `vite.config.js`

### CSS Not Loading
- Clear browser cache (Ctrl+Shift+Delete)
- Check that `theme.css` is imported in `src/main.jsx`
- Verify all `.css` files are present in component directories

### Charts Not Showing
- Check that `daily_progress` and `topic_breakdown` are returned from backend
- Verify recharts is installed: `npm list recharts`

### Icons Missing
- Verify lucide-react is installed: `npm list lucide-react`
- Check that icons are imported correctly in components

## Environment Variables

Optional: Create `.env` file for environment-specific configuration:

```
# .env.development
VITE_API_URL=http://localhost:8000

# .env.production
VITE_API_URL=https://api.production.com
```

## Testing

To run tests (if configured):
```bash
npm run test          # Run tests
npm run test:watch   # Watch mode
npm run test:ui      # UI mode
```

Currently, no tests are configured. To add:
```bash
npm install --save-dev vitest @testing-library/react @testing-library/jest-dom
```

## Development Tips

### Hot Module Replacement (HMR)
Changes to components automatically reload in the browser without losing state.

### Debug Mode
Open browser DevTools (F12) to inspect React component tree and styles.

### API Inspection
Network tab shows all API calls. Check responses and status codes.

### Theme Testing
Press `T` to toggle between dark/light mode. Preference is saved to localStorage.

## Deployment Checklist

- [ ] Run `npm run build` and verify no errors
- [ ] Test production build locally with `npm run preview`
- [ ] Update API URL in `vite.config.js` for production
- [ ] Create `.env.production` if using env variables
- [ ] Deploy `dist/` folder to hosting provider
- [ ] Test all pages work in production
- [ ] Check API endpoints are accessible
- [ ] Verify charts render correctly
- [ ] Test dark/light mode switching
- [ ] Check responsive design on mobile
- [ ] Test keyboard shortcuts
- [ ] Verify all icons load correctly

## Support

For issues or questions:
1. Check the README.md
2. Check the QUICKSTART.md
3. Review FILE_MANIFEST.txt for component documentation
4. Check browser console for errors
5. Verify backend API is running and accessible

## Next Steps

1. Install dependencies: `npm install`
2. Start dev server: `npm run dev`
3. Visit `http://localhost:5173`
4. Verify all views and features work
5. Build for production when ready: `npm run build`

---

Happy revising! 🚀
