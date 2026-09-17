import React, { useEffect, useState } from 'react'

export default function ReviewQueue({ onSelectCandidate }) {
  const [candidates, setCandidates] = useState([])

  useEffect(() => {
    fetch('/api/change?limit=50')
      .then((r) => r.json())
      .then(setCandidates)
      .catch((err) => console.error('failed to load review queue', err))
  }, [])

  async function decide(id, decision) {
    await fetch(`/api/change/${id}/decision?decision=${decision}`, { method: 'POST' })
    setCandidates((prev) => prev.filter((c) => c.id !== id))
  }

  return (
    <div>
      <h3>Review Queue</h3>
      {candidates.length === 0 && <p>No candidates loaded yet.</p>}
      {candidates.map((c) => (
        <div key={c.id} style={{ border: '1px solid #ccc', padding: 8, marginBottom: 8 }}
             onClick={() => onSelectCandidate(c.after_tile_id)}>
          <div><b>{c.change_type}</b> — confidence {(c.confidence_score * 100).toFixed(0)}%</div>
          <div>{c.before_tile_id} → {c.after_tile_id}</div>
          <button onClick={(e) => { e.stopPropagation(); decide(c.id, 'confirmed') }}>Confirm</button>
          <button onClick={(e) => { e.stopPropagation(); decide(c.id, 'rejected') }}>Reject</button>
        </div>
      ))}
    </div>
  )
}
