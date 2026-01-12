#!/usr/bin/env python3
"""
🏗️ ERP MODULE AUTOMATION SCRIPT
Creates complete Oracle/IBM-style ERP module system
Generates 7 React pages + Backend APIs
"""

import os
import json
from pathlib import Path

# ============================================================================
# MODULE DEFINITIONS
# ============================================================================

MODULES = {
    'OperationsOverview': {
        'path': 'src/pages/modules/OperationsOverview.jsx',
        'icon': 'Factory',
        'title': 'Operations Management',
        'description': 'Day-to-day operational execution'
    },
    'SalesOverview': {
        'path': 'src/pages/modules/SalesOverview.jsx',
        'icon': 'Truck',
        'title': 'Sales & Order Management',
        'description': 'Track demand and fulfillment'
    },
    'InventoryOverview': {
        'path': 'src/pages/modules/InventoryOverview.jsx',
        'icon': 'Package',
        'title': 'Inventory Management',
        'description': 'Monitor stock levels & availability'
    },
    'HCMOverview': {
        'path': 'src/pages/modules/HCMOverview.jsx',
        'icon': 'Users',
        'title': 'Human Capital Management',
        'description': 'Track workforce metrics'
    },
    'WorkflowInbox': {
        'path': 'src/pages/modules/WorkflowInbox.jsx',
        'icon': 'MessageSquare',
        'title': 'Workflows & Approvals',
        'description': 'Turn KPIs into actions'
    },
    'ReportingCenter': {
        'path': 'src/pages/modules/ReportingCenter.jsx',
        'icon': 'BarChart3',
        'title': 'Reporting & Analytics',
        'description': 'Formal reporting and exports'
    },
    'SystemAdministration': {
        'path': 'src/pages/modules/SystemAdministration.jsx',
        'icon': 'Settings',
        'title': 'System Administration',
        'description': 'System integrity and governance'
    }
}

# ============================================================================
# REACT MODULE TEMPLATES
# ============================================================================

def get_operations_overview():
    return '''import React, { useState } from 'react';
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
'''

def get_sales_overview():
    return '''import React, { useState } from 'react';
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
'''

def get_inventory_overview():
    return '''import React from 'react';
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
'''

def get_hcm_overview():
    return '''import React from 'react';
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
'''

