import { useEffect, useState } from 'react';

const API = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

export default function DataTables() {
  const [tab, setTab] = useState('work');
  const [workOrders, setWorkOrders] = useState({ rows: [], count: 0 });
  const [deliveries, setDeliveries] = useState({ rows: [], count: 0 });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const [woRes, delRes] = await Promise.all([
          fetch(`${API}/data/work-orders`),
          fetch(`${API}/data/deliveries`)
        ]);
        if (woRes.ok) setWorkOrders(await woRes.json());
        if (delRes.ok) setDeliveries(await delRes.json());
      } catch (e) {
        console.warn('Failed to load tables', e);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const rows = tab === 'work' ? workOrders.rows : deliveries.rows;
  const title = tab === 'work' ? 'Work Orders' : 'Deliveries';

  const columns = rows.length ? Object.keys(rows[0]) : [];

  return (
    <div>
      <header className="erp-header">
        <div>
          <div className="erp-title">Data Tables</div>
          <div className="erp-meta">
            <span className="badge">{workOrders.count || 0} Work Orders</span>
            <span className="badge">{deliveries.count || 0} Deliveries</span>
          </div>
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          <button className="btn-small" onClick={() => setTab('work')} style={{ background: tab==='work' ? 'var(--primary)' : 'white', color: tab==='work' ? 'white' : 'var(--gray-800)' }}>Work Orders</button>
          <button className="btn-small" onClick={() => setTab('del')} style={{ background: tab==='del' ? 'var(--primary)' : 'white', color: tab==='del' ? 'white' : 'var(--gray-800)' }}>Deliveries</button>
        </div>
      </header>

      <div className="card-block" style={{ margin: 24 }}>
        <div className="card-title">{title}</div>
        {loading ? (
          <div style={{ padding: 12 }}>Loading...</div>
        ) : rows.length === 0 ? (
          <div style={{ padding: 12, color: 'var(--gray-600)' }}>No data found.</div>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table>
              <thead>
                <tr>
                  {columns.map((c) => (
                    <th key={c}>{c}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rows.map((r, idx) => (
                  <tr key={idx}>
                    {columns.map((c) => (
                      <td key={c}>{String(r[c])}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
