import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Truck, AlertCircle, TrendingUp, CheckCircle } from 'lucide-react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const SalesOverview = () => {
  const navigate = useNavigate();
  
  const deliveryData = [
    { month: 'Jan', delivered: 58, onTime: 100, late: 0, delayed: 0 },
    { month: 'Feb', delivered: 56, onTime: 100, late: 0, delayed: 0 },
    { month: 'Mar', delivered: 64, onTime: 95, late: 3, delayed: 2 }
  ];

  const kpis = [
    { label: 'On-Time Delivery Rate', value: '98.3%', target: '95%', status: 'excellent' },
    { label: 'Orders Delivered (Q1)', value: 178, target: 150, status: 'excellent' },
    { label: 'Avg Delivery Time (Days)', value: 3.2, target: 4.0, status: 'excellent' },
    { label: 'Fulfillment Rate (%)', value: 99.4, target: 98, status: 'excellent' }
  ];

  return (
    <div className="space-y-6 p-6 bg-slate-50">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button onClick={() => navigate('/')} className="p-2 hover:bg-slate-200 rounded-lg">
            <ArrowLeft size={24} />
          </button>
          <div>
            <h1 className="text-3xl font-bold text-slate-900">Sales & Order Management</h1>
            <p className="text-slate-600 mt-1">Track demand, fulfillment, and delivery performance</p>
          </div>
        </div>
        <Truck className="text-green-600" size={48} />
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {kpis.map((kpi, idx) => (
          <div key={idx} className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
            <div className="flex items-center justify-between mb-2">
              <p className="text-sm text-slate-600 font-medium">{kpi.label}</p>
              <CheckCircle className="text-green-500" size={20} />
            </div>
            <p className="text-2xl font-bold text-slate-900">{kpi.value}</p>
            <p className="text-xs text-slate-500 mt-1">Target: {kpi.target}</p>
            <div className="mt-2 px-2 py-1 rounded text-xs font-semibold inline-block bg-green-100 text-green-700">
              ✓ Excellent
            </div>
          </div>
        ))}
      </div>

      {/* Delivery Performance Chart */}
      <div className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
        <h3 className="text-lg font-semibold text-slate-900 mb-4">Delivery Performance Trend</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={deliveryData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="month" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="delivered" stroke="#3B82F6" strokeWidth={2} />
            <Line type="monotone" dataKey="onTime" stroke="#10B981" strokeWidth={2} />
            <Line type="monotone" dataKey="late" stroke="#EF4444" strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Recent Deliveries Status */}
      <div className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
        <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
          <CheckCircle className="text-green-500" size={20} /> Recent Deliveries
        </h3>
        <div className="space-y-3">
          {[
            { order: 'SO-2026-567', customer: 'ABC Corp', dueDate: '2026-01-15', status: 'Delivered' },
            { order: 'SO-2026-566', customer: 'XYZ Ltd', dueDate: '2026-01-14', status: 'In Transit' },
            { order: 'SO-2026-565', customer: 'Tech Inc', dueDate: '2026-01-13', status: 'Delivered' }
          ].map((del, idx) => (
            <div key={idx} className="flex items-center justify-between p-3 bg-slate-50 rounded-lg">
              <div>
                <p className="font-semibold text-slate-900">{del.order}</p>
                <p className="text-sm text-slate-600">{del.customer}</p>
              </div>
              <div className="text-right">
                <p className="text-xs text-slate-600">{del.dueDate}</p>
                <span className={`text-xs font-semibold ${del.status === 'Delivered' ? 'text-green-600' : 'text-blue-600'}`}>
                  {del.status}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default SalesOverview;
