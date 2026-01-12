import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, FileText, TrendingUp, TrendingDown, Minus } from 'lucide-react';

const KPISummary = () => {
  const navigate = useNavigate();

  const yearlyData = [
    { year: '2025', revenue: 1540, orders: 611, otd: 92.1, ageing: 2.7, attrition: 2.5, status: 'Normal', type: 'Actual' },
    { year: '2026 (Jan only)', revenue: 132, orders: 58, otd: 100, ageing: 1.9, attrition: 2.5, status: 'Excellent', type: 'Actual' }
  ];

  const quarterlyData = [
    { period: 'Q1 2025', revenue: 358, orders: 142, otd: 92.0, ageing: 2.9, attrition: 2.8, plan: 350, actual: 358, variance: '+2.3%', status: 'Warning', type: 'Actual' },
    { period: 'Q2 2025', revenue: 385, orders: 156, otd: 93.7, ageing: 2.4, attrition: 2.4, plan: 380, actual: 385, variance: '+1.3%', status: 'Normal', type: 'Actual' },
    { period: 'Q3 2025', revenue: 388, orders: 148, otd: 90.7, ageing: 2.8, attrition: 2.7, plan: 390, actual: 388, variance: '-0.5%', status: 'Warning', type: 'Actual' },
    { period: 'Q4 2025', revenue: 409, orders: 165, otd: 92.0, ageing: 2.7, attrition: 2.1, plan: 400, actual: 409, variance: '+2.3%', status: 'Normal', type: 'Actual' },
    { period: 'Q1 2026', revenue: 132, orders: 58, otd: 100, ageing: 1.9, attrition: 2.5, plan: 130, actual: 132, variance: '+1.5%', status: 'Excellent', type: 'Actual' },
    { period: 'Q2 2026', revenue: 415, orders: 192, otd: 96.7, ageing: 1.7, attrition: 1.8, plan: 430, actual: 415, variance: '-3.5%', status: 'Excellent', type: 'Projected' },
    { period: 'Q3 2026', revenue: 438, orders: 185, otd: 93.3, ageing: 2.3, attrition: 2.2, plan: 435, actual: 438, variance: '+0.7%', status: 'Normal', type: 'Projected' },
    { period: 'Q4 2026', revenue: 460, orders: 198, otd: 94.9, ageing: 2.1, attrition: 1.6, plan: 455, actual: 460, variance: '+1.1%', status: 'Normal', type: 'Projected' }
  ];

  const getStatusColor = (status) => {
    switch (status) {
      case 'Excellent': return 'text-green-600 bg-green-50';
      case 'Normal': return 'text-blue-600 bg-blue-50';
      case 'Warning': return 'text-orange-600 bg-orange-50';
      case 'Critical': return 'text-red-600 bg-red-50';
      default: return 'text-slate-600 bg-slate-50';
    }
  };

  const getVarianceIcon = (variance) => {
    if (variance.startsWith('+')) return <TrendingUp size={14} className="text-green-600" />;
    if (variance.startsWith('-')) return <TrendingDown size={14} className="text-red-600" />;
    return <Minus size={14} className="text-slate-600" />;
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
                  <FileText className="text-indigo-600" size={32} />
                  KPI Summary Table
                </h1>
                <p className="text-slate-600 mt-1">Comprehensive audit-ready KPI report</p>
              </div>
            </div>
            <button className="px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors">
              Export to Excel
            </button>
          </div>
        </div>

        {/* Yearly Summary */}
        <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
          <h2 className="text-2xl font-bold text-slate-900 mb-4">Yearly KPIs</h2>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="bg-slate-100">
                  <th className="px-4 py-3 text-left font-semibold text-slate-700">Year</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">Revenue ($K)</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">Orders</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">OTD (%)</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">WO Ageing (Days)</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">Attrition (%)</th>
                  <th className="px-4 py-3 text-center font-semibold text-slate-700">Status</th>
                </tr>
              </thead>
              <tbody>
                {yearlyData.map((row, idx) => (
                  <tr key={idx} className="border-t hover:bg-slate-50">
                    <td className="px-4 py-3 font-semibold text-slate-900">{row.year}</td>
                    <td className="px-4 py-3 text-right font-medium">${row.revenue}</td>
                    <td className="px-4 py-3 text-right">{row.orders}</td>
                    <td className="px-4 py-3 text-right">{row.otd}%</td>
                    <td className="px-4 py-3 text-right">{row.ageing}</td>
                    <td className="px-4 py-3 text-right">{row.attrition}%</td>
                    <td className="px-4 py-3 text-center">
                      <span className={`px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(row.status)}`}>
                        {row.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Quarterly Summary */}
        <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
          <h2 className="text-2xl font-bold text-slate-900 mb-4">Quarterly KPIs with Plan vs Actual</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-slate-100">
                  <th className="px-4 py-3 text-left font-semibold text-slate-700">Period</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">Revenue ($K)</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">Orders</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">OTD (%)</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">WO Ageing</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">Attrition (%)</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">Plan ($K)</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">Actual ($K)</th>
                  <th className="px-4 py-3 text-right font-semibold text-slate-700">Variance</th>
                  <th className="px-4 py-3 text-center font-semibold text-slate-700">Status</th>
                </tr>
              </thead>
              <tbody>
                {quarterlyData.map((row, idx) => (
                  <tr key={idx} className="border-t hover:bg-slate-50">
                    <td className="px-4 py-3 font-semibold text-slate-900">{row.period}</td>
                    <td className="px-4 py-3 text-right font-medium">${row.revenue}</td>
                    <td className="px-4 py-3 text-right">{row.orders}</td>
                    <td className="px-4 py-3 text-right">{row.otd}%</td>
                    <td className="px-4 py-3 text-right">{row.ageing} days</td>
                    <td className="px-4 py-3 text-right">{row.attrition}%</td>
                    <td className="px-4 py-3 text-right">${row.plan}</td>
                    <td className="px-4 py-3 text-right font-medium">${row.actual}</td>
                    <td className="px-4 py-3 text-right">
                      <div className="flex items-center justify-end gap-1">
                        {getVarianceIcon(row.variance)}
                        <span className={row.variance.startsWith('+') ? 'text-green-600' : 'text-red-600'}>
                          {row.variance}
                        </span>
                      </div>
                    </td>
                    <td className="px-4 py-3 text-center">
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(row.status)}`}>
                        {row.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export default KPISummary;
