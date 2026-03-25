import { useState, useEffect } from 'react'
import { Search, Bookmark, BookmarkPlus, ChevronDown, ChevronUp } from 'lucide-react'
import { getQuestions, getTags, toggleBookmark } from '../api'
import './BrowseView.css'

export default function BrowseView() {
  const [questions, setQuestions] = useState([])
  const [filteredQuestions, setFilteredQuestions] = useState([])
  const [tags, setTags] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedTag, setSelectedTag] = useState('')
  const [bookmarkedOnly, setBookmarkedOnly] = useState(false)
  const [expandedId, setExpandedId] = useState(null)
  const [bookmarkedQuestions, setBookmarkedQuestions] = useState(new Set())

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    setLoading(true)
    setError(null)
    try {
      const [questionsData, tagsData] = await Promise.all([
        getQuestions({ limit: 500 }),
        getTags(),
      ])
      setQuestions(questionsData)
      setFilteredQuestions(questionsData)
      setTags(tagsData)
      const bookmarked = new Set(
        questionsData.filter((q) => q.bookmarked).map((q) => q.id)
      )
      setBookmarkedQuestions(bookmarked)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let filtered = questions

    // Search filter
    if (searchTerm.trim()) {
      const term = searchTerm.toLowerCase()
      filtered = filtered.filter((q) =>
        q.question_text.toLowerCase().includes(term) ||
        q.tags?.some((tag) => tag.toLowerCase().includes(term))
      )
    }

    // Tag filter
    if (selectedTag) {
      filtered = filtered.filter((q) => q.tags?.includes(selectedTag))
    }

    // Bookmarked filter
    if (bookmarkedOnly) {
      filtered = filtered.filter((q) => bookmarkedQuestions.has(q.id))
    }

    setFilteredQuestions(filtered)
  }, [searchTerm, selectedTag, bookmarkedOnly, bookmarkedQuestions])

  const handleBookmark = async (e, id) => {
    e.stopPropagation()
    try {
      await toggleBookmark(id)
      setBookmarkedQuestions((prev) => {
        const newSet = new Set(prev)
        if (newSet.has(id)) {
          newSet.delete(id)
        } else {
          newSet.add(id)
        }
        return newSet
      })
    } catch (err) {
      console.error('Failed to toggle bookmark:', err)
    }
  }

  if (loading) {
    return (
      <div className="browse-view">
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Loading questions...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="browse-view">
        <div className="error-state">
          <h2>Error Loading Questions</h2>
          <p>{error}</p>
          <button className="btn btn-primary" onClick={loadData}>
            Retry
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="browse-view">
      {/* Search Section */}
      <section className="browse-header">
        <div className="search-box">
          <Search size={20} />
          <input
            type="text"
            placeholder="Search questions by text or tags..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="search-input"
          />
        </div>

        <div className="filter-row">
          <select
            value={selectedTag}
            onChange={(e) => setSelectedTag(e.target.value)}
            className="filter-select"
          >
            <option value="">All Topics</option>
            {tags.map((tag) => (
              <option key={tag.tag} value={tag.tag}>
                {tag.tag} ({tag.count})
              </option>
            ))}
          </select>

          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={bookmarkedOnly}
              onChange={(e) => setBookmarkedOnly(e.target.checked)}
            />
            <span>Bookmarked Only</span>
          </label>

          <span className="question-count">
            {filteredQuestions.length} question{filteredQuestions.length !== 1 ? 's' : ''}
          </span>
        </div>
      </section>

      {/* Questions List */}
      <section className="questions-list">
        {filteredQuestions.length === 0 ? (
          <div className="empty-state">
            <h3>No questions found</h3>
            <p>Try adjusting your search or filters</p>
          </div>
        ) : (
          filteredQuestions.map((question) => (
            <div
              key={question.id}
              className={`question-item ${expandedId === question.id ? 'expanded' : ''}`}
            >
              <div
                className="question-item-header"
                onClick={() =>
                  setExpandedId(expandedId === question.id ? null : question.id)
                }
              >
                <div className="question-item-content">
                  <div className="question-item-text">
                    {question.question_text.substring(0, 150)}
                    {question.question_text.length > 150 ? '...' : ''}
                  </div>
                  {question.tags && question.tags.length > 0 && (
                    <div className="question-item-tags">
                      {question.tags.slice(0, 3).map((tag) => (
                        <span key={tag} className="badge badge-secondary">
                          {tag}
                        </span>
                      ))}
                      {question.tags.length > 3 && (
                        <span className="badge badge-secondary">
                          +{question.tags.length - 3}
                        </span>
                      )}
                    </div>
                  )}
                </div>

                <div className="question-item-actions">
                  <button
                    className="btn-bookmark-inline"
                    onClick={(e) => handleBookmark(e, question.id)}
                    title="Bookmark question"
                  >
                    {bookmarkedQuestions.has(question.id) ? (
                      <BookmarkPlus size={18} />
                    ) : (
                      <Bookmark size={18} />
                    )}
                  </button>
                  <div className="expand-icon">
                    {expandedId === question.id ? (
                      <ChevronUp size={20} />
                    ) : (
                      <ChevronDown size={20} />
                    )}
                  </div>
                </div>
              </div>

              {expandedId === question.id && (
                <div className="question-item-details">
                  <div className="question-full-text">{question.question_text}</div>

                  <div className="options-display">
                    {question.options.map((option, idx) => (
                      <div
                        key={idx}
                        className={`option-display ${
                          idx === question.correct_option ? 'correct' : ''
                        }`}
                      >
                        <span className="option-letter">
                          {String.fromCharCode(65 + idx)}
                        </span>
                        <span className="option-text">{option}</span>
                        {idx === question.correct_option && (
                          <span className="correct-badge">Correct</span>
                        )}
                      </div>
                    ))}
                  </div>

                  {question.explanation && (
                    <div className="explanation-display">
                      <div className="explanation-label">Explanation</div>
                      <div className="explanation-content">
                        {question.explanation}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          ))
        )}
      </section>
    </div>
  )
}