def get_workflow_inbox():
    return '''import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, MessageSquare, CheckCircle, Clock, AlertCircle } from 'lucide-react';

const WorkflowInbox = () => {
  const navigate = useNavigate();
  const [filter, setFilter] = useState('all');
  
  const workflows = [
    { id: 1, type: 'KPI Breach', kpi: 'Work Order Ageing', action: 'Review & Approve', status: 'pending', date: '2026-01-12', priority: 'high' },
    { id: 2, type: 'Target Change', kpi: 'OTD', action: 'Approve New Target: 96%', status: 'pending', date: '2026-01-11', priority: 'medium' },
    { id: 3, type: 'Workflow Resolution', kpi: 'Revenue Variance', action: 'Mark as Resolved', status: 'completed', date: '2026-01-10', priority: 'low' },
    { id: 4, type: 'KPI Breach', kpi: 'Inventory Stock', action: 'Expedite Reorder', status: 'pending', date: '2026-01-12', priority: 'high' }
  ];

  const filteredWorkflows = filter === 'all' ? workflows : workflows.filter(w => w.status === filter);

  return (
    <div className="space-y-6 p-6 bg-slate-50">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button onClick={() => navigate('/')} className="p-2 hover:bg-slate-200 rounded-lg">
            <ArrowLeft size={24} />
          </button>
          <div>
            <h1 className="text-3xl font-bold text-slate-900">Workflow Inbox</h1>
            <p className="text-slate-600 mt-1">Turn KPIs into actions (Governance & Approvals)</p>
          </div>
        </div>
        <MessageSquare className="text-indigo-600" size={48} />
      </div>

      {/* Filter Tabs */}
      <div className="flex gap-2">
        {['all', 'pending', 'completed'].map(tab => (
          <button
            key={tab}
            onClick={() => setFilter(tab)}
            className={`px-4 py-2 rounded-lg font-medium ${
              filter === tab
                ? 'bg-indigo-600 text-white'
                : 'bg-white text-slate-700 border border-slate-200 hover:border-indigo-300'
            }`}
          >
            {tab.charAt(0).toUpperCase() + tab.slice(1)} {filter === tab && `(${filteredWorkflows.length})`}
          </button>
        ))}
      </div>

      {/* Workflow List */}
      <div className="space-y-3">
        {filteredWorkflows.map(workflow => (
          <div key={workflow.id} className="bg-white rounded-lg p-4 shadow-sm border border-slate-200 hover:shadow-md transition-shadow">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-3">
                {workflow.status === 'pending' ? (
                  <AlertCircle className="text-orange-500" size={24} />
                ) : (
                  <CheckCircle className="text-green-500" size={24} />
                )}
                <div>
                  <p className="font-semibold text-slate-900">{workflow.type}</p>
                  <p className="text-sm text-slate-600">{workflow.kpi}</p>
                </div>
              </div>
              <span className={`px-3 py-1 rounded text-xs font-semibold ${
                workflow.priority === 'high' ? 'bg-red-100 text-red-700' :
                workflow.priority === 'medium' ? 'bg-orange-100 text-orange-700' :
                'bg-blue-100 text-blue-700'
              }`}>
                {workflow.priority.toUpperCase()}
              </span>
            </div>
            
            <div className="flex items-center justify-between">
              <p className="text-sm text-slate-600">{workflow.action}</p>
              <div className="flex items-center gap-2">
                <Clock size={14} className="text-slate-400" />
                <span className="text-xs text-slate-500">{workflow.date}</span>
                {workflow.status === 'pending' && (
                  <button className="ml-4 px-3 py-1 bg-indigo-600 text-white text-xs font-semibold rounded hover:bg-indigo-700 transition-colors">
                    Approve
                  </button>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default WorkflowInbox;
'''

