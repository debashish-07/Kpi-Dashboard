import React from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { ArrowLeft, Calendar, Download } from 'lucide-react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const MonthlyReport = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  
  const year = searchParams.get('year') || '2026';
  const quarter = searchParams.get('quarter') || 'Q1';

  const monthlyDataMap = {
    '2025-Q1': [
      { month: 'Jan', revenue: 118, orders: 45, woa: 2.8, otd: 92, planActual: 92, type: 'Actual' },
      { month: 'Feb', revenue: 115, orders: 48, woa: 3.1, otd: 91, planActual: 93, type: 'Actual' },
      { month: 'Mar', revenue: 125, orders: 49, woa: 2.9, otd: 93, planActual: 91, type: 'Actual' }
    ],
    '2025-Q2': [
      { month: 'Apr', revenue: 122, orders: 52, woa: 2.5, otd: 95, planActual: 94, type: 'Actual' },
      { month: 'May', revenue: 128, orders: 51, woa: 2.3, otd: 94, planActual: 95, type: 'Actual' },
      { month: 'Jun', revenue: 135, orders: 53, woa: 2.4, otd: 92, planActual: 93, type: 'Actual' }
    ],
    '2026-Q1': [
      { month: 'Jan', revenue: 132, orders: 58, woa: 1.9, otd: 100, planActual: 95, type: 'Actual' },
      { month: 'Feb', revenue: 128, orders: 56, woa: 2.5, otd: 100, planActual: 96, type: 'Projected' },
      { month: 'Mar', revenue: 145, orders: 64, woa: 2.1, otd: 95, planActual: 94, type: 'Projected' }
    ],
    '2026-Q2': [
      { month: 'Apr', revenue: 138, orders: 62, woa: 1.8, otd: 100, planActual: 95, type: 'Projected' },
      { month: 'May', revenue: 142, orders: 65, woa: 1.7, otd: 95.2, planActual: 97, type: 'Projected' },
      { month: 'Jun', revenue: 155, orders: 65, woa: 1.7, otd: 95, planActual: 96, type: 'Projected' }
    ]
  };

  const monthlyData = monthlyDataMap[`${year}-${quarter}`] || monthlyDataMap['2026-Q1'];

  const getWOAColor = (woa) => {
    if (woa <= 2.0) return 'text-green-600 bg-green-50';
    if (woa <= 2.5) return 'text-blue-600 bg-blue-50';
    return 'text-orange-600 bg-orange-50';
  };

  const getOTDColor = (otd) => {
    if (otd >= 95) return 'text-green-600 bg-green-50';
    if (otd >= 90) return 'text-blue-600 bg-blue-50';
    return 'text-orange-600 bg-orange-50';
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
                  <Calendar className="text-indigo-600" size={32} />
                  Monthly Report: {quarter} {year}
                </h1>
                <p className="text-slate-600 mt-1">Detailed monthly breakdown and trends</p>
              </div>
            </div>
            <div className="flex gap-3">
              <button className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors flex items-center gap-2">
                <Download size={18} />
                Export PDF
              </button>
              <button className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center gap-2">
                <Download size={18} />
                Export Excel
              </button>
            </div>
          </div>
        </div>

        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
            <div className="text-sm text-slate-600 mb-1">Total Revenue</div>
            <div className="text-3xl font-bold text-slate-900">
              ${monthlyData.reduce((sum, m) => sum + m.revenue, 0)}K
            </div>
          </div>
          <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
            <div className="text-sm text-slate-600 mb-1">Total Orders</div>
            <div className="text-3xl font-bold text-slate-900">
              {monthlyData.reduce((sum, m) => sum + m.orders, 0)}
            </div>
          </div>
          <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
            <div className="text-sm text-slate-600 mb-1">Avg OTD</div>
            <div className="text-3xl font-bold text-slate-900">
              {(monthlyData.reduce((sum, m) => sum + m.otd, 0) / monthlyData.length).toFixed(1)}%
            </div>
          </div>
          <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
            <div className="text-sm text-slate-600 mb-1">Avg WOA</div>
            <div className="text-3xl font-bold text-slate-900">
              {(monthlyData.reduce((sum, m) => sum + m.woa, 0) / monthlyData.length).toFixed(1)} days
            </div>
          </div>
        </div>

        {/* Monthly Data Table */}
        <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
          <h2 className="text-2xl font-bold text-slate-900 mb-6">Monthly Performance</h2>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="bg-slate-100">
                  <th className="px-4 py-3 text-left font-semibold text-slate-700">Month</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">Revenue ($K)</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">Orders</th>
                  <th className="px-4 py-3 text-center font-semibold text-slate-700">WOA (Days)</th>
                  <th className="px-4 py-3 text-center font-semibold text-slate-700">OTD (%)</th>
                  <th className="px-4 py-3 text-center font-semibold text-slate-700">Plan vs Actual</th>
                </tr>
              </thead>
              <tbody>
                {monthlyData.map((row, idx) => (
                  <tr key={idx} className="border-t hover:bg-slate-50">
                    <td className="px-4 py-3 font-semibold text-slate-900">{row.month}</td>
                    <td className="px-4 py-3 text-right font-medium">${row.revenue}</td>
                    <td className="px-4 py-3 text-right">{row.orders}</td>
                    <td className="px-4 py-3 text-center">
                      <span className={`px-3 py-1 rounded-full text-sm font-medium ${getWOAColor(row.woa)}`}>
                        {row.woa}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-center">
                      <span className={`px-3 py-1 rounded-full text-sm font-medium ${getOTDColor(row.otd)}`}>
                        {row.otd}%
                      </span>
                    </td>
                    <td className="px-4 py-3 text-center">{row.planActual}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Charts */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
            <h3 className="text-lg font-bold text-slate-900 mb-4">Revenue Trend</h3>
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={monthlyData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="revenue" stroke="#4f46e5" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>

          <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
            <h3 className="text-lg font-bold text-slate-900 mb-4">WO Ageing</h3>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={monthlyData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="woa" fill="#f59e0b" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MonthlyReport;
