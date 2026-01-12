import React, { useState, useEffect } from 'react';
import { AlertCircle, CheckCircle, Clock } from 'lucide-react';

/**
 * System Health Panel Component
 * Displays real-time system health status
 */
const SystemHealthPanel = () => {
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchHealthStatus();
    const interval = setInterval(fetchHealthStatus, 30000); // Refresh every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchHealthStatus = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/health/system');
      const data = await response.json();
      setHealth(data);
      setLoading(false);
    } catch (error) {
      console.error('Failed to fetch health status:', error);
      setLoading(false);
    }
  };

  if (loading) return <div className="p-4">Loading system health...</div>;
  if (!health) return <div className="p-4 text-red-600">Failed to load system health</div>;

  const getStatusColor = (passed) => passed ? 'text-green-600' : 'text-red-600';
  const getStatusBg = (passed) => passed ? 'bg-green-50' : 'bg-red-50';
  const StatusIcon = ({ passed }) => passed ? 
    <CheckCircle size={16} className="text-green-600" /> : 
    <AlertCircle size={16} className="text-red-600" />;

  return (
    <div className="bg-white rounded-lg border border-slate-200 p-4">
      <div className="mb-4">
        <h3 className="text-sm font-semibold text-slate-900 mb-2">System Health</h3>
        <div className="flex items-center gap-2">
          <Clock size={14} className="text-slate-500" />
          <span className="text-xs text-slate-500">
            Last updated: {new Date(health.timestamp).toLocaleTimeString()}
          </span>
        </div>
      </div>

      <div className="space-y-2">
        {health.checks.map((check) => (
          <div key={check.name} className={`p-2 rounded ${getStatusBg(check.passed)}`}>
            <div className="flex items-center gap-2">
              <StatusIcon passed={check.passed} />
              <span className={`text-xs font-medium ${getStatusColor(check.passed)}`}>
                {check.name.replace(/_/g, ' ').toUpperCase()}
              </span>
            </div>
            <p className="text-xs text-slate-600 ml-6">{check.message}</p>
          </div>
        ))}
      </div>

      <div className="mt-4 pt-4 border-t border-slate-200">
        <div className="grid grid-cols-2 gap-3 text-xs">
          <div className="bg-slate-50 p-2 rounded">
            <p className="text-slate-600">Calc Time</p>
            <p className="font-semibold text-slate-900">
              {health.metrics.kpi_calculation_time_ms}ms
            </p>
          </div>
          <div className="bg-slate-50 p-2 rounded">
            <p className="text-slate-600">Confidence</p>
            <p className="font-semibold text-slate-900">
              {health.metrics.confidence_score_avg.toFixed(1)}%
            </p>
          </div>
          <div className="bg-slate-50 p-2 rounded">
            <p className="text-slate-600">AI Budget</p>
            <p className="font-semibold text-slate-900">
              {health.metrics.ai_budget_used}/{health.metrics.ai_budget_limit}
            </p>
          </div>
          <div className="bg-slate-50 p-2 rounded">
            <p className="text-slate-600">Cache Hit</p>
            <p className="font-semibold text-slate-900">
              {(health.metrics.cache_hit_rate * 100).toFixed(0)}%
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SystemHealthPanel;