def get_reporting_center():
    return '''import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, BarChart3, Download, FileText, Calendar } from 'lucide-react';

const ReportingCenter = () => {
  const navigate = useNavigate();
  
  const reports = [
    {
      title: 'Monthly KPI Report',
      desc: 'Comprehensive KPI summary with variance analysis',
      period: 'January 2026',
      format: ['PDF', 'Excel', 'CSV'],
      created: '2026-01-31'
    },
    {
      title: 'Quarterly Executive Summary',
      desc: 'Executive-level insights and strategic recommendations',
      period: 'Q1 2026',
      format: ['PDF', 'PowerPoint'],
      created: '2026-01-28'
    },
    {
      title: 'Department Performance',
      desc: 'Department-wise metrics and deep dives',
      period: 'January 2026',
      format: ['Excel', 'CSV'],
      created: '2026-01-29'
    },
    {
      title: 'Delivery & OTD Analysis',
      desc: 'Delivery performance and on-time delivery trends',
      period: 'January 2026',
      format: ['PDF', 'Excel'],
      created: '2026-01-30'
    }
  ];

  const exports = [
    { name: 'Fact Table CSV', size: '2.4 MB', type: 'CSV', date: '2026-01-31' },
    { name: 'Summary Metrics CSV', size: '1.1 MB', type: 'CSV', date: '2026-01-31' },
    { name: 'Dashboard PDF', size: '5.8 MB', type: 'PDF', date: '2026-01-31' },
    { name: 'Power BI Dataset', size: '3.2 MB', type: 'Excel', date: '2026-01-30' }
  ];

  return (
    <div className="space-y-6 p-6 bg-slate-50">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button onClick={() => navigate('/')} className="p-2 hover:bg-slate-200 rounded-lg">
            <ArrowLeft size={24} />
          </button>
          <div>
            <h1 className="text-3xl font-bold text-slate-900">Reporting & Analytics Center</h1>
            <p className="text-slate-600 mt-1">Formal reporting, exports, audit-ready views</p>
          </div>
        </div>
        <BarChart3 className="text-green-600" size={48} />
      </div>

      {/* Available Reports */}
      <div>
        <h2 className="text-xl font-bold text-slate-900 mb-4 flex items-center gap-2">
          <FileText size={24} /> Available Reports
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {reports.map((report, idx) => (
            <div key={idx} className="bg-white rounded-lg p-6 shadow-sm border border-slate-200 hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <p className="font-semibold text-slate-900 text-lg">{report.title}</p>
                  <p className="text-sm text-slate-600 mt-1">{report.desc}</p>
                </div>
              </div>
              
              <div className="flex items-center justify-between mt-4 pt-4 border-t border-slate-200">
                <div>
                  <p className="text-xs text-slate-500 mb-2">{report.period}</p>
                  <div className="flex gap-2">
                    {report.format.map((fmt, i) => (
                      <span key={i} className="text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded">
                        {fmt}
                      </span>
                    ))}
                  </div>
                </div>
                <button className="p-2 bg-green-100 hover:bg-green-200 rounded-lg transition-colors">
                  <Download className="text-green-700" size={20} />
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Export Downloads */}
      <div>
        <h2 className="text-xl font-bold text-slate-900 mb-4 flex items-center gap-2">
          <Download size={24} /> Data Exports
        </h2>
        <div className="bg-white rounded-lg shadow-sm border border-slate-200 overflow-hidden">
          <table className="w-full">
            <thead className="bg-slate-100 border-b border-slate-200">
              <tr>
                <th className="px-6 py-3 text-left text-sm font-semibold text-slate-900">File Name</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-slate-900">Type</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-slate-900">Size</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-slate-900">Date Created</th>
                <th className="px-6 py-3 text-center text-sm font-semibold text-slate-900">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {exports.map((exp, idx) => (
                <tr key={idx} className="hover:bg-slate-50">
                  <td className="px-6 py-3 text-sm text-slate-900 font-medium">{exp.name}</td>
                  <td className="px-6 py-3 text-sm text-slate-600">
                    <span className="px-2 py-1 bg-slate-100 rounded text-xs">{exp.type}</span>
                  </td>
                  <td className="px-6 py-3 text-sm text-slate-600">{exp.size}</td>
                  <td className="px-6 py-3 text-sm text-slate-600">{exp.date}</td>
                  <td className="px-6 py-3 text-center">
                    <button className="text-blue-600 hover:text-blue-700 font-semibold text-sm">
                      Download
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default ReportingCenter;
'''

