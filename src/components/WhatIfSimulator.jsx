import React, { useState } from 'react';
import { Zap, AlertTriangle } from 'lucide-react';

/**
 * What-If Simulation Component
 * Allows users to test impact of target changes
 */
const WhatIfSimulator = ({ kpiId, currentValue, targetValue, monthlyValues }) => {
  const [newTarget, setNewTarget] = useState(targetValue);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSimulate = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:5000/api/simulation/target-change', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          kpi_id: kpiId,
          new_target: parseFloat(newTarget),
          current_value: currentValue,
          monthly_values: monthlyValues || []
        })
      });
      const data = await response.json();
      setResult(data);
      setLoading(false);
    } catch (error) {
      console.error('Simulation failed:', error);
      setLoading(false);
    }
  };

  return (
    <div className="bg-slate-50 p-4 rounded-lg border border-slate-200">
      <h4 className="text-sm font-semibold mb-3 flex items-center gap-2">
        <Zap size={16} />
        What-If Simulator
      </h4>

      <div className="space-y-3">
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">
            New Target Value
          </label>
          <input
            type="number"
            value={newTarget}
            onChange={(e) => setNewTarget(e.target.value)}
            className="w-full px-2 py-1 text-sm border border-slate-300 rounded"
          />
          <p className="text-xs text-slate-500 mt-1">
            Current target: {targetValue} | Current value: {currentValue}
          </p>
        </div>

        <button
          onClick={handleSimulate}
          disabled={loading}
          className="w-full bg-blue-600 text-white py-2 rounded text-sm font-medium hover:bg-blue-700 disabled:opacity-50"
        >
          {loading ? 'Analyzing...' : 'Run Simulation'}
        </button>

        {result && (
          <div className={`p-3 rounded border-l-4 ${
            result.impact_level === 'high' ? 'border-red-500 bg-red-50' :
            result.impact_level === 'medium' ? 'border-yellow-500 bg-yellow-50' :
            'border-green-500 bg-green-50'
          }`}>
            <p className="text-xs font-semibold mb-2">
              Simulation Result: {result.impact_level.toUpperCase()} IMPACT
            </p>
            <p className="text-xs mb-2">
              Months affected: <span className="font-semibold">{result.months_affected}</span>
            </p>
            <p className="text-xs text-slate-700">
              {result.recommendation}
            </p>
            {result.affected_months.length > 0 && (
              <details className="mt-2">
                <summary className="text-xs cursor-pointer font-medium text-slate-600">
                  Show affected months
                </summary>
                <div className="mt-2 space-y-1 text-xs">
                  {result.affected_months.map((month, idx) => (
                    <div key={idx} className="p-1 bg-white rounded">
                      {month.month}: {month.value} → FAIL
                    </div>
                  ))}
                </div>
              </details>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default WhatIfSimulator;
