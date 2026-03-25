# SQE Revision App - Frontend

A beautiful, polished React (Vite) frontend for the SQE Solicitors Qualifying Exam question bank revision app.

## Features

- **Dashboard**: Overview of your progress with stats, charts, and quick actions
- **Study Mode**: Clean, focused question review with SM-2 spaced repetition
- **Browse**: Search and filter questions with expandable details
- **Import**: Add questions via JSON paste
- **Dark/Light Mode**: Elegant theme toggle with localStorage persistence
- **Responsive Design**: Mobile-friendly layout
- **Charts**: Daily activity and topic performance visualization with Recharts

## Setup

### Prerequisites
- Node.js 16+
- Backend API running at `http://localhost:8000`

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
npm run dev
```

The app will be available at `http://localhost:5173` with API proxy to `http://localhost:8000`.

### Build

```bash
npm run build
```

## Architecture

### Components

- **App.jsx**: Main app shell, navigation, theme management
- **Dashboard.jsx**: Overview with stats, charts, and quick actions
- **StudyView.jsx**: Question review session with progress tracking
- **QuestionCard.jsx**: Core UI for answering questions (3 states: unanswered, answered, rated)
- **BrowseView.jsx**: Search and filter questions in expandable list
- **ImportView.jsx**: JSON import interface with format guide

### Styling

- **theme.css**: Global styles, CSS variables (dark/light mode), typography
- **Component.css**: Component-specific styles with consistent spacing/animations

All styles use CSS custom properties for theming, enabling smooth dark/light mode switching.

### API

The `api.js` module provides fetch wrappers for all backend endpoints:

```javascript
// Dashboard
getDashboard()

// Questions
getQuestions(params)      // mode, tag, bookmarked, search, limit
getQuestion(id)
reviewQuestion(id, quality)  // quality: 0|2|3|5
toggleBookmark(id)

// Tags & Sources
getTags()
getSources()

// Import/Export
importQuestions(questions)
exportQuestions()
```

## Design System

### Colors (Dark Mode Default)

- **Background**: #09090b (zinc-950)
- **Cards**: #18181b (zinc-900)
- **Borders**: #27272a (zinc-800)
- **Text**: #fafafa (zinc-50)
- **Muted**: #a1a1aa (zinc-400)
- **Accent**: #8b5cf6 (violet-500)
- **Success**: #22c55e (green-500)
- **Danger**: #ef4444 (red-500)
- **Warning**: #f59e0b (amber-500)
- **Info**: #3b82f6 (blue-500)

### Typography

- **Font**: Inter from Google Fonts
- **Scale**: 16px base with 1.2-1.5 line heights
- **Weights**: 400, 500, 600, 700

### Spacing

- **Grid**: 8px base unit (8, 16, 24, 32, 48, 64px)
- **Border Radius**: 12px (cards), 8px (buttons/inputs)
- **Shadows**: Subtle, layered for depth

### Interactions

- **Transitions**: 200ms ease on all interactive elements
- **Focus States**: 2px outline with accent color
- **Loading**: Skeleton screens and spinners
- **Animations**: Fade-in, spin, pulse

## Keyboard Shortcuts

- **D**: Dashboard
- **S**: Study
- **B**: Browse
- **I**: Import
- **T**: Toggle theme

## File Structure

```
frontend/
├── package.json
├── vite.config.js
├── index.html
├── src/
│   ├── main.jsx
│   ├── App.jsx
│   ├── App.css
│   ├── api.js
│   ├── theme.css
│   └── components/
│       ├── Dashboard.jsx
│       ├── Dashboard.css
│       ├── StudyView.jsx
│       ├── StudyView.css
│       ├── QuestionCard.jsx
│       ├── QuestionCard.css
│       ├── BrowseView.jsx
│       ├── BrowseView.css
│       ├── ImportView.jsx
│       └── ImportView.css
```

## Dependencies

- **React 18.2**: UI framework
- **Vite 5**: Build tool
- **Lucide React**: Icon library
- **Recharts 2.10**: Chart library

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers

## Notes

- Dark mode is enabled by default and stored in localStorage
- All API calls proxy through `/api` to `localhost:8000` in development
- Images and complex layouts are responsive via CSS Grid/Flexbox
- Charts adjust to container size dynamically