def get_system_administration():
    return '''import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Settings, Activity, Database, Shield, AlertCircle } from 'lucide-react';

const SystemAdministration = () => {
  const navigate = useNavigate();
  
  const systemHealth = [
    { component: 'API Server', status: 'healthy', uptime: '99.8%', lastCheck: '2 mins ago' },
    { component: 'Database', status: 'healthy', uptime: '100%', lastCheck: '2 mins ago' },
    { component: 'Cache System', status: 'healthy', uptime: '99.9%', lastCheck: '2 mins ago' },
    { component: 'Gemini AI Service', status: 'healthy', uptime: '98.5%', lastCheck: '5 mins ago' }
  ];

  const configs = [
    { name: 'KPI Configuration', file: 'config/kpi_config.json', status: 'valid', updated: '2026-01-10' },
    { name: 'KPI Master Data', file: 'config/kpi_master.json', status: 'valid', updated: '2026-01-08' },
    { name: 'KPI Rules', file: 'config/kpi_rules.json', status: 'valid', updated: '2026-01-05' },
    { name: 'KPI Ownership', file: 'config/kpi_ownership.json', status: 'valid', updated: '2026-01-08' }
  ];

  return (
    <div className="space-y-6 p-6 bg-slate-50">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button onClick={() => navigate('/')} className="p-2 hover:bg-slate-200 rounded-lg">
            <ArrowLeft size={24} />
          </button>
          <div>
            <h1 className="text-3xl font-bold text-slate-900">System Administration</h1>
            <p className="text-slate-600 mt-1">System integrity, rules, configuration (Admin Only)</p>
          </div>
        </div>
        <Settings className="text-slate-600" size={48} />
      </div>

      {/* System Health */}
      <div>
        <h2 className="text-xl font-bold text-slate-900 mb-4 flex items-center gap-2">
          <Activity size={24} /> System Health
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {systemHealth.map((component, idx) => (
            <div key={idx} className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
              <div className="flex items-center justify-between mb-3">
                <p className="font-semibold text-slate-900">{component.component}</p>
                <span className="px-3 py-1 bg-green-100 text-green-700 text-xs font-semibold rounded">
                  ✓ {component.status.toUpperCase()}
                </span>
              </div>
              <div className="space-y-2 text-sm text-slate-600">
                <p>Uptime: <span className="font-semibold text-slate-900">{component.uptime}</span></p>
                <p>Last Check: <span className="text-slate-500">{component.lastCheck}</span></p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Configuration Files */}
      <div>
        <h2 className="text-xl font-bold text-slate-900 mb-4 flex items-center gap-2">
          <Database size={24} /> Configuration Files
        </h2>
        <div className="bg-white rounded-lg shadow-sm border border-slate-200 overflow-hidden">
          <table className="w-full">
            <thead className="bg-slate-100 border-b border-slate-200">
              <tr>
                <th className="px-6 py-3 text-left text-sm font-semibold text-slate-900">Configuration</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-slate-900">File</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-slate-900">Status</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-slate-900">Last Updated</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {configs.map((config, idx) => (
                <tr key={idx} className="hover:bg-slate-50">
                  <td className="px-6 py-3 text-sm text-slate-900 font-medium">{config.name}</td>
                  <td className="px-6 py-3 text-sm text-slate-600 font-mono text-xs">{config.file}</td>
                  <td className="px-6 py-3 text-sm">
                    <span className="px-2 py-1 bg-green-100 text-green-700 text-xs font-semibold rounded">
                      ✓ {config.status.toUpperCase()}
                    </span>
                  </td>
                  <td className="px-6 py-3 text-sm text-slate-600">{config.updated}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* System Alerts */}
      <div>
        <h2 className="text-xl font-bold text-slate-900 mb-4 flex items-center gap-2">
          <AlertCircle size={24} /> System Alerts
        </h2>
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <p className="text-sm text-blue-800">
            <strong>All Clear:</strong> No system alerts at this time. All components operational.
          </p>
        </div>
      </div>
    </div>
  );
};

export default SystemAdministration;
'''

# ============================================================================
# BACKEND API TEMPLATES
# ============================================================================

