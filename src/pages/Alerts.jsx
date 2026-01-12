import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, AlertCircle, AlertTriangle, CheckCircle, Clock } from 'lucide-react';

const Alerts = () => {
  const navigate = useNavigate();
  const [filter, setFilter] = useState('all'); // all, open, reviewed

  const alerts = [
    {
      id: 1,
      kpi: 'On-Time Delivery',
      period: 'Q3 2025',
      value: 90.7,
      threshold: 95,
      severity: 'warning',
      action: 'Review delivery schedules and optimize routing',
      status: 'open',
      date: '2025-09-30'
    },
    {
      id: 2,
      kpi: 'Work Order Ageing',
      period: 'Q1 2025',
      value: 2.9,
      threshold: 2.5,
      severity: 'warning',
      action: 'Expedite pending approvals for orders > 3 days',
      status: 'reviewed',
      date: '2025-03-31'
    },
    {
      id: 3,
      kpi: 'Revenue Variance',
      period: 'Q3 2025',
      value: -0.5,
      threshold: 0,
      severity: 'critical',
      action: 'Analyze cost overruns and demand fluctuations',
      status: 'open',
      date: '2025-09-30'
    },
    {
      id: 4,
      kpi: 'On-Time Delivery',
      period: 'Q1 2026',
      value: 98.3,
      threshold: 95,
      severity: 'success',
      action: 'Continue current practices',
      status: 'reviewed',
      date: '2026-03-31'
    },
    {
      id: 5,
      kpi: 'Attrition Rate',
      period: 'Q1 2025',
      value: 2.8,
      threshold: 2.5,
      severity: 'warning',
      action: 'HR review required - retention strategies',
      status: 'open',
      date: '2025-03-31'
    }
  ];

  const filteredAlerts = filter === 'all' 
    ? alerts 
    : alerts.filter(a => a.status === filter);

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'critical': return 'border-l-red-500 bg-red-50';
      case 'warning': return 'border-l-orange-500 bg-orange-50';
      case 'success': return 'border-l-green-500 bg-green-50';
      default: return 'border-l-slate-500 bg-slate-50';
    }
  };

  const getSeverityIcon = (severity) => {
    switch (severity) {
      case 'critical': return <AlertCircle className="text-red-600" size={24} />;
      case 'warning': return <AlertTriangle className="text-orange-600" size={24} />;
      case 'success': return <CheckCircle className="text-green-600" size={24} />;
      default: return <Clock className="text-slate-600" size={24} />;
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <button
                onClick={() => navigate('/')}
                className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-slate-200 to-slate-300 hover:from-slate-300 hover:to-slate-400 rounded-lg transition-all font-medium"
              >
                <ArrowLeft size={20} />
                Back to Dashboard
              </button>
              <div>
                <h1 className="text-3xl font-bold text-slate-900 flex items-center gap-2">
                  <AlertCircle className="text-orange-600" size={32} />
                  Alerts & Exceptions
                </h1>
                <p className="text-slate-600 mt-1">Rule-based KPI monitoring and threshold violations</p>
              </div>
            </div>
            <div className="text-right">
              <div className="text-3xl font-bold text-slate-900">{alerts.filter(a => a.status === 'open').length}</div>
              <div className="text-sm text-slate-600">Open Alerts</div>
            </div>
          </div>
        </div>

        {/* Filters */}
        <div className="bg-white rounded-lg shadow p-4">
          <div className="flex gap-3">
            <button
              onClick={() => setFilter('all')}
              className={`px-4 py-2 rounded-lg transition-colors ${
                filter === 'all'
                  ? 'bg-indigo-600 text-white'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              All ({alerts.length})
            </button>
            <button
              onClick={() => setFilter('open')}
              className={`px-4 py-2 rounded-lg transition-colors ${
                filter === 'open'
                  ? 'bg-orange-600 text-white'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              Open ({alerts.filter(a => a.status === 'open').length})
            </button>
            <button
              onClick={() => setFilter('reviewed')}
              className={`px-4 py-2 rounded-lg transition-colors ${
                filter === 'reviewed'
                  ? 'bg-green-600 text-white'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              Reviewed ({alerts.filter(a => a.status === 'reviewed').length})
            </button>
          </div>
        </div>

        {/* Alerts List */}
        <div className="space-y-4">
          {filteredAlerts.map(alert => (
            <div
              key={alert.id}
              className={`bg-white rounded-lg shadow border-l-4 ${getSeverityColor(alert.severity)} p-6`}
            >
              <div className="flex items-start gap-4">
                {getSeverityIcon(alert.severity)}
                <div className="flex-1">
                  <div className="flex items-start justify-between mb-2">
                    <div>
                      <h3 className="text-xl font-bold text-slate-900">{alert.kpi}</h3>
                      <p className="text-sm text-slate-600">Period: {alert.period} • Date: {alert.date}</p>
                    </div>
                    <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                      alert.status === 'open' 
                        ? 'bg-orange-100 text-orange-700' 
                        : 'bg-green-100 text-green-700'
                    }`}>
                      {alert.status === 'open' ? 'Open' : 'Reviewed'}
                    </span>
                  </div>
                  
                  <div className="grid grid-cols-2 gap-4 mb-4">
                    <div>
                      <span className="text-sm text-slate-600">Actual Value:</span>
                      <span className="ml-2 font-semibold text-slate-900">{alert.value}{alert.value > 10 ? '%' : ''}</span>
                    </div>
                    <div>
                      <span className="text-sm text-slate-600">Threshold:</span>
                      <span className="ml-2 font-semibold text-slate-900">{alert.threshold}{alert.threshold > 10 ? '%' : ''}</span>
                    </div>
                  </div>
                  
                  <div className="bg-white rounded-lg p-3 border border-slate-200">
                    <div className="text-xs font-semibold text-slate-600 mb-1">SUGGESTED ACTION</div>
                    <div className="text-sm text-slate-900">{alert.action}</div>
                  </div>
                  
                  {alert.status === 'open' && (
                    <div className="mt-4 flex gap-3">
                      <button className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors text-sm">
                        Mark as Reviewed
                      </button>
                      <button className="px-4 py-2 bg-slate-100 text-slate-700 rounded-lg hover:bg-slate-200 transition-colors text-sm">
                        View Details
                      </button>
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Alerts;
