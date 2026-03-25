import { useState, useEffect } from 'react'
import {
  BookOpen,
  Target,
  Flame,
  Brain,
  CheckCircle,
  TrendingUp,
  Zap,
} from 'lucide-react'
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts'
import { getDashboard } from '../api'
import './Dashboard.css'

export default function Dashboard({ onStartStudy }) {
  const [dashboardData, setDashboardData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadDashboard()
  }, [])

  const loadDashboard = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await getDashboard()
      setDashboardData(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="dashboard">
        <div className="loading-skeleton">
          <div className="skeleton-header"></div>
          <div className="skeleton-grid">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="skeleton-card"></div>
            ))}
          </div>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="dashboard">
        <div className="error-message">
          <h2>Failed to load dashboard</h2>
          <p>{error}</p>
          <button className="btn btn-primary" onClick={loadDashboard}>
            Retry
          </button>
        </div>
      </div>
    )
  }

  const {
    total_questions = 0,
    due_today = 0,
    learned = 0,
    new_count = 0,
    accuracy = 0,
    streak = 0,
    weak_topics = [],
    topic_breakdown = [],
    daily_progress = [],
  } = dashboardData || {}

  const topicChartData = (topic_breakdown || []).map((topic) => {
    const acc = Math.round(topic.accuracy * 100)
    let color = '#ef4444'
    if (acc >= 80) color = '#22c55e'
    else if (acc >= 50) color = '#f59e0b'
    return { ...topic, accuracy: acc, color }
  })

  return (
    <div className="dashboard">
      {/* Hero Section */}
      <section className="hero-section">
        <div className="hero-content">
          <div>
            <h1>Ready to revise, Da-Costa?</h1>
            <p className="hero-subtitle">
              {due_today > 0
                ? `You have ${due_today} questions due today`
                : 'Keep up the great work!'}
            </p>
          </div>
          <button
            className="btn btn-primary btn-lg hero-btn"
            onClick={() => onStartStudy('due')}
          >
            <Zap size={20} />
            {due_today > 0 ? `Start Review (${due_today})` : 'Start Session'}
          </button>
        </div>
      </section>

      {/* Stats Grid */}
      <section className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon" style={{ backgroundColor: 'rgba(139, 92, 246, 0.1)' }}>
            <BookOpen size={24} color="var(--accent)" />
          </div>
          <div className="stat-content">
            <div className="stat-label">Total Questions</div>
            <div className="stat-value">{total_questions}</div>
          </div>
        </div>

        <div className={`stat-card ${due_today > 0 ? 'highlighted' : ''}`}>
          <div className="stat-icon" style={{ backgroundColor: 'rgba(59, 130, 246, 0.1)' }}>
            <Target size={24} color="var(--info)" />
          </div>
          <div className="stat-content">
            <div className="stat-label">Due Today</div>
            <div className="stat-value">{due_today}</div>
          </div>
          {due_today > 0 && <div className="pulse-badge"></div>}
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ backgroundColor: 'rgba(34, 197, 94, 0.1)' }}>
            <CheckCircle size={24} color="var(--success)" />
          </div>
          <div className="stat-content">
            <div className="stat-label">Learned</div>
            <div className="stat-value">{learned}</div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ backgroundColor: 'rgba(139, 92, 246, 0.1)' }}>
            <Brain size={24} color="var(--accent)" />
          </div>
          <div className="stat-content">
            <div className="stat-label">New</div>
            <div className="stat-value">{new_count}</div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ backgroundColor: 'rgba(245, 158, 11, 0.1)' }}>
            <TrendingUp size={24} color="var(--warning)" />
          </div>
          <div className="stat-content">
            <div className="stat-label">Accuracy</div>
            <div className="stat-value">{Math.round(accuracy * 100)}%</div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ backgroundColor: 'rgba(239, 68, 68, 0.1)' }}>
            <Flame size={24} color="var(--danger)" />
          </div>
          <div className="stat-content">
            <div className="stat-label">Streak</div>
            <div className="stat-value">{streak}</div>
          </div>
        </div>
      </section>

      {/* Quick Actions */}
      <section className="quick-actions">
        <h3>Quick Actions</h3>
        <div className="action-buttons">
          <button className="action-btn" onClick={() => onStartStudy('due')}>
            Due Today
          </button>
          <button className="action-btn" onClick={() => onStartStudy('weak')}>
            Weak Topics
          </button>
          <button className="action-btn" onClick={() => onStartStudy('random')}>
            Random Quiz
          </button>
          <button className="action-btn" onClick={() => onStartStudy('incorrect')}>
            Incorrect Only
          </button>
        </div>
      </section>

      {/* Charts Grid */}
      <div className="charts-grid">
        {/* Topic Breakdown */}
        <section className="chart-card">
          <h3>Topic Breakdown</h3>
          {topicChartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={topicChartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                <XAxis dataKey="topic" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'var(--bg-secondary)',
                    border: `1px solid var(--border)`,
                    borderRadius: '8px',
                  }}
                  cursor={{ fill: 'rgba(139, 92, 246, 0.1)' }}
                />
                <Bar dataKey="accuracy" radius={8}>
                  {topicChartData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="empty-chart">No data yet</div>
          )}
        </section>

        {/* Daily Activity */}
        <section className="chart-card">
          <h3>Daily Activity</h3>
          {daily_progress && daily_progress.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={daily_progress}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'var(--bg-secondary)',
                    border: `1px solid var(--border)`,
                    borderRadius: '8px',
                  }}
                />
                <Line
                  type="monotone"
                  dataKey="reviewed"
                  stroke="var(--accent)"
                  strokeWidth={2}
                  dot={{ fill: 'var(--accent)', r: 4 }}
                />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <div className="empty-chart">No data yet</div>
          )}
        </section>
      </div>

      {/* Weak Topics */}
      {weak_topics && weak_topics.length > 0 && (
        <section className="weak-topics-section">
          <h3>Topics Needing Attention</h3>
          <div className="weak-topics-grid">
            {weak_topics.map((topic) => (
              <div key={topic.topic} className="weak-topic-card">
                <div className="weak-topic-header">
                  <span className="topic-name">{topic.topic}</span>
                  <span className="topic-accuracy">{Math.round(topic.accuracy * 100)}%</span>
                </div>
                <div className="progress-bar-small">
                  <div
                    className="progress-fill-small"
                    style={{
                      width: `${Math.round(topic.accuracy * 100)}%`,
                      backgroundColor: Math.round(topic.accuracy * 100) >= 50 ? 'var(--warning)' : 'var(--danger)',
                    }}
                  ></div>
                </div>
                <button
                  className="btn btn-sm btn-secondary"
                  onClick={() => onStartStudy('weak')}
                  style={{ marginTop: '0.75rem' }}
                >
                  Review {topic.topic}
                </button>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  )
}