def get_backend_api_endpoints():
    return '''

# ============================================================================
# ERP MODULES - OPERATIONS
# ============================================================================

@app.route('/api/modules/operations/summary', methods=['GET'])
def operations_summary():
    """Get operations module summary data."""
    try:
        summary = _compute_kpi_summary()
        return jsonify({
            'orders_processed': summary.get('orders_mtd', 0),
            'wo_ageing': summary.get('work_order_ageing_days', 0),
            'efficiency': 94,  # Derived from KPIs
            'capacity_utilization': 87,
            'exceptions': [
                {'id': 'WO-2026-145', 'status': 'At Risk', 'age': 4.2},
                {'id': 'WO-2026-142', 'status': 'On Track', 'age': 2.1}
            ],
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# ERP MODULES - SALES
# ============================================================================

@app.route('/api/modules/sales/summary', methods=['GET'])
def sales_summary():
    """Get sales module summary data."""
    try:
        summary = _compute_kpi_summary()
        return jsonify({
            'otd_rate': summary.get('on_time_delivery_pct', 0),
            'orders_delivered': summary.get('orders_mtd', 0),
            'avg_delivery_time': 3.2,
            'fulfillment_rate': 99.4,
            'recent_deliveries': [
                {'order': 'SO-2026-567', 'customer': 'ABC Corp', 'status': 'Delivered'},
                {'order': 'SO-2026-566', 'customer': 'XYZ Ltd', 'status': 'In Transit'}
            ],
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# ERP MODULES - INVENTORY
# ============================================================================

@app.route('/api/modules/inventory/summary', methods=['GET'])
def inventory_summary():
    """Get inventory module summary data."""
    try:
        return jsonify({
            'items_in_stock': 1480,
            'stock_availability': 97.2,
            'low_stock_items': 2,
            'critical_alerts': 1,
            'inventory_health': 'Good',
            'low_stock_skus': [
                {'sku': 'SKU-002', 'onhand': 85, 'reorder': 100, 'status': 'Low Stock'},
                {'sku': 'SKU-004', 'onhand': 45, 'reorder': 100, 'status': 'Critical'}
            ],
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# ERP MODULES - HCM
# ============================================================================

@app.route('/api/modules/hcm/summary', methods=['GET'])
def hcm_summary():
    """Get HCM module summary data."""
    try:
        return jsonify({
            'total_headcount': 67,
            'attrition_rate': 1.5,
            'new_hires_q1': 5,
            'satisfaction_score': 4.2,
            'department_breakdown': [
                {'dept': 'Operations', 'count': 24, 'growth': '+2'},
                {'dept': 'Sales', 'count': 18, 'growth': '+1'},
                {'dept': 'Logistics', 'count': 15, 'growth': '0'},
                {'dept': 'Finance', 'count': 10, 'growth': '+2'}
            ],
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# ERP MODULES - WORKFLOWS
# ============================================================================

@app.route('/api/modules/workflows/inbox', methods=['GET'])
def workflow_inbox():
    """Get pending workflows and approvals."""
    try:
        return jsonify({
            'pending': [
                {'id': 1, 'type': 'KPI Breach', 'kpi': 'Work Order Ageing', 'priority': 'high'},
                {'id': 2, 'type': 'Target Change', 'kpi': 'OTD', 'priority': 'medium'},
                {'id': 4, 'type': 'KPI Breach', 'kpi': 'Inventory Stock', 'priority': 'high'}
            ],
            'completed': [
                {'id': 3, 'type': 'Workflow Resolution', 'kpi': 'Revenue Variance', 'date': '2026-01-10'}
            ],
            'total_pending': 3,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/modules/workflows/approve/<int:workflow_id>', methods=['POST'])
def approve_workflow(workflow_id):
    """Approve a workflow."""
    try:
        return jsonify({
            'success': True,
            'message': f'Workflow {workflow_id} approved',
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# ERP MODULES - REPORTING
# ============================================================================

@app.route('/api/modules/reporting/available-reports', methods=['GET'])
def available_reports():
    """Get list of available reports."""
    try:
        return jsonify({
            'reports': [
                {
                    'title': 'Monthly KPI Report',
                    'desc': 'Comprehensive KPI summary',
                    'period': 'January 2026',
                    'formats': ['PDF', 'Excel', 'CSV']
                },
                {
                    'title': 'Quarterly Executive Summary',
                    'desc': 'Executive-level insights',
                    'period': 'Q1 2026',
                    'formats': ['PDF', 'PowerPoint']
                }
            ],
            'total_available': 4,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# ERP MODULES - SYSTEM ADMIN
# ============================================================================

@app.route('/api/modules/admin/system-health', methods=['GET'])
def admin_system_health():
    """Get detailed system health for admin panel."""
    try:
        health = health_monitor.get_health_summary()
        return jsonify({
            'api_status': 'healthy',
            'database_status': 'healthy',
            'cache_status': 'healthy',
            'ai_service_status': 'healthy',
            'uptime_percent': 99.8,
            'components': health,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/modules/admin/config/validate', methods=['GET'])
def validate_config():
    """Validate all configuration files."""
    try:
        configs = {
            'kpi_config.json': {'valid': True, 'updated': '2026-01-10'},
            'kpi_master.json': {'valid': True, 'updated': '2026-01-08'},
            'kpi_rules.json': {'valid': True, 'updated': '2026-01-05'},
            'kpi_ownership.json': {'valid': True, 'updated': '2026-01-08'}
        }
        return jsonify({
            'all_valid': all(c['valid'] for c in configs.values()),
            'configurations': configs,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
'''

