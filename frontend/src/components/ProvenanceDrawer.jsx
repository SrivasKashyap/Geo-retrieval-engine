import React, { useEffect, useState } from 'react'

export default function ProvenanceDrawer({ tileId }) {
  const [prov, setProv] = useState(null)

  useEffect(() => {
    if (!tileId) return
    fetch(`/api/provenance/tile/${encodeURIComponent(tileId)}`)
      .then((r) => r.json())
      .then(setProv)
      .catch((err) => console.error('provenance fetch failed', err))
  }, [tileId])

  if (!prov) return null

  return (
    <div style={{ marginTop: 16, borderTop: '1px solid #ccc', paddingTop: 8 }}>
      <h4>Provenance: {prov.tile_id}</h4>
      <div>Scene: {prov.scene_id}</div>
      <div>Sensor: {prov.sensor}</div>
      <div>Acquired: {prov.acquisition_time}</div>
      <ul>
        {(prov.lineage || []).map((step, i) => (
          <li key={i}>{step.step_name} ({step.step_script}) — {step.ran_at}</li>
        ))}
      </ul>
    </div>
  )
}
