import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, BarChart2, Download } from 'lucide-react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const ChartsView = () => {
  const navigate = useNavigate();

  const revenueData = [
    { quarter: 'Q1 2025', revenue: 358, orders: 142 },
    { quarter: 'Q2 2025', revenue: 385, orders: 156 },
    { quarter: 'Q3 2025', revenue: 388, orders: 148 },
    { quarter: 'Q4 2025', revenue: 409, orders: 165 },
    { quarter: 'Q1 2026', revenue: 405, orders: 178 },
    { quarter: 'Q2 2026', revenue: 435, orders: 192 },
    { quarter: 'Q3 2026', revenue: 438, orders: 185 },
    { quarter: 'Q4 2026', revenue: 460, orders: 198 }
  ];

  const otdData = [
    { quarter: 'Q1 2025', otd: 92.0, target: 95 },
    { quarter: 'Q2 2025', otd: 93.7, target: 95 },
    { quarter: 'Q3 2025', otd: 90.7, target: 95 },
    { quarter: 'Q4 2025', otd: 92.0, target: 95 },
    { quarter: 'Q1 2026', otd: 98.3, target: 95 },
    { quarter: 'Q2 2026', otd: 96.7, target: 95 },
    { quarter: 'Q3 2026', otd: 93.3, target: 95 },
    { quarter: 'Q4 2026', otd: 94.9, target: 95 }
  ];

  const ageingData = [
    { quarter: 'Q1 2025', ageing: 2.9 },
    { quarter: 'Q2 2025', ageing: 2.4 },
    { quarter: 'Q3 2025', ageing: 2.8 },
    { quarter: 'Q4 2025', ageing: 2.7 },
    { quarter: 'Q1 2026', ageing: 2.2 },
    { quarter: 'Q2 2026', ageing: 1.7 },
    { quarter: 'Q3 2026', ageing: 2.3 },
    { quarter: 'Q4 2026', ageing: 2.1 }
  ];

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
                  <BarChart2 className="text-indigo-600" size={32} />
                  Charts & Trends
                </h1>
                <p className="text-slate-600 mt-1">Visual analytics for presentations</p>
              </div>
            </div>
            <button className="px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors flex items-center gap-2">
              <Download size={20} />
              Export as PNG
            </button>
          </div>
        </div>

        {/* Revenue Trend */}
        <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
          <h2 className="text-2xl font-bold text-slate-900 mb-6">Revenue Trend (FY 2025-26)</h2>
          <ResponsiveContainer width="100%" height={350}>
            <LineChart data={revenueData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="quarter" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="revenue" stroke="#4f46e5" strokeWidth={3} name="Revenue ($K)" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Orders Processed */}
        <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
          <h2 className="text-2xl font-bold text-slate-900 mb-6">Orders Processed</h2>
          <ResponsiveContainer width="100%" height={350}>
            <BarChart data={revenueData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="quarter" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="orders" fill="#10b981" name="Orders" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* On-Time Delivery Performance */}
        <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
          <h2 className="text-2xl font-bold text-slate-900 mb-6">On-Time Delivery Performance</h2>
          <ResponsiveContainer width="100%" height={350}>
            <LineChart data={otdData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="quarter" />
              <YAxis domain={[85, 100]} />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="otd" stroke="#8b5cf6" strokeWidth={3} name="OTD (%)" />
              <Line type="monotone" dataKey="target" stroke="#ef4444" strokeWidth={2} strokeDasharray="5 5" name="Target (95%)" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Work Order Ageing */}
        <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
          <h2 className="text-2xl font-bold text-slate-900 mb-6">Work Order Ageing Trend</h2>
          <ResponsiveContainer width="100%" height={350}>
            <BarChart data={ageingData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="quarter" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="ageing" fill="#f59e0b" name="Ageing (Days)" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

export default ChartsView;
