/**
 * PILLAR 4: WORKFLOW MANAGEMENT
 * 
 * Purpose: KPI breach notifications, approvals, escalation routing
 * State Machine: Open → Assigned → Approved → Closed
 * 
 * Trigger Sources (from Pillar 2 Domain Modules):
 * - Operations → WO Ageing breach
 * - Sales → OTD below threshold
 * - Inventory → Stock critical alert
 * - HCM → Attrition threshold exceeded
 * 
 * Governance Rules (PILLAR 3):
 * - High priority items escalate immediately
 * - Medium priority: 4 hours to respond
 * - Low priority: 24 hours to respond
 * - Route to correct domain owner (configurable)
 * 
 * Approval API:
 * - POST /api/modules/workflows/approve/<id> → State transition + Timestamp
 * - Logged for audit trail (Pillar 6 extensibility)
 * 
 * Integration:
 * - Receives: POST from Pillar 2 modules (when threshold breach detected)
 * - Routes to: Domain module managers (via assignee field)
 * - Reports to: Pillar 5 (Reports track approval metrics)
 * - Logs to: Pillar 6 (Audit trail + compliance)
 */

import React, { useState } from 'react';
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
