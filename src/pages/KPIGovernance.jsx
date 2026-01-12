import React, { useState, useEffect } from 'react';
import { BarChart3, Users, Settings, BookOpen, Activity, ShieldCheck, Zap, Database } from 'lucide-react';
import DecisionReadinessPanel from '../components/DecisionReadinessPanel';

/**
 * KPI Governance Page
 * Optimized for Enterprise Monitoring & Governance Health
 */
const KPIGovernance = () => {
  const [masterKpis, setMasterKpis] = useState([]);
  const [ownership, setOwnership] = useState([]);
  const [rules, setRules] = useState([]);
  const [health, setHealth] = useState(null);
  const [selectedKpi, setSelectedKpi] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchGovernanceData();
    const interval = setInterval(fetchGovernanceData, 30000); // Refresh every 30s
    return () => clearInterval(interval);
  }, []);

  const fetchGovernanceData = async () => {
    try {
      const [masterRes, ownershipRes, rulesRes, healthRes] = await Promise.all([
        fetch('http://localhost:5000/api/governance/master'),
        fetch('http://localhost:5000/api/governance/ownership'),
        fetch('http://localhost:5000/api/governance/rules'),
        fetch('http://localhost:5000/api/health/system')
      ]);

      const masterData = await masterRes.json();
      const ownershipData = await ownershipRes.json();
      const rulesData = await rulesRes.json();
      const healthData = await healthRes.json();

      setMasterKpis(masterData.kpis || []);
      setOwnership(ownershipData.ownership || []);
      setRules(rulesData.rules || []);
      setHealth(healthData);
      setLoading(false);
    } catch (error) {
      console.error('Failed to fetch governance data:', error);
      setLoading(false);
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'critical': return 'bg-red-100 text-red-800 border-red-200';
      case 'high': return 'bg-orange-100 text-orange-800 border-orange-200';
      case 'medium': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      default: return 'bg-slate-100 text-slate-800 border-slate-200';
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 p-4 md:p-8 text-slate-900 font-sans">
      <div className="max-w-7xl mx-auto space-y-8">

        {/* Header Section */}
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <div className="p-2 bg-blue-600 rounded-lg text-white">
                <ShieldCheck size={24} />
              </div>
              <h1 className="text-3xl font-black tracking-tight text-slate-900 underline decoration-blue-500/30 decoration-4 underline-offset-8">Decision Readiness</h1>
            </div>
            <p className="text-slate-500 font-medium ml-12">
              Real-time confidence indicators for operational and executive decisions.
            </p>
          </div>

          {health && (
            <div className="flex items-center gap-4 bg-white p-3 rounded-xl border border-slate-200 shadow-sm animate-in fade-in slide-in-from-right-4 duration-500">
              <div className="text-right">
                <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">System Integrity</p>
                <p className="text-sm font-black text-slate-900 flex items-center justify-end gap-1.5">
                  <span className={`w-2 h-2 rounded-full ${health.status === 'healthy' ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`} />
                  {health.status.toUpperCase()}
                </p>
              </div>
              <div className="h-10 w-px bg-slate-100" />
              <div>
                <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Confidence Score</p>
                <p className="text-sm font-black text-blue-600">{health.metrics.confidence_score_avg}%</p>
              </div>
            </div>
          )}
        </div>

        {/* Top Grid: Decision Readiness & Master Governance (reframed) */}
        <div className="grid grid-cols-1 xl:grid-cols-4 gap-6">
          {/* Decision Readiness Panel */}
          <div className="xl:col-span-1">
            <DecisionReadinessPanel />
          </div>

          {/* Main KPI Master Table */}
          <div className="xl:col-span-3 bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
            <div className="p-5 border-b border-slate-100 bg-white flex justify-between items-center">
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                <BookOpen size={20} className="text-slate-400" />
                KPI Coverage & Definitions
              </h2>
              <div className="text-[10px] font-bold text-slate-400 uppercase bg-slate-50 px-2 py-1 rounded">
                v2.0 Governing
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left">
                <thead>
                  <tr className="bg-slate-50/50 border-b border-slate-100">
                    <th className="px-6 py-4 text-[10px] font-bold text-slate-500 uppercase tracking-wider">KPI Identifier</th>
                    <th className="px-6 py-4 text-[10px] font-bold text-slate-500 uppercase tracking-wider">Formal Name</th>
                    <th className="px-6 py-4 text-[10px] font-bold text-slate-500 uppercase tracking-wider text-center">Severity</th>
                    <th className="px-6 py-4 text-[10px] font-bold text-slate-500 uppercase tracking-wider text-right">Target Level</th>
                    <th className="px-6 py-4 text-[10px) font-bold text-slate-500 uppercase tracking-wider text-center">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-50">
                  {masterKpis.map((kpi) => (
                    <tr
                      key={kpi.id}
                      onClick={() => setSelectedKpi(kpi)}
                      className={`hover:bg-blue-50/50 cursor-pointer transition-all duration-200 ${selectedKpi?.id === kpi.id ? 'bg-blue-50/80' : ''}`}
                    >
                      <td className="px-6 py-4">
                        <span className="font-mono text-xs text-blue-600 bg-blue-50 px-2 py-1 rounded">ID_{kpi.id}</span>
                      </td>
                      <td className="px-6 py-4">
                        <div className="text-sm font-bold text-slate-900">{kpi.name}</div>
                        <div className="text-[10px] text-slate-400 font-medium">Owner: {kpi.owner}</div>
                      </td>
                      <td className="px-6 py-4 text-center">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-black uppercase border ${getSeverityColor(kpi.severity)}`}>
                          {kpi.severity}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-right">
                        <div className="text-sm font-black text-slate-900">{kpi.target}{kpi.unit}</div>
                        <div className="text-[9px] text-slate-400 font-bold uppercase tracking-tighter">Current Threshold</div>
                      </td>
                      <td className="px-6 py-4 text-center">
                        {kpi.active ? (
                          <div className="inline-flex items-center gap-1 text-[10px] font-bold text-green-600">
                            <span className="w-1.5 h-1.5 bg-green-500 rounded-full" />
                            ACTIVE
                          </div>
                        ) : (
                          <div className="inline-flex items-center gap-1 text-[10px] font-bold text-slate-300">
                            <span className="w-1.5 h-1.5 bg-slate-200 rounded-full" />
                            INACTIVE
                          </div>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Right Panel: Integrity cockpits */}
          <div className="space-y-6">
            <div className="bg-slate-900 rounded-2xl p-5 text-white shadow-xl shadow-blue-900/10 border border-slate-800">
              <h3 className="text-xs font-black uppercase tracking-[0.2em] mb-6 text-blue-400 flex items-center gap-2">
                <Activity size={14} />
                Live Integrity
              </h3>

              <div className="space-y-4">
                {health?.checks.map((check, idx) => (
                  <div key={idx} className="flex items-center justify-between">
                    <div>
                      <p className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">{check.name.replace(/_/g, ' ')}</p>
                      <p className="text-[11px] text-slate-300 leading-tight">{check.message}</p>
                    </div>
                    {check.passed ? (
                      <div className="w-5 h-5 bg-green-500/10 border border-green-500/20 rounded-full flex items-center justify-center">
                        <div className="w-2 h-2 bg-green-500 rounded-full" />
                      </div>
                    ) : (
                      <div className="w-5 h-5 bg-red-500/10 border border-red-500/20 rounded-full flex items-center justify-center">
                        <div className="w-2 h-2 bg-red-500 rounded-full" />
                      </div>
                    )}
                  </div>
                ))}
              </div>

              <div className="mt-8 pt-6 border-t border-slate-800">
                <div className="flex justify-between items-end">
                  <div>
                    <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Records Tested</p>
                    <p className="text-xl font-black">{health?.metrics.data_records_processed.toLocaleString()}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Audit Latency</p>
                    <p className="text-xl font-black">{health?.metrics.kpi_calculation_time_ms}ms</p>
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm relative overflow-hidden group">
              <div className="absolute top-0 right-0 p-3 opacity-10 group-hover:opacity-20 transition-opacity">
                <Zap size={40} className="text-blue-600" />
              </div>
              <h3 className="text-xs font-black uppercase tracking-widest text-slate-400 mb-4">Resource Governance</h3>
              <div className="space-y-4">
                <div>
                  <div className="flex justify-between text-[11px] font-bold mb-1.5">
                    <span className="text-slate-600">AI Budget Utilization</span>
                    <span className="text-blue-600">{health?.metrics.ai_budget_used}%</span>
                  </div>
                  <div className="h-1.5 bg-slate-100 rounded-full overflow-hidden">
                    <div className="h-full bg-blue-600 rounded-full" style={{ width: `${health?.metrics.ai_budget_used || 0}%` }} />
                  </div>
                </div>
                <div>
                  <div className="flex justify-between text-[11px] font-bold mb-1.5">
                    <span className="text-slate-600">Delta Cache Efficiency</span>
                    <span className="text-purple-600">{Math.round((health?.metrics.cache_hit_rate || 0) * 100)}%</span>
                  </div>
                  <div className="h-1.5 bg-slate-100 rounded-full overflow-hidden">
                    <div className="h-full bg-purple-600 rounded-full" style={{ width: `${(health?.metrics.cache_hit_rate || 0) * 100}%` }} />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Dynamic Detail Plane */}
        {selectedKpi && (() => {
          const kpiOwnership = ownership.find(o => o.kpiId === selectedKpi.id);
          const kpiRule = rules.find(r => r.ruleId === selectedKpi.calculationRule);

          return (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
              <div className="lg:col-span-2 space-y-6">
                <div className="bg-white rounded-3xl shadow-lg border border-slate-200 p-8 relative overflow-hidden">
                  <div className="absolute top-0 left-0 w-1 h-32 bg-blue-600" />

                  <div className="flex justify-between items-start mb-8">
                    <div>
                      <h3 className="text-3xl font-black text-slate-900 tracking-tight">{selectedKpi.name}</h3>
                      <div className="flex gap-4 mt-2">
                        <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Revision_v{kpiRule?.version || '1.0'}</span>
                        <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Period: {selectedKpi.frequency}</span>
                      </div>
                    </div>
                    <button
                      onClick={(e) => { e.stopPropagation(); setSelectedKpi(null); }}
                      className="w-10 h-10 rounded-full bg-slate-50 flex items-center justify-center hover:bg-slate-100 transition-colors text-slate-400"
                    >
                      ✕
                    </button>
                  </div>

                  <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mb-12">
                    <div className="space-y-1">
                      <p className="text-[9px] font-black text-slate-400 uppercase tracking-[0.1em]">Metric Target</p>
                      <p className="text-2xl font-black text-slate-900">{selectedKpi.target}{selectedKpi.unit}</p>
                    </div>
                    <div className="space-y-1">
                      <p className="text-[9px] font-black text-slate-400 uppercase tracking-[0.1em]">Warning Floor</p>
                      <p className="text-2xl font-black text-yellow-600">{selectedKpi.threshold.warning}{selectedKpi.unit}</p>
                    </div>
                    <div className="space-y-1">
                      <p className="text-[9px] font-black text-slate-400 uppercase tracking-[0.1em]">Critical Floor</p>
                      <p className="text-2xl font-black text-red-600">{selectedKpi.threshold.critical}{selectedKpi.unit}</p>
                    </div>
                    <div className="space-y-1">
                      <p className="text-[9px] font-black text-slate-400 uppercase tracking-[0.1em]">Data Source</p>
                      <p className="text-2xl font-bold text-slate-900 uppercase flex items-center gap-1.5">
                        <Database size={16} className="text-slate-300" />
                        {(selectedKpi.source || 'SYSTEM_INTERNAL').split('_')[0]}
                      </p>
                    </div>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-10">
                    <div className="space-y-4">
                      <h4 className="text-[11px] font-black text-slate-900 uppercase tracking-widest flex items-center gap-2">
                        <div className="w-4 h-1 bg-blue-600" />
                        Strategic Alignment
                      </h4>
                      <p className="text-sm font-medium text-slate-600 leading-relaxed bg-slate-50/50 p-5 rounded-2xl border border-slate-100 italic">
                        "{selectedKpi.description}"
                      </p>
                    </div>

                    <div className="space-y-4">
                      <h4 className="text-[11px] font-black text-slate-900 uppercase tracking-widest flex items-center gap-2">
                        <div className="w-4 h-1 bg-purple-600" />
                        Execution Logic
                      </h4>
                      {kpiRule ? (
                        <div className="bg-purple-50/50 p-5 rounded-2xl border border-purple-100 group hover:border-purple-200 transition-colors">
                          <p className="text-sm font-black text-purple-900 mb-1">{kpiRule.name}</p>
                          <p className="text-[11px] text-purple-700/80 mb-4 leading-relaxed font-medium">{kpiRule.description}</p>
                          <div className="bg-white p-4 rounded-xl border border-purple-200 font-mono text-[10px] text-purple-900 shadow-sm overflow-x-auto">
                            {kpiRule.logic.numerator ? (
                              <div className="space-y-2">
                                <div className="flex gap-3"><span className="opacity-40 font-black">NUM:</span> {kpiRule.logic.numerator}</div>
                                <div className="h-px bg-purple-50" />
                                <div className="flex gap-3"><span className="opacity-40 font-black">DEN:</span> {kpiRule.logic.denominator}</div>
                              </div>
                            ) : (
                              <div className="flex gap-3"><span className="opacity-40 font-black">LOGIC:</span> {kpiRule.logic.filter}</div>
                            )}
                          </div>
                        </div>
                      ) : (
                        <div className="text-xs text-slate-400 italic p-6 border-2 border-dashed border-slate-100 rounded-2xl text-center">
                          Engine rule mapping required
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>

              {/* Ownership Card */}
              <div className="bg-white rounded-3xl shadow-sm border border-slate-200 p-8 flex flex-col">
                <h4 className="text-[11px] font-black text-slate-900 uppercase tracking-widest mb-10 flex items-center gap-2">
                  <Users size={18} className="text-blue-600" />
                  Accountability Map
                </h4>

                {kpiOwnership ? (
                  <div className="flex-1 flex flex-col">
                    <div className="bg-blue-600 rounded-2xl p-6 text-white mb-8 shadow-lg shadow-blue-200">
                      <p className="text-[9px] font-bold text-blue-200 uppercase tracking-[0.2em] mb-2">Lead Functional Owner</p>
                      <p className="text-lg font-black">{kpiOwnership.primaryOwner.department.toUpperCase()}</p>
                      <p className="text-sm font-medium opacity-90">{kpiOwnership.primaryOwner.role}</p>
                    </div>

                    <div className="space-y-6 flex-1">
                      <div className="space-y-4">
                        <p className="text-[9px] font-black text-slate-400 uppercase tracking-widest">Escalation Strategy</p>
                        <div className="space-y-2">
                          {kpiOwnership.escalationPath.map((role, idx) => (
                            <div key={idx} className="flex items-center gap-4 group">
                              <div className="relative">
                                <div className={`w-2.5 h-2.5 rounded-full border-2 ${idx === 0 ? 'bg-blue-600 border-blue-200' : 'bg-white border-slate-200 group-hover:border-blue-300'} transition-all`} />
                                {idx < kpiOwnership.escalationPath.length - 1 && (
                                  <div className="absolute top-2.5 left-1 w-[1px] h-6 bg-slate-100" />
                                )}
                              </div>
                              <div className={`text-[11px] font-bold ${idx === 0 ? 'text-slate-900' : 'text-slate-500'}`}>
                                {role}
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>

                    <div className="mt-auto pt-8 border-t border-slate-100 grid grid-cols-2 gap-4">
                      <div className="bg-slate-50 p-3 rounded-xl">
                        <p className="text-[9px] font-black text-slate-400 uppercase mb-1">Audit Cycle</p>
                        <p className="text-xs font-black text-slate-900">{kpiOwnership.reviewFrequency.toUpperCase()}</p>
                      </div>
                      <div className="bg-slate-50 p-3 rounded-xl">
                        <p className="text-[9px] font-black text-slate-400 uppercase mb-1">Target Access</p>
                        <div className="flex gap-1 overflow-x-auto no-scrollbar">
                          {kpiOwnership.secondaryOwners.slice(0, 2).map((_, i) => (
                            <div key={i} className="w-4 h-4 rounded-full bg-slate-200 border-2 border-white" />
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="flex-1 flex flex-col items-center justify-center space-y-4 bg-slate-50 rounded-3xl border-2 border-dashed border-slate-100">
                    <Database size={32} className="text-slate-200" />
                    <p className="text-xs text-slate-400 font-bold uppercase tracking-widest">Map Ownership Data</p>
                  </div>
                )}
              </div>
            </div>
          );
        })()}

        {/* System Foundation Meta-Badges removed per request */}
      </div>
    </div>
  );
};

export default KPIGovernance;
