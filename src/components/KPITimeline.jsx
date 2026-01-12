import React, { useState, useEffect } from 'react';
import { Calendar, AlertCircle, CheckCircle } from 'lucide-react';

/**
 * KPI Timeline Component
 * Shows event history for a specific KPI
 */
const KPITimeline = ({ kpiId }) => {
  const [timeline, setTimeline] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchTimeline();
  }, [kpiId]);

  const fetchTimeline = async () => {
    try {
      const response = await fetch(`http://localhost:5000/api/kpi/timeline/${kpiId}`);
      const data = await response.json();
      setTimeline(data);
      setLoading(false);
    } catch (error) {
      console.error('Failed to fetch timeline:', error);
      setLoading(false);
    }
  };

  if (loading) return <div className="text-xs text-slate-500">Loading timeline...</div>;
  if (!timeline) return <div className="text-xs text-red-600">Failed to load timeline</div>;

  const getEventIcon = (eventType) => {
    switch (eventType) {
      case 'target_change':
        return <AlertCircle size={14} className="text-blue-600" />;
      case 'breach':
        return <AlertCircle size={14} className="text-red-600" />;
      case 'resolution':
        return <CheckCircle size={14} className="text-green-600" />;
      default:
        return <Calendar size={14} className="text-slate-500" />;
    }
  };

  const getEventColor = (eventType) => {
    switch (eventType) {
      case 'target_change':
        return 'border-l-blue-500 bg-blue-50';
      case 'breach':
        return 'border-l-red-500 bg-red-50';
      case 'resolution':
        return 'border-l-green-500 bg-green-50';
      default:
        return 'border-l-slate-300 bg-slate-50';
    }
  };

  return (
    <div className="bg-white rounded-lg border border-slate-200 p-4">
      <h3 className="text-sm font-semibold text-slate-900 mb-3">Event Timeline</h3>
      
      {timeline.total_events === 0 ? (
        <p className="text-xs text-slate-500">No events recorded for this KPI</p>
      ) : (
        <div className="space-y-2 max-h-60 overflow-y-auto">
          {timeline.recent_events.map((event, idx) => (
            <div key={idx} className={`p-2 rounded border-l-4 ${getEventColor(event.event_type)}`}>
              <div className="flex items-start gap-2">
                {getEventIcon(event.event_type)}
                <div className="flex-1 min-w-0">
                  <p className="text-xs font-semibold text-slate-900 capitalize">
                    {event.event_type.replace(/_/g, ' ')}
                  </p>
                  <p className="text-xs text-slate-600">
                    {new Date(event.timestamp).toLocaleString()}
                  </p>
                  {event.details && (
                    <p className="text-xs text-slate-600 mt-1">
                      {JSON.stringify(event.details).substring(0, 60)}...
                    </p>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
      
      {timeline.total_events > 5 && (
        <p className="text-xs text-slate-500 mt-2 text-center">
          +{timeline.total_events - 5} more events
        </p>
      )}
    </div>
  );
};

export default KPITimeline;
