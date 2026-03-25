import { useState, useEffect } from 'react'
import { BookOpen, Brain, Compass, Upload, Moon, Sun } from 'lucide-react'
import Dashboard from './components/Dashboard'
import StudyView from './components/StudyView'
import BrowseView from './components/BrowseView'
import ImportView from './components/ImportView'
import './App.css'

export default function App() {
  const [currentView, setCurrentView] = useState('dashboard')
  const [isDark, setIsDark] = useState(() => {
    const stored = localStorage.getItem('theme-mode')
    if (stored) return stored === 'dark'
    return window.matchMedia('(prefers-color-scheme: dark)').matches
  })
  const [studyMode, setStudyMode] = useState(null)

  // Initialize theme
  useEffect(() => {
    const root = document.documentElement
    if (isDark) {
      root.classList.remove('light-mode')
      root.classList.add('dark-mode')
    } else {
      root.classList.remove('dark-mode')
      root.classList.add('light-mode')
    }
    localStorage.setItem('theme-mode', isDark ? 'dark' : 'light')
  }, [isDark])

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyPress = (e) => {
      if (e.ctrlKey || e.metaKey) return

      switch (e.key.toLowerCase()) {
        case 'd':
          setCurrentView('dashboard')
          break
        case 's':
          setCurrentView('study')
          break
        case 'b':
          setCurrentView('browse')
          break
        case 'i':
          setCurrentView('import')
          break
        case 't':
          setIsDark(!isDark)
          break
        default:
          break
      }
    }

    window.addEventListener('keydown', handleKeyPress)
    return () => window.removeEventListener('keydown', handleKeyPress)
  }, [isDark])

  const startStudy = (mode) => {
    setStudyMode(mode)
    setCurrentView('study')
  }

  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: Brain, shortcut: 'D' },
    { id: 'study', label: 'Study', icon: BookOpen, shortcut: 'S' },
    { id: 'browse', label: 'Browse', icon: Compass, shortcut: 'B' },
    { id: 'import', label: 'Import', icon: Upload, shortcut: 'I' },
  ]

  return (
    <div className="app">
      <nav className="navbar">
        <div className="navbar-container">
          <div className="navbar-brand">
            <Brain size={28} />
            <span>SQE Revision</span>
          </div>

          <div className="navbar-nav">
            {navItems.map((item) => {
              const Icon = item.icon
              return (
                <button
                  key={item.id}
                  className={`nav-item ${currentView === item.id ? 'active' : ''}`}
                  onClick={() => setCurrentView(item.id)}
                  title={`${item.label} (${item.shortcut})`}
                >
                  <Icon size={20} />
                  <span>{item.label}</span>
                </button>
              )
            })}
          </div>

          <button
            className="btn-theme"
            onClick={() => setIsDark(!isDark)}
            title="Toggle theme (T)"
          >
            {isDark ? <Sun size={20} /> : <Moon size={20} />}
          </button>
        </div>
      </nav>

      <main className="main-content">
        <div className="container">
          {currentView === 'dashboard' && <Dashboard onStartStudy={startStudy} />}
          {currentView === 'study' && <StudyView mode={studyMode} />}
          {currentView === 'browse' && <BrowseView />}
          {currentView === 'import' && <ImportView />}
        </div>
      </main>
    </div>
  )
}
