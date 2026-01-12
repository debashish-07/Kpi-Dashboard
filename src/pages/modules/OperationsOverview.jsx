/**
 * PILLAR 2: DOMAIN MODULE - OPERATIONS
 * 
 * Owned by: Operations Manager
 * Purpose: Work order execution tracking, ageing analysis, operational efficiency
 * System of Record: work_orders.csv (read-only via backend API)
 * 
 * Governance Rules (PILLAR 3):
 * - WO Ageing > 3 days = warning state
 * - WO Ageing > 4 days = critical, escalate to Workflow (Pillar 4)
 * - Efficiency < 90% = watch state
 * - Capacity > 95% = resource warning
 * 
 * Extensibility (PILLAR 6):
 * - Thresholds configurable in backend config/kpi_config.json
 * - Custom calculation rules in backend_modules/kpi_calculator.py
 * - Module registration in config/modules_registry.json
 * 
 * Integration:
 * - Fetches data: GET /api/modules/operations/summary
 * - Triggers escalation via: POST /api/modules/workflows/inbox (if breach)
 * - Reports data to: Pillar 5 (ReportingCenter)
 * - Validates rules via: Pillar 3 (Governance)
 */

import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Factory, AlertCircle, TrendingUp, BarChart2, Clock } from 'lucide-react';
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const OperationsOverview = () => {
  const navigate = useNavigate();
  
  const operationsData = [
    { month: 'Jan', orders: 58, ageing: 1.9, efficiency: 94, capacity: 85 },
    { month: 'Feb', orders: 56, ageing: 2.5, efficiency: 92, capacity: 87 },
    { month: 'Mar', orders: 64, ageing: 2.1, efficiency: 96, capacity: 90 }
  ];

  const kpis = [
    { label: 'Orders Processed (Q1)', value: 178, target: 150, status: 'excellent' },
    { label: 'WO Ageing (Days)', value: 2.1, target: 2.0, status: 'normal' },
    { label: 'Operational Efficiency (%)', value: 94, target: 90, status: 'excellent' },
    { label: 'Capacity Utilization (%)', value: 87, target: 85, status: 'excellent' }
  ];

  return (
    <div className="space-y-6 p-6 bg-slate-50">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button onClick={() => navigate('/')} className="p-2 hover:bg-slate-200 rounded-lg">
            <ArrowLeft size={24} />
          </button>
          <div>
            <h1 className="text-3xl font-bold text-slate-900">Operations Management</h1>
            <p className="text-slate-600 mt-1">Day-to-day operational execution (Work Orders, Ageing, OTD)</p>
          </div>
        </div>
        <Factory className="text-blue-600" size={48} />
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {kpis.map((kpi, idx) => (
          <div key={idx} className="bg-white rounded-lg p-6 shadow-sm border border-slate-200 hover:shadow-md transition-shadow">
            <div className="flex items-center justify-between mb-2">
              <p className="text-sm text-slate-600 font-medium">{kpi.label}</p>
              {kpi.status === 'excellent' && <TrendingUp className="text-green-500" size={20} />}
            </div>
            <p className="text-2xl font-bold text-slate-900">{kpi.value}</p>
            <p className="text-xs text-slate-500 mt-1">Target: {kpi.target}</p>
            <div className={`mt-2 px-2 py-1 rounded text-xs font-semibold inline-block ${
              kpi.status === 'excellent' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'
            }`}>
              {kpi.status === 'excellent' ? '✓ On Track' : '⚠ Monitor'}
            </div>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
          <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
            <BarChart2 size={20} /> Orders & Ageing Trend
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={operationsData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="orders" fill="#3B82F6" />
              <Bar dataKey="ageing" fill="#EF4444" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
          <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
            <TrendingUp size={20} /> Efficiency & Capacity
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={operationsData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="efficiency" stroke="#10B981" strokeWidth={2} />
              <Line type="monotone" dataKey="capacity" stroke="#F59E0B" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Recent Exceptions */}
      <div className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
        <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
          <AlertCircle className="text-orange-500" size={20} /> Operational Exceptions
        </h3>
        <div className="space-y-3">
          {[
            { item: 'WO-2026-145', status: 'At Risk', age: '4.2 days', action: 'Expedite Approval' },
            { item: 'WO-2026-142', status: 'On Track', age: '2.1 days', action: 'Monitor' },
            { item: 'WO-2026-140', status: 'Blocked', age: '3.8 days', action: 'Escalate' }
          ].map((exc, idx) => (
            <div key={idx} className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border border-slate-200">
              <div>
                <p className="font-semibold text-slate-900">{exc.item}</p>
                <p className="text-sm text-slate-600">Ageing: {exc.age}</p>
              </div>
              <div className="text-right">
                <p className={`text-sm font-semibold ${
                  exc.status === 'On Track' ? 'text-green-600' : exc.status === 'At Risk' ? 'text-orange-600' : 'text-red-600'
                }`}>{exc.status}</p>
                <button className="text-xs text-blue-600 hover:underline mt-1">{exc.action}</button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default OperationsOverview;
