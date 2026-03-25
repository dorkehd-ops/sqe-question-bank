import { useState } from 'react'
import { Check, X, Bookmark, BookmarkPlus, ChevronRight } from 'lucide-react'
import { reviewQuestion, toggleBookmark } from '../api'
import './QuestionCard.css'

export default function QuestionCard({ question, onComplete, onNextQuestion }) {
  const [selectedOption, setSelectedOption] = useState(null)
  const [answered, setAnswered] = useState(false)
  const [rated, setRated] = useState(false)
  const [isBookmarked, setIsBookmarked] = useState(question?.bookmarked || false)
  const [loading, setLoading] = useState(false)

  if (!question) {
    return (
      <div className="empty-state">
        <Brain size={64} />
        <h2>No Questions Available</h2>
        <p>Complete your review session or try a different mode</p>
      </div>
    )
  }

  const isCorrect = selectedOption === question.correct_option

  const handleSelectOption = (option) => {
    if (!answered) {
      setSelectedOption(option)
    }
  }

  const handleReveal = () => {
    setAnswered(true)
  }

  const handleRate = async (quality) => {
    setLoading(true)
    try {
      const result = await reviewQuestion(question.id, quality)
      setRated(true)
      onComplete(result)
      setTimeout(() => onNextQuestion?.(), 300)
    } catch (error) {
      console.error('Failed to rate question:', error)
      setLoading(false)
    }
  }

  const handleBookmark = async () => {
    setLoading(true)
    try {
      await toggleBookmark(question.id)
      setIsBookmarked(!isBookmarked)
    } catch (error) {
      console.error('Failed to bookmark:', error)
    } finally {
      setLoading(false)
    }
  }

  const ratingOptions = [
    { quality: 0, label: 'Again', color: 'danger', interval: '1d' },
    { quality: 2, label: 'Hard', color: 'warning', interval: '3d' },
    { quality: 3, label: 'Good', color: 'success', interval: '10d' },
    { quality: 5, label: 'Easy', color: 'primary', interval: '1mo' },
  ]

  return (
    <div className="question-card-wrapper">
      {/* Progress and Header */}
      <div className="card-header">
        <div className="progress-info">
          <span className="mode-badge">{question.source || 'Question'}</span>
        </div>
        <button
          className="btn-bookmark"
          onClick={handleBookmark}
          disabled={loading}
          title="Bookmark question"
        >
          {isBookmarked ? (
            <BookmarkPlus size={20} />
          ) : (
            <Bookmark size={20} />
          )}
        </button>
      </div>

      {/* Question State: Unanswered */}
      {!answered && (
        <div className="card-unanswered">
          {question.tags && question.tags.length > 0 && (
            <div className="tags-row">
              {question.tags.map((tag) => (
                <span key={tag} className="badge badge-secondary">
                  {tag}
                </span>
              ))}
            </div>
          )}

          <div className="question-text">
            {question.question_text}
          </div>

          <div className="options-grid">
            {question.options.map((option, idx) => (
              <button
                key={idx}
                className={`option-card ${selectedOption === idx ? 'selected' : ''}`}
                onClick={() => handleSelectOption(idx)}
              >
                <div className="option-letter">{String.fromCharCode(65 + idx)}</div>
                <div className="option-content">
                  <div className="option-text">{option}</div>
                  <div className="keyboard-hint">{idx + 1}</div>
                </div>
              </button>
            ))}
          </div>

          <div className="card-footer">
            {selectedOption === null ? (
              <button className="btn btn-primary btn-lg" disabled>
                Select an option
              </button>
            ) : (
              <button className="btn btn-primary btn-lg" onClick={handleReveal}>
                Reveal Answer
              </button>
            )}
          </div>
        </div>
      )}

      {/* Question State: Answered */}
      {answered && !rated && (
        <div className="card-answered">
          {question.tags && question.tags.length > 0 && (
            <div className="tags-row">
              {question.tags.map((tag) => (
                <span key={tag} className="badge badge-secondary">
                  {tag}
                </span>
              ))}
            </div>
          )}

          <div className="question-text">
            {question.question_text}
          </div>

          {/* Result Banner */}
          <div className={`result-banner ${isCorrect ? 'correct' : 'incorrect'}`}>
            {isCorrect ? (
              <>
                <Check size={20} />
                <span>Correct!</span>
              </>
            ) : (
              <>
                <X size={20} />
                <span>
                  Incorrect. The correct answer is{' '}
                  <strong>{String.fromCharCode(65 + question.correct_option)}</strong>
                </span>
              </>
            )}
          </div>

          {/* Options Grid (answered state) */}
          <div className="options-grid">
            {question.options.map((option, idx) => (
              <div
                key={idx}
                className={`option-card answered ${idx === question.correct_option ? 'correct' : ''} ${
                  selectedOption === idx && !isCorrect ? 'incorrect' : ''
                } ${selectedOption !== idx && idx !== question.correct_option ? 'dimmed' : ''}`}
              >
                <div className="option-letter">{String.fromCharCode(65 + idx)}</div>
                <div className="option-content">
                  <div className="option-text">{option}</div>
                  {idx === question.correct_option && (
                    <Check className="result-icon" size={16} />
                  )}
                  {selectedOption === idx && !isCorrect && (
                    <X className="result-icon" size={16} />
                  )}
                </div>
              </div>
            ))}
          </div>

          {/* Explanation */}
          {question.explanation && (
            <div className="explanation-panel">
              <div className="explanation-header">Explanation</div>
              <div className="explanation-text">
                {question.explanation}
              </div>
            </div>
          )}

          <div className="card-footer">
            <p className="rating-prompt">How difficult was this question?</p>
            <div className="rating-buttons">
              {ratingOptions.map((option) => (
                <button
                  key={option.quality}
                  className={`btn btn-rating btn-${option.color}`}
                  onClick={() => handleRate(option.quality)}
                  disabled={loading}
                >
                  <span className="rating-label">{option.label}</span>
                  <span className="rating-interval">{option.interval}</span>
                </button>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Question State: Rated */}
      {rated && (
        <div className="card-rated">
          <div className="rated-message">
            <Check size={40} />
            <h3>Response recorded</h3>
            <p>Loading next question...</p>
          </div>
        </div>
      )}
    </div>
  )
}
