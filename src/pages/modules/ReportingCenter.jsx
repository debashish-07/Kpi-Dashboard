/**
 * PILLAR 5: REPORTING & ANALYTICS
 * 
 * Purpose: Formal, versioned, auditable reports (distinct from live dashboards)
 * 
 * REPORTS (This Component):
 * - Period-based snapshots (Monthly, Quarterly, Annual)
 * - Timestamped, versioned, immutable
 * - Distributed to stakeholders
 * - Formats: PDF, Excel, CSV for external BI systems
 * - API: GET /api/modules/reporting/available-reports
 * 
 * DASHBOARDS (Dashboard.jsx):
 * - Real-time, current state (what's happening NOW)
 * - Interactive exploration
 * - Filters by date range, metric, module
 * - Updated continuously (5-min refresh)
 * 
 * System of Record Flow:
 * Pillar 1 (CSV) → Pillar 2 (Domain Calcs) → Pillar 5 (Snapshot + Export)
 * 
 * Governance (PILLAR 3):
 * - Report cache invalidates on data change (delta detection)
 * - Read-only exports (no modification after generation)
 * - Approval required before distribution (based on sensitivity)
 * - Audit timestamp on every export
 * 
 * Integration:
 * - Sources data from: /api/modules/{moduleName}/summary endpoints (Pillar 2 modules)
 * - Exports to: Power BI, Tableau (CSV/JSON format)
 * - Logs exports for: Pillar 6 (Compliance + audit trail)
 */

import React, { useState } from 'react';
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
