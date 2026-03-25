const API_BASE = '/api';

// Generic fetch wrapper
async function apiCall(endpoint, options = {}) {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || `API error: ${response.status}`);
  }

  return response.json();
}

// Dashboard
export function getDashboard() {
  return apiCall('/dashboard');
}

// Questions
export function getQuestions(params = {}) {
  const query = new URLSearchParams();
  if (params.mode) query.append('mode', params.mode);
  if (params.tag) query.append('tag', params.tag);
  if (params.bookmarked) query.append('bookmarked', 'true');
  if (params.search) query.append('search', params.search);
  if (params.limit) query.append('limit', params.limit);

  const queryStr = query.toString();
  return apiCall(`/questions${queryStr ? '?' + queryStr : ''}`);
}

export function getQuestion(id) {
  return apiCall(`/questions/${id}`);
}

export function reviewQuestion(id, quality) {
  return apiCall(`/questions/${id}/review`, {
    method: 'POST',
    body: JSON.stringify({ quality }),
  });
}

export function toggleBookmark(id) {
  return apiCall(`/questions/${id}/bookmark`, {
    method: 'PUT',
  });
}

// Tags & Sources
export function getTags() {
  return apiCall('/tags');
}

export function getSources() {
  return apiCall('/sources');
}

// Import/Export
export function importQuestions(questions) {
  return apiCall('/import-json', {
    method: 'POST',
    body: JSON.stringify(questions),
  });
}

export function exportQuestions() {
  return apiCall('/export');
}
