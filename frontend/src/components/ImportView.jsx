import { useState } from 'react'
import { Upload, FileText, Copy, Check } from 'lucide-react'
import { importQuestions } from '../api'
import './ImportView.css'

export default function ImportView() {
  const [activeTab, setActiveTab] = useState('json')
  const [jsonContent, setJsonContent] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [copied, setCopied] = useState(false)

  const handleImportJSON = async () => {
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const questions = JSON.parse(jsonContent)
      if (!Array.isArray(questions)) {
        throw new Error('Content must be a JSON array of questions')
      }

      const importResult = await importQuestions(questions)
      setResult(importResult)
      setJsonContent('')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const exampleJSON = [
    {
      question_text: "Which of the following is a key principle of contract law?",
      options: [
        "Offer and acceptance",
        "Consensus ad idem",
        "Consideration",
        "All of the above"
      ],
      correct_option: 3,
      explanation: "All of these elements are essential to contract formation.",
      tags: ["Contract Law", "Fundamentals"],
      source: "Mock Exam 1"
    }
  ]

  const handleCopyExample = () => {
    navigator.clipboard.writeText(JSON.stringify(exampleJSON, null, 2))
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="import-view">
      <div className="import-header">
        <h1>Import Questions</h1>
        <p className="import-subtitle">
          Add new questions to your revision bank from JSON or file upload
        </p>
      </div>

      {/* Tabs */}
      <div className="import-tabs">
        <button
          className={`tab-button ${activeTab === 'json' ? 'active' : ''}`}
          onClick={() => setActiveTab('json')}
        >
          <FileText size={18} />
          Paste JSON
        </button>
      </div>

      {/* Tab Content */}
      <div className="tab-content">
        {activeTab === 'json' && (
          <div className="json-tab">
            <div className="json-section">
              <label className="form-label">
                Paste your questions as JSON
              </label>
              <textarea
                value={jsonContent}
                onChange={(e) => setJsonContent(e.target.value)}
                placeholder={`[${JSON.stringify(exampleJSON[0], null, 2).split('\n').slice(0, 5).join('\n')}\n  ...\n]`}
                className="json-textarea"
              />
              <div className="json-hint">
                <p className="text-sm text-muted">
                  Each question object should have: question_text, options (array),
                  correct_option (index), explanation, tags (optional), source (optional)
                </p>
                <button
                  className="btn btn-sm btn-secondary"
                  onClick={handleCopyExample}
                >
                  {copied ? <Check size={14} /> : <Copy size={14} />}
                  {copied ? 'Copied!' : 'Copy Example'}
                </button>
              </div>
            </div>

            {result && (
              <div className="result-card success">
                <h4>Import Successful</h4>
                <div className="result-stats">
                  <div className="result-stat">
                    <span className="result-label">Imported</span>
                    <span className="result-value">{result.imported || 0}</span>
                  </div>
                  <div className="result-stat">
                    <span className="result-label">Duplicates</span>
                    <span className="result-value">{result.duplicates || 0}</span>
                  </div>
                  <div className="result-stat">
                    <span className="result-label">Errors</span>
                    <span className="result-value">{result.errors || 0}</span>
                  </div>
                </div>
              </div>
            )}

            {error && (
              <div className="result-card error">
                <h4>Import Failed</h4>
                <p>{error}</p>
              </div>
            )}

            <button
              className="btn btn-primary btn-lg"
              onClick={handleImportJSON}
              disabled={!jsonContent.trim() || loading}
            >
              <Upload size={18} />
              {loading ? 'Importing...' : 'Import Questions'}
            </button>
          </div>
        )}
      </div>

      {/* Instructions */}
      <section className="import-instructions">
        <h3>JSON Format Guide</h3>
        <div className="instructions-content">
          <div className="instruction-item">
            <h4>Required Fields</h4>
            <ul>
              <li>
                <code>question_text</code> - The question as a string
              </li>
              <li>
                <code>options</code> - Array of answer options (e.g., 4-5 strings)
              </li>
              <li>
                <code>correct_option</code> - Index of correct answer (0-based)
              </li>
            </ul>
          </div>

          <div className="instruction-item">
            <h4>Optional Fields</h4>
            <ul>
              <li>
                <code>explanation</code> - Why the answer is correct
              </li>
              <li>
                <code>tags</code> - Array of topic tags
              </li>
              <li>
                <code>source</code> - Source exam or practice set
              </li>
            </ul>
          </div>

          <div className="instruction-item">
            <h4>Example</h4>
            <pre className="code-block">
{`[
  {
    "question_text": "What is offer and acceptance?",
    "options": [
      "Agreement to terms",
      "Consideration",
      "Consensus",
      "None of above"
    ],
    "correct_option": 0,
    "explanation": "Offer and acceptance forms the basis of contract.",
    "tags": ["Contract Law"],
    "source": "Practice Set 1"
  }
]`}
            </pre>
          </div>
        </div>
      </section>
    </div>
  )
}
