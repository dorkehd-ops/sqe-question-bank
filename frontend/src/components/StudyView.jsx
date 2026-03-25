import { useState, useEffect } from 'react'
import { ChevronRight, RotateCcw } from 'lucide-react'
import { getQuestions } from '../api'
import QuestionCard from './QuestionCard'
import './StudyView.css'

export default function StudyView({ mode }) {
  const [questions, setQuestions] = useState([])
  const [currentIndex, setCurrentIndex] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [sessionStats, setSessionStats] = useState({
    correct: 0,
    incorrect: 0,
    streak: 0,
  })

  useEffect(() => {
    loadQuestions()
  }, [mode])

  const loadQuestions = async () => {
    setLoading(true)
    setError(null)
    try {
      const params = {}
      if (mode === 'due') params.mode = 'due'
      else if (mode === 'weak') params.mode = 'weak'
      else if (mode === 'incorrect') params.mode = 'incorrect'
      else params.mode = 'random'

      const data = await getQuestions(params)
      setQuestions(data)
      setCurrentIndex(0)
      setSessionStats({ correct: 0, incorrect: 0, streak: 0 })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleQuestionComplete = (result) => {
    if (result.quality >= 3) {
      setSessionStats((prev) => ({
        ...prev,
        correct: prev.correct + 1,
        streak: prev.streak + 1,
      }))
    } else {
      setSessionStats((prev) => ({
        ...prev,
        incorrect: prev.incorrect + 1,
        streak: 0,
      }))
    }
  }

  const handleNextQuestion = () => {
    if (currentIndex < questions.length - 1) {
      setCurrentIndex(currentIndex + 1)
    }
  }

  const getModeLabel = () => {
    if (!mode || mode === 'random') return 'Random Quiz'
    if (mode === 'due') return 'Due Today'
    if (mode === 'weak') return 'Weak Topics'
    if (mode === 'incorrect') return 'Incorrect Only'
    return 'Study Mode'
  }

  if (loading) {
    return (
      <div className="study-view">
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Loading questions...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="study-view">
        <div className="error-state">
          <h2>Error Loading Questions</h2>
          <p>{error}</p>
          <button className="btn btn-primary" onClick={loadQuestions}>
            <RotateCcw size={16} />
            Try Again
          </button>
        </div>
      </div>
    )
  }

  if (!questions || questions.length === 0) {
    return (
      <div className="study-view">
        <div className="empty-state">
          <h2>No Questions Available</h2>
          <p>Try a different mode or adjust your filters.</p>
        </div>
      </div>
    )
  }

  const currentQuestion = questions[currentIndex]
  const progress = ((currentIndex + 1) / questions.length) * 100
  const isLastQuestion = currentIndex === questions.length - 1

  return (
    <div className="study-view">
      <div className="study-header">
        <div className="progress-bar-container">
          <div className="progress-bar">
            <div
              className="progress-fill"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
          <span className="progress-text">
            {currentIndex + 1} / {questions.length}
          </span>
        </div>

        <div className="session-stats">
          <div className="stat-item correct">
            <span className="stat-label">Correct</span>
            <span className="stat-value">{sessionStats.correct}</span>
          </div>
          <div className="stat-item incorrect">
            <span className="stat-label">Incorrect</span>
            <span className="stat-value">{sessionStats.incorrect}</span>
          </div>
          <div className="stat-item streak">
            <span className="stat-label">Streak</span>
            <span className="stat-value">{sessionStats.streak}</span>
          </div>
        </div>
      </div>

      <QuestionCard
        question={currentQuestion}
        onComplete={handleQuestionComplete}
        onNextQuestion={handleNextQuestion}
      />

      {isLastQuestion && currentIndex === questions.length - 1 && (
        <div className="session-complete">
          <div className="complete-card">
            <h3>Session Complete!</h3>
            <div className="final-stats">
              <div className="stat">
                <span className="label">Total Reviewed</span>
                <span className="value">{sessionStats.correct + sessionStats.incorrect}</span>
              </div>
              <div className="stat">
                <span className="label">Accuracy</span>
                <span className="value">
                  {Math.round(
                    (sessionStats.correct /
                      (sessionStats.correct + sessionStats.incorrect)) *
                      100
                  )}%
                </span>
              </div>
              <div className="stat">
                <span className="label">Best Streak</span>
                <span className="value">{sessionStats.streak}</span>
              </div>
            </div>
            <button className="btn btn-primary" onClick={loadQuestions}>
              <RotateCcw size={16} />
              Start New Session
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
