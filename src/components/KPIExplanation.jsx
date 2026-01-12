import React, { useState } from 'react';
import { MessageSquare, TrendingDown } from 'lucide-react';

/**
 * KPI Explanation Component
 * Shows rule-based explanations for KPI variance
 */
const KPIExplanation = ({ kpiId, currentValue, targetValue, previousValue }) => {
  const [explanation, setExplanation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchExplanation = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:5000/api/kpi/explain', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          kpi_id: kpiId,
          current_value: currentValue,
          target_value: targetValue,
          previous_value: previousValue
        })
      });
      const data = await response.json();
      setExplanation(data);
      setLoading(false);
    } catch (err) {
      setError('Failed to fetch explanation');
      setLoading(false);
    }
  };

  if (!explanation) {
    return (
      <button
        onClick={fetchExplanation}
        className="flex items-center gap-1 text-xs px-2 py-1 text-slate-600 hover:bg-slate-100 rounded transition-colors"
        disabled={loading}
      >
        <MessageSquare size={14} />
        {loading ? 'Explaining...' : 'Explain ↓'}
      </button>
    );
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'on_track': return 'text-green-600 bg-green-50';
      case 'at_risk': return 'text-yellow-600 bg-yellow-50';
      case 'critical': return 'text-red-600 bg-red-50';
      default: return 'text-slate-600 bg-slate-50';
    }
  };

  return (
    <div className={`p-3 rounded border ${getStatusColor(explanation.explanation.status)}`}>
      <div className="flex items-start gap-2 mb-2">
        <TrendingDown size={16} />
        <div className="flex-1">
          <p className="text-xs font-semibold">
            Variance: {explanation.explanation.variance_percent.toFixed(1)}%
          </p>
          <p className="text-xs mt-1">{explanation.explanation.explanation}</p>
        </div>
      </div>
      <p className="text-xs font-medium text-slate-700">
        {explanation.explanation.recommendation}
      </p>
      {explanation.explanation.requires_ai && (
        <p className="text-xs text-slate-500 mt-1 italic">
          (AI available for deeper analysis)
        </p>
      )}
    </div>
  );
};

export default KPIExplanation;
