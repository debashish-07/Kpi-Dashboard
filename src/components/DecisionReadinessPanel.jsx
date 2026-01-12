import React, { useEffect, useState } from 'react';
import { CheckCircle, AlertTriangle, AlertCircle, Activity } from 'lucide-react';

// Decision Readiness Panel
// Presents high-signal, user-meaningful readiness indicators
export default function DecisionReadinessPanel() {
  const [health, setHealth] = useState(null);
  const [status, setStatus] = useState({
    freshness: 'Unknown',
    coverage: 'Unknown',
    exceptions: { below: 0, near: 0, stable: 0 },
    insights: 'Unknown',
    confidence: 'MEDIUM'
  });

  const API = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

  useEffect(() => {
    const fetchHealth = async () => {
      try {
        const res = await fetch(`${API}/health/system`);
        if (!res.ok) throw new Error('health offline');
        const data = await res.json();
        setHealth(data);

        // Derive readiness signals gracefully
        const checks = Array.isArray(data?.checks) ? data.checks : [];
        const failing = checks.filter(c => c.passed === false).length;
        const passing = checks.filter(c => c.passed === true).length;

        const confidencePct = Number(data?.metrics?.confidence_score_avg) || 70;
        const confidence = confidencePct >= 85 ? 'HIGH' : confidencePct >= 60 ? 'MEDIUM' : 'LOW';

        setStatus({
          freshness: passing > 0 ? 'Healthy' : 'Unknown',
          coverage: passing >= checks.length && checks.length > 0 ? 'Complete' : 'Partial',
          exceptions: {
            below: failing,
            near: Math.max(0, Math.floor(failing / 2)),
            stable: Math.max(0, passing - failing)
          },
          insights: 'Ready',
          confidence
        });
      } catch (e) {
        setHealth(null);
        setStatus({
          freshness: 'Offline',
          coverage: 'Unknown',
          exceptions: { below: 0, near: 0, stable: 0 },
          insights: 'Unavailable',
          confidence: 'LOW'
        });
      }
    };
    fetchHealth();
    const interval = setInterval(fetchHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  const Pill = ({ label, value, tone = 'neutral' }) => {
    const tones = {
      success: 'bg-green-100 text-green-700',
      warning: 'bg-amber-100 text-amber-700',
      danger: 'bg-red-100 text-red-700',
      neutral: 'bg-slate-100 text-slate-700'
    };
    return (
      <div className={`flex items-center justify-between px-3 py-2 rounded ${tones[tone]} border border-slate-200`}>
        <span className="text-xs font-semibold">{label}</span>
        <span className="text-xs font-bold">{value}</span>
      </div>
    );
  };

  return (
    <div className="card" style={{ padding: '20px' }}>
      <div className="flex items-center gap-2 mb-3">
        <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
          <Activity className="text-white" size={18} />
        </div>
        <div>
          <div className="page-title">Decision Readiness</div>
          <div className="page-subtitle">Real-time confidence indicators for operational and executive decisions.</div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        <Pill label="Data Freshness" value={status.freshness} tone={status.freshness === 'Healthy' ? 'success' : status.freshness === 'Offline' ? 'danger' : 'neutral'} />
        <Pill label="KPI Coverage" value={status.coverage} tone={status.coverage === 'Complete' ? 'success' : 'warning'} />
        <Pill label="Exceptions" value={`${status.exceptions.below} Active`} tone={status.exceptions.below > 0 ? 'warning' : 'success'} />
        <Pill label="Insight Availability" value={status.insights} tone={status.insights === 'Ready' ? 'success' : 'neutral'} />
      </div>

      <div className="mt-4 p-3 rounded border border-slate-200 bg-slate-50 flex items-center justify-between">
        <div className="text-xs font-semibold text-slate-600">Decision Confidence</div>
        <div className={`text-sm font-bold ${status.confidence === 'HIGH' ? 'text-green-700' : status.confidence === 'MEDIUM' ? 'text-amber-700' : 'text-red-700'}`}>
          {status.confidence}
        </div>
      </div>

      {/* Optional: link to exceptions */}
      <div className="mt-3 flex items-center gap-2 text-xs">
        {status.exceptions.below > 0 ? <AlertTriangle className="text-amber-600" size={14} /> : <CheckCircle className="text-green-600" size={14} />}
        <span className="text-slate-600">{status.exceptions.below > 0 ? 'View exceptions in Alerts' : 'All KPIs stable'}</span>
      </div>
    </div>
  );
}
