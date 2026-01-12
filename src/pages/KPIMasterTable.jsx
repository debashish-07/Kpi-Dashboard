import React, { useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, FileText, TrendingUp, Download } from 'lucide-react';

const KPIMasterTable = () => {
  const navigate = useNavigate();

  // KPI Master Definition - Source of Truth
  const kpiMaster = useMemo(() => [
    {
      id: 1,
      activity: 'Revenue',
      function: 'Sales',
      target: 1700,
      uom: '$K',
      parameter: 'Sum of all delivery invoices (Gross)',
      apr25: 122, may25: 128, jun25: 135, jul25: 130, aug25: 133, sep25: 125,
      oct25: 129, nov25: 138, dec25: 142, jan26: 132, feb26: 128, mar26: 145,
      overall: 1540,
      status: 'Normal'
    },
    {
      id: 2,
      activity: 'Orders Processed',
      function: 'Operations',
      target: 600,
      uom: 'Count',
      parameter: 'Total work orders completed in period',
      apr25: 52, may25: 51, jun25: 53, jul25: 49, aug25: 51, sep25: 48,
      oct25: 54, nov25: 56, dec25: 55, jan26: 58, feb26: 56, mar26: 64,
      overall: 611,
      status: 'Normal'
    },
    {
      id: 3,
      activity: 'On-Time Delivery (OTD)',
      function: 'Delivery',
      target: 95,
      uom: '%',
      parameter: 'Orders delivered by promised date / Total orders * 100',
      apr25: 95, may25: 94, jun25: 92, jul25: 93, aug25: 91, sep25: 88,
      oct25: 92, nov25: 93, dec25: 91, jan26: 100, feb26: 100, mar26: 95,
      overall: 92.1,
      status: 'Warning'
    },
    {
      id: 4,
      activity: 'Work Order Ageing',
      function: 'Operations',
      target: 2.5,
      uom: 'Days',
      parameter: 'Average days WO remains in system (creation to completion)',
      apr25: 2.5, may25: 2.3, jun25: 2.4, jul25: 2.6, aug25: 2.9, sep25: 3.0,
      oct25: 2.7, nov25: 2.5, dec25: 2.8, jan26: 1.9, feb26: 2.5, mar26: 2.1,
      overall: 2.7,
      status: 'Warning'
    },
    {
      id: 5,
      activity: 'Employee Attrition',
      function: 'HR',
      target: 2.0,
      uom: '%',
      parameter: '(Employees left / Average headcount) * 100',
      apr25: 2.4, may25: 2.4, jun25: 2.4, jul25: 2.7, aug25: 2.7, sep25: 2.7,
      oct25: 2.1, nov25: 2.1, dec25: 2.1, jan26: 2.1, feb26: 2.1, mar26: 2.1,
      overall: 2.4,
      status: 'Normal'
    },
    {
      id: 6,
      activity: 'Plan vs Actual Revenue',
      function: 'Finance',
      target: 95,
      uom: '%',
      parameter: 'Actual revenue / Planned revenue * 100',
      apr25: 94, may25: 95, jun25: 93, jul25: 92, aug25: 94, sep25: 91,
      oct25: 93, nov25: 94, dec25: 92, jan26: 95, feb26: 96, mar26: 94,
      overall: 93.3,
      status: 'Warning'
    }
  ], []);

  const months = ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar'];
  const monthKeys = ['apr25', 'may25', 'jun25', 'jul25', 'aug25', 'sep25', 'oct25', 'nov25', 'dec25', 'jan26', 'feb26', 'mar26'];

  const getStatusColor = (status) => {
    switch (status) {
      case 'Excellent': return 'bg-green-100 text-green-800 border-green-300';
      case 'Normal': return 'bg-blue-100 text-blue-800 border-blue-300';
      case 'Warning': return 'bg-orange-100 text-orange-800 border-orange-300';
      case 'Critical': return 'bg-red-100 text-red-800 border-red-300';
      default: return 'bg-slate-100 text-slate-800 border-slate-300';
    }
  };

  const getValueColor = (value, target, uom) => {
    if (uom === '%' || uom === 'Days' || uom === '$K') {
      if (uom === 'Days') {
        return value <= target ? 'text-green-600' : 'text-orange-600';
      } else if (uom === '%') {
        return value >= target ? 'text-green-600' : 'text-orange-600';
      } else {
        return value >= target ? 'text-green-600' : 'text-slate-600';
      }
    }
    return 'text-slate-600';
  };

  return (
    <div className="min-h-screen bg-slate-50 p-6">
      <div className="max-w-[1600px] mx-auto space-y-6">
        {/* Header */}
        <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-4">
              <button
                onClick={() => navigate('/')}
                className="flex items-center gap-2 px-4 py-2 bg-slate-100 hover:bg-slate-200 rounded-lg transition-colors"
              >
                <ArrowLeft size={20} />
                Back
              </button>
              <div>
                <h1 className="text-3xl font-bold text-slate-900 flex items-center gap-2">
                  <FileText className="text-indigo-600" size={32} />
                  Company Objective KPI Master Table
                </h1>
                <p className="text-slate-600 mt-1">Source of Truth - All dashboards, reports, charts, and alerts derive from this table</p>
              </div>
            </div>
            <button className="px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors flex items-center gap-2">
              <Download size={20} />
              Export Master
            </button>
          </div>

          <div className="mt-4 p-3 bg-indigo-50 border border-indigo-300 rounded-lg">
            <div className="text-sm text-indigo-900">
              <strong>Architecture Note:</strong> This table is the master definition layer. KPI Master → Dashboards (derived) → Reports → Charts → Alerts → AI Insights.
              Nothing bypasses this table. All KPI values are calculated from parameters defined here.
            </div>
          </div>
        </div>

        {/* KPI Master Table */}
        <div className="bg-white rounded-lg shadow overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full border-collapse text-sm">
              <thead className="bg-gradient-to-r from-indigo-700 to-purple-700 text-white sticky top-0 z-10 shadow-lg">
                <tr>
                  <th className="px-4 py-3 text-left font-semibold border-r border-indigo-500 sticky left-0 z-20 bg-indigo-600">Activity (KPI Name)</th>
                  <th className="px-4 py-3 text-left font-semibold border-r border-indigo-500 sticky left-48 z-20 bg-indigo-600">Function</th>
                  <th className="px-4 py-3 text-center font-semibold border-r border-indigo-500">Target</th>
                  <th className="px-4 py-3 text-center font-semibold border-r border-indigo-500">UOM</th>
                  <th className="px-4 py-3 text-left font-semibold border-r border-indigo-500 min-w-64">Parameter (Calculation Logic)</th>
                  {monthKeys.map((key, idx) => (
                    <th key={key} className={`px-3 py-3 text-center font-semibold border-r border-indigo-400 min-w-12 ${key === 'jan26' ? 'bg-green-600' : 'bg-amber-600'}`}>
                      <div>{months[idx]}</div>
                      <div className="text-xs font-normal">{key === 'jan26' ? '✓ Actual' : '◑ Proj'}</div>
                    </th>
                  ))}
                  <th className="px-4 py-3 text-center font-semibold border-r border-indigo-500 bg-indigo-500 min-w-16 sticky right-20 z-20">Overall</th>
                  <th className="px-4 py-3 text-center font-semibold sticky right-0 z-20 bg-indigo-600 min-w-20">Status</th>
                </tr>
              </thead>
              <tbody>
                {kpiMaster.map((kpi, idx) => (
                  <tr key={kpi.id} className={idx % 2 === 0 ? 'bg-white' : 'bg-slate-50 hover:bg-slate-100'}>
                    <td className="px-4 py-3 font-semibold text-slate-900 border-r border-slate-200 sticky left-0 z-20 bg-inherit">{kpi.activity}</td>
                    <td className="px-4 py-3 text-slate-700 border-r border-slate-200 sticky left-48 z-20 bg-inherit">{kpi.function}</td>
                    <td className="px-4 py-3 text-center font-medium border-r border-slate-200">{kpi.target}</td>
                    <td className="px-4 py-3 text-center border-r border-slate-200">{kpi.uom}</td>
                    <td className="px-4 py-3 text-slate-600 border-r border-slate-200 text-xs">{kpi.parameter}</td>
                    {monthKeys.map((key) => (
                      <td key={key} className={`px-3 py-3 text-center font-medium border-r border-slate-200 ${key === 'jan26' ? 'bg-green-50' : 'bg-amber-50'} ${getValueColor(kpi[key], kpi.target, kpi.uom)}`}>
                        {typeof kpi[key] === 'number' && kpi.uom === '%' ? `${kpi[key]}%` : kpi[key]}
                      </td>
                    ))}
                    <td className={`px-4 py-3 text-center font-bold border-r border-slate-200 sticky right-20 z-20 bg-inherit ${getValueColor(kpi.overall, kpi.target, kpi.uom)}`}>
                      {typeof kpi.overall === 'number' && kpi.uom === '%' ? `${kpi.overall}%` : kpi.overall}
                    </td>
                    <td className="px-4 py-3 text-center sticky right-0 z-20 bg-inherit">
                      <span className={`px-2 py-1 rounded-full text-xs font-semibold border ${getStatusColor(kpi.status)}`}>
                        {kpi.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Key Insights */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
            <h3 className="font-semibold text-slate-900 mb-3 flex items-center gap-2">
              <TrendingUp size={20} className="text-green-600" />
              KPIs Meeting Target
            </h3>
            <div className="text-3xl font-bold text-green-600">3 of 6</div>
            <p className="text-sm text-slate-600 mt-2">Revenue, Orders, Attrition</p>
          </div>

          <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
            <h3 className="font-semibold text-slate-900 mb-3 flex items-center gap-2">
              <TrendingUp size={20} className="text-orange-600" />
              KPIs Below Target
            </h3>
            <div className="text-3xl font-bold text-orange-600">3 of 6</div>
            <p className="text-sm text-slate-600 mt-2">OTD, WO Ageing, Plan vs Actual</p>
          </div>

          <div className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6">
            <h3 className="font-semibold text-slate-900 mb-3">Architecture Benefit</h3>
            <p className="text-sm text-slate-600">Single source of truth ensures consistency across all views, eliminates KPI calculation conflicts, and enables audit-ready reporting.</p>
          </div>
        </div>

        {/* Documentation */}
        <div className="bg-indigo-50 border border-indigo-300 rounded-lg p-6">
          <h3 className="font-bold text-slate-900 mb-3">How This Table Works</h3>
          <div className="space-y-2 text-sm text-slate-700">
            <p><strong>Activity:</strong> Name of the KPI being tracked</p>
            <p><strong>Function:</strong> Business function responsible for this KPI</p>
            <p><strong>Target:</strong> Desired value for this KPI</p>
            <p><strong>UOM:</strong> Unit of measurement (%, Days, $K, Count)</p>
            <p><strong>Parameter:</strong> Calculation logic and business rule definition</p>
            <p><strong>Monthly Values (Apr–Mar):</strong> Actual values for each month</p>
            <p><strong>Overall:</strong> Yearly aggregate (system-calculated from monthly values)</p>
            <p><strong>Status:</strong> Automated comparison of Overall vs Target</p>
          </div>
          <div className="mt-4 p-3 bg-white rounded border border-indigo-200">
            <strong className="text-indigo-900">Data Flow:</strong>
            <p className="text-indigo-800 mt-1">KPI Master → Dashboard (derived) → Quarterly Report (filtered) → Monthly Breakdown (filtered) → Charts (visualized) → Alerts (rule-checked) → AI Insights (optional)</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default KPIMasterTable;
