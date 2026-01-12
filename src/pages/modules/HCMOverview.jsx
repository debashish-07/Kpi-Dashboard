import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Users, TrendingDown, BarChart2 } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const HCMOverview = () => {
  const navigate = useNavigate();
  
  const attritionData = [
    { month: 'Jan', headcount: 65, joined: 2, left: 1, attrition: 1.5 },
    { month: 'Feb', headcount: 66, joined: 1, left: 0, attrition: 0 },
    { month: 'Mar', headcount: 67, joined: 2, left: 1, attrition: 1.5 }
  ];

  const kpis = [
    { label: 'Total Headcount', value: 67, target: 70, status: 'normal' },
    { label: 'Monthly Attrition Rate (%)', value: 1.5, target: 2.0, status: 'excellent' },
    { label: 'New Hires (Q1)', value: 5, target: 6, status: 'normal' },
    { label: 'Employee Satisfaction Score', value: 4.2, target: 4.0, status: 'excellent' }
  ];

  return (
    <div className="space-y-6 p-6 bg-slate-50">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button onClick={() => navigate('/')} className="p-2 hover:bg-slate-200 rounded-lg">
            <ArrowLeft size={24} />
          </button>
          <div>
            <h1 className="text-3xl font-bold text-slate-900">Human Capital Management</h1>
            <p className="text-slate-600 mt-1">Track workforce metrics (performance, attrition, capacity)</p>
          </div>
        </div>
        <Users className="text-blue-600" size={48} />
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {kpis.map((kpi, idx) => (
          <div key={idx} className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
            <p className="text-sm text-slate-600 font-medium mb-2">{kpi.label}</p>
            <p className="text-2xl font-bold text-slate-900">{kpi.value}</p>
            <p className="text-xs text-slate-500 mt-1">Target: {kpi.target}</p>
            <div className={`mt-2 px-2 py-1 rounded text-xs font-semibold inline-block ${
              kpi.status === 'excellent' ? 'bg-green-100 text-green-700' : 'bg-blue-100 text-blue-700'
            }`}>
              {kpi.status === 'excellent' ? '✓ Excellent' : '○ Normal'}
            </div>
          </div>
        ))}
      </div>

      {/* Attrition Trend */}
      <div className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
        <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
          <BarChart2 size={20} /> Headcount & Attrition Trend
        </h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={attritionData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="month" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="headcount" fill="#3B82F6" />
            <Bar dataKey="attrition" fill="#EF4444" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Department Summary */}
      <div className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
        <h3 className="text-lg font-semibold text-slate-900 mb-4">Department Headcount</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { dept: 'Operations', count: 24, growth: '+2' },
            { dept: 'Sales', count: 18, growth: '+1' },
            { dept: 'Logistics', count: 15, growth: '0' },
            { dept: 'Finance', count: 10, growth: '+2' }
          ].map((dept, idx) => (
            <div key={idx} className="p-4 bg-slate-50 rounded-lg border border-slate-200 text-center">
              <p className="text-sm text-slate-600 mb-1">{dept.dept}</p>
              <p className="text-2xl font-bold text-slate-900">{dept.count}</p>
              <p className="text-xs text-green-600 font-semibold mt-1">{dept.growth}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default HCMOverview;
