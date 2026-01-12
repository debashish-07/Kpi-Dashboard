import React from 'react';

const KPICard = ({ title, value, target, status, icon: Icon, color }) => {
  const getStatusColor = (status) => {
    const colors = {
      'Excellent': 'border-green-500 bg-green-50',
      'Normal': 'border-blue-500 bg-blue-50',
      'Warning': 'border-orange-500 bg-orange-50',
      'Critical': 'border-red-500 bg-red-50'
    };
    return colors[status] || 'border-slate-500 bg-slate-50';
  };

  return (
    <div className={`bg-white rounded-lg shadow p-6 border-l-4 ${getStatusColor(status)} hover:shadow-lg transition-all`}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-slate-600 text-sm font-medium">{title}</p>
          <p className="text-3xl font-bold text-slate-900 mt-1">{value}</p>
          <p className="text-xs text-slate-500 mt-2">Target: {target}</p>
        </div>
        {Icon && <Icon className={`text-${color}-500`} size={32} />}
      </div>
      <span className="inline-block mt-3 px-2 py-1 text-xs font-semibold rounded-full bg-current text-white">
        {status}
      </span>
    </div>
  );
};

export default KPICard;
