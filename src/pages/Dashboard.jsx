import React, { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { useData } from '../context/DataContext';
import { TrendingUp, Download, Calendar, AlertCircle, CheckCircle, Clock, RefreshCw, Database, Activity, DollarSign, Package, FileText, BarChart2, ExternalLink, Eye } from 'lucide-react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import SystemHealthPanel from '../components/SystemHealthPanel';

const Dashboard = () => {
  const navigate = useNavigate();
  const { dashboardData, loading } = useData();
  const [selectedYear, setSelectedYear] = useState('2026');
  const [selectedQuarter, setSelectedQuarter] = useState('Q1');
  
  // Override loading for now - data is embedded
  const isLoading = false;

  // Complete data structure
  const allYearData = useMemo(() => ({
    '2025': {
      quarterly: [
        { quarter: 'Q1', revenue: 358, orders: 142, otd: 92.0, ageing: 2.9, attrition: 2.8, status: 'warning' },
        { quarter: 'Q2', revenue: 385, orders: 156, otd: 93.7, ageing: 2.4, attrition: 2.4, status: 'normal' },
        { quarter: 'Q3', revenue: 388, orders: 148, otd: 90.7, ageing: 2.8, attrition: 2.7, status: 'warning' },
        { quarter: 'Q4', revenue: 409, orders: 165, otd: 92.0, ageing: 2.7, attrition: 2.1, status: 'normal' }
      ],
      monthly: {
        Q1: [
          { month: 'Jan', revenue: 118, orders: 45, woa: 2.8, otd: 92, planActual: 92 },
          { month: 'Feb', revenue: 115, orders: 48, woa: 3.1, otd: 91, planActual: 93 },
          { month: 'Mar', revenue: 125, orders: 49, woa: 2.9, otd: 93, planActual: 91 }
        ],
        Q2: [
          { month: 'Apr', revenue: 122, orders: 52, woa: 2.5, otd: 95, planActual: 94 },
          { month: 'May', revenue: 128, orders: 51, woa: 2.3, otd: 94, planActual: 95 },
          { month: 'Jun', revenue: 135, orders: 53, woa: 2.4, otd: 92, planActual: 93 }
        ],
        Q3: [
          { month: 'Jul', revenue: 130, orders: 49, woa: 2.6, otd: 93, planActual: 92 },
          { month: 'Aug', revenue: 133, orders: 51, woa: 2.9, otd: 91, planActual: 94 },
          { month: 'Sep', revenue: 125, orders: 48, woa: 3.0, otd: 88, planActual: 91 }
        ],
        Q4: [
          { month: 'Oct', revenue: 129, orders: 54, woa: 2.7, otd: 92, planActual: 93 },
          { month: 'Nov', revenue: 138, orders: 56, woa: 2.5, otd: 93, planActual: 94 },
          { month: 'Dec', revenue: 142, orders: 55, woa: 2.8, otd: 91, planActual: 92 }
        ]
      }
    },
    '2026': {
      quarterly: [
        { quarter: 'Q1', revenue: 132, orders: 58, otd: 100, ageing: 1.9, attrition: 2.5, status: 'excellent', isActual: true },
        { quarter: 'Q2', revenue: 415, orders: 192, otd: 96.7, ageing: 1.7, attrition: 1.8, status: 'excellent', isProjection: true },
        { quarter: 'Q3', revenue: 438, orders: 185, otd: 93.3, ageing: 2.3, attrition: 2.2, status: 'normal', isProjection: true },
        { quarter: 'Q4', revenue: 460, orders: 198, otd: 94.9, ageing: 2.1, attrition: 1.6, status: 'normal', isProjection: true }
      ],
      monthly: {
        Q1: [
          { month: 'Jan', revenue: 132, orders: 58, woa: 1.9, otd: 100, planActual: 95, isActual: true },
          { month: 'Feb', revenue: 128, orders: 56, woa: 2.5, otd: 100, planActual: 96, isProjection: true },
          { month: 'Mar', revenue: 145, orders: 64, woa: 2.1, otd: 95, planActual: 94, isProjection: true }
        ],
        Q2: [
          { month: 'Apr', revenue: 138, orders: 62, woa: 1.8, otd: 100, planActual: 95, isProjection: true },
          { month: 'May', revenue: 142, orders: 65, woa: 1.7, otd: 95.2, planActual: 97, isProjection: true },
          { month: 'Jun', revenue: 155, orders: 65, woa: 1.7, otd: 95, planActual: 96, isProjection: true }
        ],
        Q3: [
          { month: 'Jul', revenue: 148, orders: 61, woa: 2.0, otd: 100, planActual: 95, isProjection: true },
          { month: 'Aug', revenue: 151, orders: 63, woa: 2.5, otd: 100, planActual: 96, isProjection: true },
          { month: 'Sep', revenue: 139, orders: 61, woa: 2.4, otd: 80, planActual: 94, isProjection: true }
        ],
        Q4: [
          { month: 'Oct', revenue: 147, orders: 64, woa: 1.8, otd: 95, planActual: 95, isProjection: true },
          { month: 'Nov', revenue: 153, orders: 67, woa: 2.0, otd: 94.7, planActual: 96, isProjection: true },
          { month: 'Dec', revenue: 160, orders: 67, woa: 2.5, otd: 95, planActual: 95, isProjection: true }
        ]
      }
    }
  }), []);

  const currentYearData = allYearData[selectedYear];
  const quarterlyData = currentYearData.quarterly;
  const monthlyData = currentYearData.monthly[selectedQuarter] || [];
  const selectedQuarterData = quarterlyData.find(q => q.quarter === selectedQuarter);

  // Always show dashboard - don't wait for API
  if (isLoading) return <div className="p-8 text-center text-slate-500">Loading dashboard...</div>;

  return (
    <div className="space-y-6 p-6 animate-fade-in" style={{backgroundColor: '#F8FAFC'}}>
      {/* System Health Panel - Temporarily disabled 
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
        <div className="lg:col-span-1">
          <SystemHealthPanel />
        </div>
      */}
        
      {/* Main Header - Quarterly KPI Report */}
      <div className="bg-white rounded-lg p-8 shadow-card border border-slate-200">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold mb-2" style={{color: '#0F172A'}}>Quarterly KPI Report (FY 2025–26)</h1>
            <p style={{color: '#475569'}}>Enterprise Resource Planning (ERP) - Real-time KPI Dashboard & Work Order Analytics System</p>
          </div>
          <div className="bg-slate-100 rounded-lg px-6 py-4 border border-slate-300">
            <div className="text-sm" style={{color: '#64748B'}}>Current Fiscal Year</div>
            <div className="text-2xl font-bold" style={{color: '#0F172A'}}>FY 2025–26</div>
          </div>
        </div>
      </div>

      {/* Global Action Bar - Professional Buttons */}
      <div className="bg-white rounded-lg shadow-card border border-slate-200 p-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <BarChart2 style={{color: '#1E3A8A'}} size={20} />
            <span className="font-semibold" style={{color: '#0F172A'}}>Quick Navigation</span>
          </div>
          <div className="flex flex-wrap gap-3">
            <button 
              onClick={() => window.location.reload()}
              className="flex items-center gap-2 px-4 py-2 bg-white text-sm font-medium rounded-lg transition-all border border-slate-300"
              style={{color: '#1E3A8A'}}
              onMouseEnter={(e) => e.target.style.backgroundColor = '#F1F5F9'}
              onMouseLeave={(e) => e.target.style.backgroundColor = '#FFFFFF'}
            >
              <RefreshCw size={16} />
              Refresh Data
            </button>
            <button 
              onClick={() => navigate('/alerts')}
              className="flex items-center gap-2 px-4 py-2 bg-white text-sm font-medium rounded-lg transition-all border border-slate-300"
              style={{color: '#F59E0B'}}
              onMouseEnter={(e) => e.target.style.backgroundColor = '#F1F5F9'}
              onMouseLeave={(e) => e.target.style.backgroundColor = '#FFFFFF'}
            >
              <AlertCircle size={16} />
              View Alerts
            </button>
            <button 
              onClick={() => navigate('/reports/company-kpi-objectives')}
              className="flex items-center gap-2 px-4 py-2 bg-white text-sm font-medium rounded-lg transition-all border border-slate-300"
              style={{color: '#16A34A'}}
              onMouseEnter={(e) => e.target.style.backgroundColor = '#F1F5F9'}
              onMouseLeave={(e) => e.target.style.backgroundColor = '#FFFFFF'}
            >
              <FileText size={16} />
              KPI Master
            </button>
            <button 
              onClick={() => navigate('/reports/kpi-summary')}
              className="flex items-center gap-2 px-4 py-2 bg-white text-sm font-medium rounded-lg transition-all border border-slate-300"
              style={{color: '#16A34A'}}
              onMouseEnter={(e) => e.target.style.backgroundColor = '#F1F5F9'}
              onMouseLeave={(e) => e.target.style.backgroundColor = '#FFFFFF'}
            >
              <FileText size={16} />
              KPI Summary Table
            </button>
            <button 
              onClick={() => navigate('/reports/charts')}
              className="flex items-center gap-2 px-4 py-2 bg-white text-sm font-medium rounded-lg transition-all border border-slate-300"
              style={{color: '#2563EB'}}
              onMouseEnter={(e) => e.target.style.backgroundColor = '#F1F5F9'}
              onMouseLeave={(e) => e.target.style.backgroundColor = '#FFFFFF'}
            >
              <BarChart2 size={16} />
              Charts View
            </button>
            <button 
              onClick={() => navigate(`/reports/monthly?year=${selectedYear}&quarter=${selectedQuarter}`)}
              className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-indigo-600 to-indigo-700 text-white rounded-lg hover:bg-indigo-100 transition-colors text-sm"
            >
              <Calendar size={16} />
              Monthly Report
            </button>
          </div>
        </div>
      </div>

      {/* Year Selector */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
            <Calendar className="text-indigo-600" size={24} />
            Select Year & Quarter
          </h2>
        </div>

        {/* Year Tabs */}
        <div className="flex gap-3 mb-4">
          {['2025', '2026'].map(year => (
            <button
              key={year}
              onClick={() => setSelectedYear(year)}
              className={`px-6 py-3 rounded-lg font-semibold transition-all ${
                selectedYear === year
                  ? 'bg-indigo-600 text-white shadow-lg scale-105'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              {year}
            </button>
          ))}
        </div>

        {/* Quarter Tabs */}
        <div className="grid grid-cols-4 gap-3">
          {quarterlyData.map(qData => (
            <div key={qData.quarter} className="relative">
              <button
                onClick={() => setSelectedQuarter(qData.quarter)}
                className={`w-full p-4 rounded-lg border-2 transition-all text-left ${
                  selectedQuarter === qData.quarter
                    ? 'border-indigo-600 bg-indigo-50 shadow-md'
                    : 'border-slate-200 bg-white hover:border-indigo-300 hover:bg-slate-50'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className={`font-bold text-lg ${
                    selectedQuarter === qData.quarter ? 'text-indigo-600' : 'text-slate-900'
                  }`}>
                    {qData.quarter} {selectedYear}
                  </span>
                  {qData.status === 'excellent' && <CheckCircle className="text-green-500" size={20} />}
                  {qData.status === 'normal' && <CheckCircle className="text-blue-500" size={20} />}
                  {qData.status === 'warning' && <AlertCircle className="text-orange-500" size={20} />}
                </div>
                <div className="text-sm text-slate-600">
                  <div>Revenue: ${qData.revenue}K</div>
                  <div>OTD: {qData.otd}%</div>
                </div>
              </button>
              <button
                onClick={() => window.open(`/reports/monthly?year=${selectedYear}&quarter=${qData.quarter}`, '_blank')}
                className="absolute top-2 right-2 p-1 bg-white/80 hover:bg-indigo-100 rounded-md border border-slate-300 hover:border-indigo-400 transition-colors"
                title="View detailed report"
              >
                <Eye size={16} className="text-indigo-600" />
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Quarterly Summary Cards */}
      {selectedQuarterData && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-white rounded-lg shadow p-6 border-l-4 border-blue-500">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-slate-600 text-sm font-medium">Total Revenue</p>
                <p className="text-3xl font-bold text-slate-900">${selectedQuarterData.revenue}K</p>
              </div>
              <DollarSign className="text-blue-500" size={32} />
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6 border-l-4 border-green-500">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-slate-600 text-sm font-medium">Orders Processed</p>
                <p className="text-3xl font-bold text-slate-900">{selectedQuarterData.orders}</p>
              </div>
              <Package className="text-green-500" size={32} />
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6 border-l-4 border-purple-500">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-slate-600 text-sm font-medium">On-Time Delivery</p>
                <p className="text-3xl font-bold text-slate-900">{selectedQuarterData.otd}%</p>
              </div>
              <CheckCircle className="text-purple-500" size={32} />
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6 border-l-4 border-orange-500">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-slate-600 text-sm font-medium">WO Ageing</p>
                <p className="text-3xl font-bold text-slate-900">{selectedQuarterData.ageing} days</p>
              </div>
              <Clock className="text-orange-500" size={32} />
            </div>
          </div>
        </div>
      )}

      {/* Monthly Data Table */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-bold text-slate-900 mb-6 flex items-center gap-2">
          <BarChart2 className="text-indigo-600" size={24} />
          Monthly Breakdown - {selectedQuarter} {selectedYear}
          <span className="text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded-full ml-auto">Actual & Projected</span>
        </h2>
        
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-gradient-to-br from-slate-900 via-indigo-700 to-purple-700 text-white">
                <th className="px-4 py-3 text-left font-semibold">Month</th>
                <th className="px-4 py-3 text-center font-semibold text-xs">Type</th>
                <th className="px-4 py-3 text-right font-semibold">Revenue ($K)</th>
                <th className="px-4 py-3 text-right font-semibold">Orders</th>
                <th className="px-4 py-3 text-right font-semibold">WO Ageing (days)</th>
                <th className="px-4 py-3 text-right font-semibold">OTD (%)</th>
                <th className="px-4 py-3 text-right font-semibold">Plan vs Actual (%)</th>
              </tr>
            </thead>
            <tbody>
              {monthlyData.map((row, idx) => (
                <tr key={idx} className={`border-b transition-colors ${row.isActual ? 'bg-white hover:bg-blue-50' : 'bg-slate-50/50 hover:bg-amber-50'}`}>
                  <td className="px-4 py-3 font-medium text-slate-900">{row.month}</td>
                  <td className="px-4 py-3 text-center">
                    {row.isActual ? (
                      <span className="inline-block px-2 py-1 bg-green-100 text-green-700 rounded text-xs font-semibold">Actual</span>
                    ) : (
                      <span className="inline-block px-2 py-1 bg-amber-100 text-amber-700 rounded text-xs font-semibold">Projected</span>
                    )}
                  </td>
                  <td className="px-4 py-3 text-right font-semibold text-blue-600">${row.revenue}</td>
                  <td className="px-4 py-3 text-right">{row.orders}</td>
                  <td className="px-4 py-3 text-right">
                    <span className={`px-2 py-1 rounded ${
                      row.woa < 2 ? 'bg-green-100 text-green-700' :
                      row.woa < 2.5 ? 'bg-yellow-100 text-yellow-700' :
                      'bg-red-100 text-red-700'
                    }`}>
                      {row.woa}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <span className={`px-2 py-1 rounded ${
                      row.otd >= 95 ? 'bg-green-100 text-green-700' :
                      row.otd >= 90 ? 'bg-yellow-100 text-yellow-700' :
                      'bg-red-100 text-red-700'
                    }`}>
                      {row.otd}%
                    </span>
                  </td>
                  <td className="px-4 py-3 text-right">{row.planActual}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Monthly Charts */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-bold text-slate-900 mb-4">Revenue Trend</h3>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={monthlyData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="revenue" stroke="#3b82f6" strokeWidth={2} name="Revenue ($K)" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-bold text-slate-900 mb-4">Work Order Ageing</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={monthlyData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="woa" fill="#f59e0b" name="WOA (days)" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Today's Highlights */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-bold text-slate-900 mb-6 flex items-center gap-2">
          <Activity className="text-indigo-600" size={24} />
          Today's Highlights
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
          <div className="border-l-4 border-green-500 pl-4">
            <div className="text-3xl font-bold text-slate-900">47</div>
            <div className="text-sm text-slate-600 font-medium">Orders Processed</div>
            <div className="text-xs text-green-600 mt-1 flex items-center gap-1">
              <TrendingUp size={14} /> 12% from yesterday
            </div>
          </div>

          <div className="border-l-4 border-blue-500 pl-4">
            <div className="text-3xl font-bold text-slate-900">98.2%</div>
            <div className="text-sm text-slate-600 font-medium">On-Time Rate</div>
            <div className="text-xs text-slate-500 mt-1">Above target ≥95%</div>
          </div>

          <div className="border-l-4 border-orange-500 pl-4">
            <div className="text-3xl font-bold text-slate-900">3</div>
            <div className="text-sm text-slate-600 font-medium">Pending Approvals</div>
            <div className="text-xs text-orange-600 mt-1">Requires attention</div>
          </div>

          <div className="border-l-4 border-purple-500 pl-4">
            <div className="text-3xl font-bold text-slate-900">$2.4M</div>
            <div className="text-sm text-slate-600 font-medium">Revenue Today</div>
            <div className="text-xs text-green-600 mt-1 flex items-center gap-1">
              <TrendingUp size={14} /> 8% vs avg
            </div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="border-t pt-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
            <FileText size={20} className="text-indigo-600" />
            Quick Actions
          </h3>
          <div className="flex flex-wrap gap-3">
            <button 
              onClick={() => navigate(`/reports/monthly?year=${selectedYear}&quarter=${selectedQuarter}`)}
              className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-indigo-600 to-indigo-700 text-white rounded-lg hover:bg-indigo-100 transition-colors"
            >
              <FileText size={16} />
              Generate Monthly Report
            </button>
            <button 
              onClick={() => window.location.reload()}
              className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-lg hover:bg-blue-100 transition-colors"
            >
              <RefreshCw size={16} />
              Sync ERP Data
            </button>
            <button 
              onClick={() => navigate('/alerts')}
              className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-orange-500 to-red-500 text-white rounded-lg hover:bg-orange-100 transition-colors"
            >
              <AlertCircle size={16} />
              View Alerts (3)
            </button>
            <button 
              onClick={() => navigate('/reports/kpi-summary')}
              className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-emerald-500 to-teal-600 text-white rounded-lg hover:bg-emerald-100 transition-colors"
            >
              <FileText size={16} />
              KPI Summary Table
            </button>
            <button 
              onClick={() => navigate('/reports/charts')}
              className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-500 to-pink-600 text-white rounded-lg hover:bg-purple-100 transition-colors"
            >
              <BarChart2 size={16} />
              Export Charts (PNG)
            </button>
          </div>
        </div>

        {/* System Status */}
        <div className="border-t pt-6 mt-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
            <Database size={20} className="text-indigo-600" />
            System Status
          </h3>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4 text-sm">
            <div className="flex justify-between">
              <span className="text-slate-600">API Server</span>
              <span className="text-green-600 font-semibold">Online</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-600">Database</span>
              <span className="text-green-600 font-semibold">Connected</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-600">Last Sync</span>
              <span className="text-slate-700 font-medium">2 mins ago</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-600">Cache</span>
              <span className="text-green-600 font-semibold">Healthy</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-600">AI Budget</span>
              <span className="text-blue-600 font-semibold">78% remaining</span>
            </div>
          </div>
        </div>
      </div>

      {/* Downloads Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-bold text-slate-900 mb-6 flex items-center gap-2">
          <Download className="text-indigo-600" size={24} />
          Export & Download Center
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <a href="/reports/powerbi_export/fact_table.csv" download
            className="flex items-center gap-3 p-4 bg-emerald-50 hover:bg-emerald-100 rounded-lg transition-colors border border-emerald-200">
            <Download className="text-emerald-500" size={20} />
            <div>
              <div className="font-semibold text-slate-900">Fact Table</div>
              <div className="text-xs text-slate-600">CSV Export</div>
            </div>
          </a>
          <a href="/reports/powerbi_export/summary_metrics.csv" download
            className="flex items-center gap-3 p-4 bg-blue-50 hover:bg-blue-100 rounded-lg transition-colors border border-blue-200">
            <Download className="text-blue-500" size={20} />
            <div>
              <div className="font-semibold text-slate-900">KPI Summary</div>
              <div className="text-xs text-slate-600">CSV Export</div>
            </div>
          </a>
          <a href="/reports/powerbi_export/dashboard_chart.png" download
            className="flex items-center gap-3 p-4 bg-purple-50 hover:bg-purple-100 rounded-lg transition-colors border border-purple-200">
            <Download className="text-purple-500" size={20} />
            <div>
              <div className="font-semibold text-slate-900">Chart Export</div>
              <div className="text-xs text-slate-600">PNG Image</div>
            </div>
          </a>
          <button
            onClick={() => window.open(`/reports/monthly?year=${selectedYear}&quarter=${selectedQuarter}`, '_blank')}
            className="flex items-center gap-3 p-4 bg-indigo-50 hover:bg-indigo-100 rounded-lg transition-colors border border-indigo-200"
          >
            <FileText className="text-indigo-500" size={20} />
            <div className="text-left">
              <div className="font-semibold text-slate-900">Quarterly PDF</div>
              <div className="text-xs text-slate-600">Generate Report</div>
            </div>
          </button>
        </div>
        
        {/* Pro Tip section removed per request */}
      </div>
    </div>
  );
};

export default Dashboard;
