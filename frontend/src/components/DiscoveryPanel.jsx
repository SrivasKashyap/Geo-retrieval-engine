import React, { useState } from 'react'

export default function DiscoveryPanel({ onSelectTile }) {
  const [seedTileId, setSeedTileId] = useState('')
  const [similar, setSimilar] = useState([])

  async function findSimilar(e) {
    e.preventDefault()
    if (!seedTileId.trim()) return
    const resp = await fetch(`/api/discovery/similar/${encodeURIComponent(seedTileId)}?k=20`)
    setSimilar(await resp.json())
  }

  return (
    <div>
      <h3>Discovery</h3>
      <form onSubmit={findSimilar}>
        <input
          value={seedTileId}
          onChange={(e) => setSeedTileId(e.target.value)}
          placeholder="seed tile_id (pick one from search results)"
          style={{ width: '100%', padding: 8 }}
        />
        <button type="submit" style={{ marginTop: 8 }}>Find similar sites</button>
      </form>
      {similar.map((s) => (
        <div key={s.tile_id} onClick={() => onSelectTile(s.tile_id)} style={{ cursor: 'pointer', padding: 4 }}>
          {s.tile_id} — {(s.similarity * 100).toFixed(0)}%
        </div>
      ))}
    </div>
  )
}
