import React, { useState } from 'react'

export default function SearchBar({ onResults, onSelectTile }) {
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(false)

  async function runSearch(e) {
    e.preventDefault()
    if (!query.trim()) return
    setLoading(true)
    try {
      const resp = await fetch(`/api/search?q=${encodeURIComponent(query)}&k=20`)
      const data = await resp.json()
      onResults(data.results || [])
    } catch (err) {
      console.error('search failed', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={runSearch}>
      <input
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder='e.g. "newly built structures near a river"'
        style={{ width: '100%', padding: 8 }}
      />
      <button type="submit" disabled={loading} style={{ marginTop: 8 }}>
        {loading ? 'Searching…' : 'Search'}
      </button>
    </form>
  )
}