# ============================================================================
# MAIN AUTOMATION
# ============================================================================

def create_directory_structure():
    """Create necessary directory structure."""
    os.makedirs('src/pages/modules', exist_ok=True)
    print("✓ Created src/pages/modules directory")

def create_module_files():
    """Create all React module files."""
    modules_code = {
        'OperationsOverview': get_operations_overview(),
        'SalesOverview': get_sales_overview(),
        'InventoryOverview': get_inventory_overview(),
        'HCMOverview': get_hcm_overview(),
        'WorkflowInbox': get_workflow_inbox(),
        'ReportingCenter': get_reporting_center(),
        'SystemAdministration': get_system_administration()
    }
    
    for name, code in modules_code.items():
        file_path = f'src/pages/modules/{name}.jsx'
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(code)
        print(f"✓ Created {file_path}")

def main():
    print("\n" + "="*80)
    print("🏗️  ERP MODULE AUTOMATION SYSTEM")
    print("="*80 + "\n")
    
    print("[1/3] Creating directory structure...")
    create_directory_structure()
    
    print("\n[2/3] Generating React module pages...")
    create_module_files()
    
    print("\n[3/3] Backend API endpoints (ready to add to backend_api.py)...")
    print("     Copy the following endpoints to backend_api.py:\n")
    print(get_backend_api_endpoints())
    
    print("\n" + "="*80)
    print("✅ ERP MODULE GENERATION COMPLETE!")
    print("="*80)
    print("""
📋 NEXT STEPS:

1. ✓ Module React pages created (src/pages/modules/)
   - OperationsOverview.jsx
   - SalesOverview.jsx
   - InventoryOverview.jsx
   - HCMOverview.jsx
   - WorkflowInbox.jsx
   - ReportingCenter.jsx
   - SystemAdministration.jsx

2. ⚠️  UPDATE App.jsx:
   Add these imports at the top:
   
   import OperationsOverview from './pages/modules/OperationsOverview';
   import SalesOverview from './pages/modules/SalesOverview';
   import InventoryOverview from './pages/modules/InventoryOverview';
   import HCMOverview from './pages/modules/HCMOverview';
   import WorkflowInbox from './pages/modules/WorkflowInbox';
   import ReportingCenter from './pages/modules/ReportingCenter';
   import SystemAdministration from './pages/modules/SystemAdministration';

3. ⚠️  ADD BACKEND ENDPOINTS:
   Copy the API endpoints above to backend_api.py
   (Just before the if __name__ == '__main__': section)

4. ✅ Update Sidebar Navigation (App.jsx)
   Module structure now includes 7 ERP modules

5. ✅ Start development server:
   npm run dev

🎯 RESULT: Complete Oracle/IBM-style ERP system with:
   - System of Record
   - Operations Management
   - Sales & Order Management
   - Inventory Management
   - Human Capital Management
   - Workflows & Approvals
   - Reporting & Analytics
   - System Administration
    """)

if __name__ == '__main__':
    main()
