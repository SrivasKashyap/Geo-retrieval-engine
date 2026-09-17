import React, { useEffect, useRef } from 'react'
import maplibregl from 'maplibre-gl'

// Free, no-API-key basemap style (OSM raster tiles via a public demo style)
// -- fine for a prototype/offline-rehearsal caveat: during the actual
// network-disabled demo, basemap tiles must be pre-cached or swapped for a
// local vector tile server; see docs/offline_rehearsal_checklist.md.
const BASEMAP_STYLE = 'https://demotiles.maplibre.org/style.json'

export default function MapView({ center, results, onSelectTile }) {
  const mapContainer = useRef(null)
  const mapRef = useRef(null)

  useEffect(() => {
    if (mapRef.current) return
    mapRef.current = new maplibregl.Map({
      container: mapContainer.current,
      style: BASEMAP_STYLE,
      center: [center.lon, center.lat],
      zoom: 12,
    })
    mapRef.current.addControl(new maplibregl.NavigationControl(), 'top-right')
  }, [center])

  useEffect(() => {
    // TODO: render `results` (tile footprints from search/change endpoints)
    // as a GeoJSON source + fill layer on the map, wiring click -> onSelectTile(tile_id).
    // Each tile's footprint geometry comes from the /api/search or /api/change
    // response once those endpoints are wired to the DB (see api/routers/*.py).
  }, [results])

  return <div ref={mapContainer} style={{ width: '100%', height: '100%' }} />
}
