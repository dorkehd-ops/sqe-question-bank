# Quick Start Guide

## Get Started in 3 Steps

### 1. Install Dependencies
```bash
cd frontend
npm install
```

### 2. Start Development Server
```bash
npm run dev
```

Visit `http://localhost:5173` in your browser.

### 3. Make Sure Backend is Running
The app expects a backend API at `http://localhost:8000` (proxied as `/api`).

Ensure your backend is running before starting the frontend!

## What You Get

### Dashboard View
- Welcome greeting with personalized greeting
- Key stats: Total Questions, Due Today, Learned, New, Accuracy, Streak
- Topic breakdown chart showing accuracy by topic
- Daily activity line chart
- Weak topics highlighted for focused revision
- Quick action buttons to start different study modes

### Study View
- Progress bar showing position in session
- Beautiful question card with three states:
  1. **Unanswered**: Select an option and click "Reveal Answer"
  2. **Answered**: See if correct/incorrect, read explanation
  3. **Rating**: Rate difficulty (Again, Hard, Good, Easy) for spaced repetition
- Session stats (correct, incorrect, streak)
- Session summary with accuracy % when complete

### Browse View
- Full-text search across all questions
- Filter by topic/tag
- Toggle "Bookmarked only" view
- Click to expand and see full question, options, and explanation
- Bookmark questions for later

### Import View
- Paste JSON array of questions
- Example format with all required/optional fields
- One-click import with success feedback
- Shows import stats (imported count, duplicates, errors)

## Keyboard Shortcuts

Press these keys to navigate:
- **D** → Dashboard
- **S** → Study
- **B** → Browse
- **I** → Import
- **T** → Toggle dark/light mode

## Theme Persistence

Your dark/light mode preference is saved to localStorage automatically.

## Features

✅ Dark mode by default
✅ Smooth animations (200ms transitions)
✅ Responsive design (mobile-friendly)
✅ Lucide icons throughout
✅ Recharts for dashboard visualizations
✅ SM-2 spaced repetition integration
✅ No login required
✅ Keyboard shortcuts
✅ Beautiful gradients and shadows

## File Structure

```
src/
├── App.jsx              # Main shell, navigation, theme
├── api.js               # API fetch wrappers
├── theme.css            # Global styles + variables
├── main.jsx             # React entry point
│
└── components/
    ├── Dashboard.jsx    # Stats, charts, quick actions
    ├── StudyView.jsx    # Session with progress tracking
    ├── QuestionCard.jsx # Question UI (3 states)
    ├── BrowseView.jsx   # Search + filter
    └── ImportView.jsx   # JSON import
```

Each component has its own `.css` file for scoped styling.

## Styling System

All colors use CSS custom properties (--color-name) defined in `theme.css`.

### Light Mode
To enable light mode by default, set this in localStorage:
```javascript
localStorage.setItem('theme-mode', 'light')
```

Or click the theme toggle (sun/moon icon) in the navbar.

### Colors
Dark mode uses:
- Backgrounds: #09090b → #18181b
- Text: #fafafa
- Accent: #8b5cf6 (violet)
- Success: #22c55e (green)
- Danger: #ef4444 (red)
- Warning: #f59e0b (amber)

Light mode inverts these for readability.

## API Endpoints Used

The frontend makes calls to these backend endpoints:

```
GET  /api/dashboard
GET  /api/questions?mode=due|weak|incorrect|random&tag=X
GET  /api/questions/{id}
POST /api/questions/{id}/review (with quality: 0|2|3|5)
PUT  /api/questions/{id}/bookmark
GET  /api/tags
POST /api/import-json
```

See `src/api.js` for the fetch wrapper implementations.

## Troubleshooting

**Q: Blank page?**
A: Check browser console for errors. Ensure backend is running at `localhost:8000`.

**Q: API calls failing?**
A: Make sure `/api` proxy is set up correctly in `vite.config.js` and backend is accessible.

**Q: Charts not showing?**
A: Recharts needs data from the dashboard endpoint. Check that `daily_progress` and `topic_breakdown` arrays are being returned.

**Q: Icons missing?**
A: Lucide-react should load automatically. Check npm packages are installed (`npm install`).

## Next Steps

1. Run `npm run build` to create a production build in `dist/`
2. Deploy the `dist/` folder to your web server
3. Update the API proxy URL in `vite.config.js` if deploying to production
4. Customize colors by editing CSS variables in `src/theme.css`

---

Built with React 18, Vite 5, and a passion for beautiful UI! 🚀
