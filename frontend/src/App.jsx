import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Rectangle } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import './index.css';

const icnDef = L.icon({
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

const icnRed = L.icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [30, 48],
  iconAnchor: [15, 48],
});

const icnGold = L.icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-gold.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [28, 44],
  iconAnchor: [14, 44],
});

export default function App() {
  const [tab, setTab] = useState('search');
  const [q, setQ] = useState('river');
  const [yr, setYr] = useState('ALL');
  const [res, setRes] = useState([]);
  const [qItems, setQItems] = useState([]);
  const [disc, setDisc] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    if (!q.trim()) return;
    setLoading(true);
    try {
      const r = await fetch(`http://127.0.0.1:8000/api/search?q=${encodeURIComponent(q)}&k=25&yr=${yr}`);
      const d = await r.json();
      setRes(d.results || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const loadQueue = async () => {
    try {
      const r = await fetch('http://127.0.0.1:8000/api/queue');
      const d = await r.json();
      setQItems(d.items || []);
    } catch (err) {
      console.error(err);
    }
  };

  const loadDiscovery = async () => {
    try {
      const r = await fetch('http://127.0.0.1:8000/api/discovery');
      const d = await r.json();
      setDisc(d.clusters || []);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    if (tab === 'queue') loadQueue();
    if (tab === 'discovery') loadDiscovery();
  }, [tab]);

  return (
    <div className="app-container">
      <aside className="sidebar">
        <div className="header">
          <h1>satsearch-amaravati</h1>
          <p>SIH 26227 • Multi-Modal Intelligence Engine</p>
        </div>

        <div className="tabs">
          {['search', 'queue', 'discovery'].map((t) => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={`tab-btn ${tab === t ? 'active' : ''}`}
            >
              {t.toUpperCase()}
            </button>
          ))}
        </div>

        <div className="content">
          {tab === 'search' && (
            <div>
              <div className="input-group">
                <input
                  type="text"
                  value={q}
                  onChange={(e) => setQ(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
                  placeholder="Search imagery..."
                />
                <button onClick={handleSearch} disabled={loading}>
                  {loading ? '...' : 'Search'}
                </button>
              </div>

              <div style={{ marginBottom: '10px' }}>
                <label style={{ fontSize: '11px', color: '#94a3b8', marginRight: '8px' }}>Year Filter:</label>
                <select
                  value={yr}
                  onChange={(e) => setYr(e.target.value)}
                  style={{ background: '#0f172a', color: '#e2e8f0', border: '1px solid #334155', borderRadius: '4px', padding: '4px' }}
                >
                  <option value="ALL">All Years (2015-2025)</option>
                  <option value="2015">2015 Baseline</option>
                  <option value="2018">2018 Construction</option>
                  <option value="2021">2021 Freeze</option>
                  <option value="2025">2025 Active</option>
                </select>
              </div>

              {res.map((item, idx) => (
                <div key={idx} className="result-card">
                  <div>
                    <strong style={{ fontSize: '11px', color: '#38bdf8' }}>{item.tile_id}</strong>
                    <p style={{ fontSize: '10px', color: '#64748b' }}>Date: {item.date} • EPSG:4326</p>
                  </div>
                  <span style={{ fontSize: '11px', color: '#10b981', fontFamily: 'monospace' }}>
                    {item.score.toFixed(4)}
                  </span>
                </div>
              ))}
            </div>
          )}

          {tab === 'queue' && (
            <div>
              <h3 style={{ fontSize: '12px', color: '#f59e0b', marginBottom: '8px' }}>Bitemporal Change Alerts (2015 vs 2025)</h3>
              {qItems.map((item, idx) => (
                <div key={idx} className="result-card" style={{ borderLeft: '3px solid #f59e0b', flexDirection: 'column', alignItems: 'flex-start' }}>
                  <strong style={{ fontSize: '11px', color: '#f87171' }}>{item.change_type}</strong>
                  <p style={{ fontSize: '10px', color: '#94a3b8' }}>Grid Cell: {item.grid} • Confidence: {item.confidence}</p>
                  <div style={{ display: 'flex', gap: '6px', marginTop: '4px' }}>
                    <button style={{ background: '#10b981', color: '#fff', border: 'none', borderRadius: '2px', fontSize: '9px', padding: '2px 6px' }}>Approve</button>
                    <button style={{ background: '#ef4444', color: '#fff', border: 'none', borderRadius: '2px', fontSize: '9px', padding: '2px 6px' }}>Reject</button>
                  </div>
                </div>
              ))}
            </div>
          )}

          {tab === 'discovery' && (
            <div>
              <h3 style={{ fontSize: '12px', color: '#38bdf8', marginBottom: '8px' }}>Unsupervised Land-Use Clusters</h3>
              {disc.map((c, idx) => (
                <div key={idx} className="result-card" style={{ flexDirection: 'column', alignItems: 'flex-start' }}>
                  <strong style={{ fontSize: '11px', color: '#38bdf8' }}>{c.category} ({c.count} tiles)</strong>
                  <p style={{ fontSize: '10px', color: '#64748b' }}>Sample: {c.tiles[0]?.tile_id || 'N/A'}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </aside>

      <main className="map-canvas">
        <MapContainer
          center={[16.5131, 80.5165]}
          zoom={13}
          style={{ height: '100%', width: '100%' }}
        >
          <TileLayer
            url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
            attribution="Tiles &copy; Esri"
          />

          {tab === 'search' && res.slice(0, 5).map((tile, i) => {
            const isTop = i === 0;
            const b = [
              [tile.bounds[1], tile.bounds[0]],
              [tile.bounds[3], tile.bounds[2]]
            ];

            return (
              <React.Fragment key={tile.tile_id}>
                <Rectangle
                  bounds={b}
                  pathOptions={{
                    color: isTop ? '#ef4444' : '#38bdf8',
                    weight: isTop ? 2 : 1,
                    fillColor: isTop ? '#ef4444' : '#38bdf8',
                    fillOpacity: isTop ? 0.40 : 0.15
                  }}
                />
                <Marker
                  position={[tile.lat, tile.lon]}
                  icon={isTop ? icnRed : icnDef}
                >
                  <Popup>
                    <div style={{ color: '#000' }}>
                      <strong>{isTop ? "🔥 Top Match: " : ""}{tile.tile_id}</strong>
                      <br />
                      Acquisition: {tile.date}
                      <br />
                      Hybrid Score: {tile.score.toFixed(4)}
                    </div>
                  </Popup>
                </Marker>
              </React.Fragment>
            );
          })}

          {tab === 'queue' && qItems.map((item) => {
            const b = [
              [item.bounds[1], item.bounds[0]],
              [item.bounds[3], item.bounds[2]]
            ];
            return (
              <React.Fragment key={item.id}>
                <Rectangle
                  bounds={b}
                  pathOptions={{
                    color: '#f59e0b',
                    weight: 2,
                    fillColor: '#f59e0b',
                    fillOpacity: 0.35
                  }}
                />
                <Marker
                  position={[item.lat, item.lon]}
                  icon={icnGold}
                >
                  <Popup>
                    <div style={{ color: '#000' }}>
                      <strong>⚠️ {item.change_type}</strong>
                      <br />
                      Grid: {item.grid}
                      <br />
                      Confidence: {item.confidence}
                    </div>
                  </Popup>
                </Marker>
              </React.Fragment>
            );
          })}
        </MapContainer>
      </main>
    </div>
  );
}