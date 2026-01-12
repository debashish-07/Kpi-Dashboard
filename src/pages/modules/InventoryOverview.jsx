import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Package, AlertTriangle, TrendingDown } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const InventoryOverview = () => {
  const navigate = useNavigate();
  
  const inventoryData = [
    { sku: 'SKU-001', onHand: 450, reorder: 100, status: 'Healthy' },
    { sku: 'SKU-002', onHand: 85, reorder: 100, status: 'Low Stock' },
    { sku: 'SKU-003', onHand: 320, reorder: 100, status: 'Healthy' },
    { sku: 'SKU-004', onHand: 45, reorder: 100, status: 'Critical' },
    { sku: 'SKU-005', onHand: 600, reorder: 100, status: 'Healthy' }
  ];

  const kpis = [
    { label: 'Items in Stock', value: 1480, target: 1500, status: 'normal' },
    { label: 'Stock Availability (%)', value: 97.2, target: 98, status: 'normal' },
    { label: 'Low Stock Items', value: 2, target: 0, status: 'warning' },
    { label: 'Inventory Ageing (Days)', value: 28, target: 30, status: 'excellent' }
  ];

  return (
    <div className="space-y-6 p-6 bg-slate-50">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button onClick={() => navigate('/')} className="p-2 hover:bg-slate-200 rounded-lg">
            <ArrowLeft size={24} />
          </button>
          <div>
            <h1 className="text-3xl font-bold text-slate-900">Inventory Management</h1>
            <p className="text-slate-600 mt-1">Monitor stock levels & availability (Decision Support)</p>
          </div>
        </div>
        <Package className="text-purple-600" size={48} />
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {kpis.map((kpi, idx) => (
          <div key={idx} className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
            <p className="text-sm text-slate-600 font-medium mb-2">{kpi.label}</p>
            <p className="text-2xl font-bold text-slate-900">{kpi.value}</p>
            <p className="text-xs text-slate-500 mt-1">Target: {kpi.target}</p>
            <div className={`mt-2 px-2 py-1 rounded text-xs font-semibold inline-block ${
              kpi.status === 'excellent' ? 'bg-green-100 text-green-700' : kpi.status === 'warning' ? 'bg-orange-100 text-orange-700' : 'bg-blue-100 text-blue-700'
            }`}>
              {kpi.status === 'excellent' ? '✓ Healthy' : kpi.status === 'warning' ? '⚠ Warning' : '○ Normal'}
            </div>
          </div>
        ))}
      </div>

      {/* Inventory Levels */}
      <div className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
        <h3 className="text-lg font-semibold text-slate-900 mb-4">Stock Levels by SKU</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={inventoryData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="sku" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="onHand" fill="#3B82F6" />
            <Bar dataKey="reorder" fill="#EF4444" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Low Stock Alerts */}
      <div className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
        <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
          <AlertTriangle className="text-orange-500" size={20} /> Low Stock Alerts
        </h3>
        <div className="space-y-2">
          {inventoryData.filter(item => item.status !== 'Healthy').map((item, idx) => (
            <div key={idx} className={`p-3 rounded-lg ${item.status === 'Critical' ? 'bg-red-50 border border-red-200' : 'bg-orange-50 border border-orange-200'}`}>
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-semibold text-slate-900">{item.sku}</p>
                  <p className="text-sm text-slate-600">On Hand: {item.onHand} | Reorder Level: {item.reorder}</p>
                </div>
                <span className={`text-xs font-semibold px-2 py-1 rounded ${
                  item.status === 'Critical' ? 'bg-red-100 text-red-700' : 'bg-orange-100 text-orange-700'
                }`}>
                  {item.status}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default InventoryOverview;
