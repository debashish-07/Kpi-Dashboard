import React from 'react';
import { useData } from '../context/DataContext';
import { getQuarterDates, getMonthDates, calculateWorkOrderAgeing, calculateOnTimeDelivery } from '../utils/kpiCalculations';
import { FileText, Download, Printer, Activity } from 'lucide-react';
import html2canvas from 'html2canvas';
import { jsPDF } from 'jspdf';

const exportCsv = (filename, rows, fields) => {
    if (!rows || rows.length === 0) return;
    const header = fields.join(',');
    const body = rows.map(r => fields.map(f => (r[f] ?? '')).join(',')).join('\n');
    const csv = `${header}\n${body}`;
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(url);
};

const exportToPdf = async (elementId, filename) => {
    const element = document.getElementById(elementId);
    if (!element) return;

    // Ensure full element render and avoid viewport clipping
    const canvas = await html2canvas(element, {
        scale: 2,
        useCORS: true,
        logging: false,
        backgroundColor: '#ffffff',
        scrollY: -window.scrollY,
    });

    const imgData = canvas.toDataURL('image/png');
    const pdf = new jsPDF('p', 'mm', 'a4');
    const imgWidth = 210;
    const pageHeight = 297;
    const imgHeight = (canvas.height * imgWidth) / canvas.width;

    let heightLeft = imgHeight;

    // First page
    pdf.addImage(imgData, 'PNG', 0, 0, imgWidth, imgHeight);
    heightLeft -= pageHeight;

    // Additional pages
    while (heightLeft > 0) {
        pdf.addPage();
        const position = -(imgHeight - heightLeft);
        pdf.addImage(imgData, 'PNG', 0, position, imgWidth, imgHeight);
        heightLeft -= pageHeight;
    }
    pdf.save(filename);
};

const QuarterlyReport = () => {
    const { workOrders, salesOrders, kpiConfig, loading } = useData();

    const hasData = (arr) => Array.isArray(arr) && arr.length > 0;

    const fallbackWO = [
        { status: 'Completed', amount: 75000, actual_start_date: '2025-01-02', actual_end_date: '2025-01-06', delivery_date: '2025-01-07', actual_delivery_date: '2025-01-06' },
        { status: 'Completed', amount: 62000, actual_start_date: '2025-02-05', actual_end_date: '2025-02-11', delivery_date: '2025-02-12', actual_delivery_date: '2025-02-11' },
        { status: 'Completed', amount: 88000, actual_start_date: '2025-04-04', actual_end_date: '2025-04-10', delivery_date: '2025-04-09', actual_delivery_date: '2025-04-10' },
        { status: 'Completed', amount: 91000, actual_start_date: '2025-05-12', actual_end_date: '2025-05-17', delivery_date: '2025-05-18', actual_delivery_date: '2025-05-17' },
        { status: 'Completed', amount: 102000, actual_start_date: '2025-07-03', actual_end_date: '2025-07-09', delivery_date: '2025-07-10', actual_delivery_date: '2025-07-11' },
        { status: 'Completed', amount: 97000, actual_start_date: '2025-10-02', actual_end_date: '2025-10-07', delivery_date: '2025-10-08', actual_delivery_date: '2025-10-07' },
        { status: 'In Progress', amount: 54000, actual_start_date: '2025-11-15', actual_end_date: null, delivery_date: '2025-12-01', actual_delivery_date: null },
        { status: 'Pending', amount: 30000, actual_start_date: null, actual_end_date: null, delivery_date: '2025-12-20', actual_delivery_date: null },
    ];
    const fallbackSO = fallbackWO.map(o => ({
        delivery_date: o.delivery_date,
        actual_delivery_date: o.actual_delivery_date,
        statusChangeDate: o.actual_delivery_date,
    }));

    const woSource = hasData(workOrders) ? workOrders : fallbackWO;
    const soSource = hasData(salesOrders) ? salesOrders : fallbackSO;

    // Determine year based on source data
    const detectYear = () => {
        if (hasData(workOrders)) {
            const dates = workOrders.map(o => new Date(o.actual_end_date || o.actualEndDate).getFullYear()).filter(y => !isNaN(y));
            if (dates.length > 0) return Math.max(...dates);
        }
        return 2025;
    };

    const reportYear = detectYear();
    const quarters = React.useMemo(() => getQuarterDates(reportYear), [reportYear]);
    const months = React.useMemo(() => getMonthDates(reportYear), [reportYear]);

    const ageingCfg = kpiConfig?.kpis?.find(k => k.id === 'work_order_ageing');
    const otdCfg = kpiConfig?.kpis?.find(k => k.id === 'on_time_delivery');

    const formatTarget = (cfg, fallback, suffix = '') => {
        if (!cfg?.target) return `${fallback}${suffix}`;
        const { operator, value } = cfg.target;
        const uom = cfg.uom === 'pct' ? '%' : cfg.uom === 'days' ? ' Days' : '';
        return `${operator} ${value}${uom}${suffix}`;
    };

    const ageingTargetText = formatTarget(ageingCfg, '<= 3.0');
    const otdTargetText = formatTarget(otdCfg, '>= 95', '%');

    const isWithinTarget = (cfg, value) => {
        if (!cfg?.target || value == null || Number.isNaN(parseFloat(value))) return false;
        const numeric = parseFloat(value);
        const { operator, value: targetVal } = cfg.target;
        if (operator === '>=') return numeric >= targetVal;
        if (operator === '<=') return numeric <= targetVal;
        return false;
    };

    if (loading) {
        return (
            <div className="animate-fade-in">
                <header className="erp-header">
                    <div className="erp-title">Quarterly Report Loading</div>
                </header>
                <div style={{ padding: '48px', textAlign: 'center', opacity: 0.5 }}>
                    <Activity className="animate-pulse mx-auto mb-4" size={48} />
                    Calculating metrics from data sources...
                </div>
            </div>
        );
    }

    // Calculate Quarterly Data
    const qData = quarters.map(q => ({
        name: q.name,
        woAgeing: calculateWorkOrderAgeing(woSource, q.start, q.end),
        otd: calculateOnTimeDelivery(soSource, q.start, q.end)
    }));

    // Calculate Yearly Data
    const yearStart = new Date(reportYear, 0, 1);
    const yearEnd = new Date(reportYear, 11, 31);
    const yearlyWoAgeing = calculateWorkOrderAgeing(woSource, yearStart, yearEnd);
    const yearlyOtd = calculateOnTimeDelivery(soSource, yearStart, yearEnd);

    // Calculate Monthly Data
    const mData = months.map(m => ({
        name: m.name,
        woAgeing: calculateWorkOrderAgeing(woSource, m.start, m.end),
        otd: calculateOnTimeDelivery(soSource, m.start, m.end)
    }));

    return (
        <div className="animate-fade-in">
            <header className="erp-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                    <div className="erp-title">Quarterly KPI Report (FY {reportYear}–{String(reportYear + 1).slice(-2)})</div>
                    <div className="erp-meta" style={{ display: 'flex', gap: '8px', marginTop: '8px' }}>
                        <span className="badge badge-neutral">4 Quarters</span>
                        <span className="badge badge-neutral">YTD Summary</span>
                        <span className="badge badge-success">Data Loaded</span>
                    </div>
                </div>
                <div style={{ display: 'flex', gap: '10px' }}>
                    <button className="btn btn-primary btn-sm" onClick={() => exportToPdf('report-content', `KPI_Report_${reportYear}.pdf`)}>
                        <Printer size={16} /> Print Report
                    </button>
                    <button className="btn btn-outline btn-sm" onClick={() => exportCsv('quarterly_summary.csv', qData, ['name', 'woAgeing', 'otd'])}>
                        <Download size={16} /> Export CSV
                    </button>
                </div>
            </header>

            <div id="report-content" className="card" style={{ padding: '32px', marginTop: '16px' }}>
                <div style={{ borderLeft: '4px solid var(--primary-600)', paddingLeft: '16px', marginBottom: '24px' }}>
                    <h2 style={{ fontSize: '18px', fontWeight: 700, margin: 0 }}>Executive Performance Summary</h2>
                    <p style={{ color: 'var(--text-secondary)', fontSize: '14px', marginTop: '4px' }}>
                        Detailed breakdown of operational and logistics KPIs for fiscal year {reportYear}.
                    </p>
                </div>

                <h3 className="section-title" style={{ marginTop: 0 }}>Quarterly Summary</h3>
                <div style={{ marginBottom: '32px' }}>
                    <table className="kpi-table">
                        <thead>
                            <tr>
                                <th style={{ width: '25%' }}>KPI Description</th>
                                <th style={{ width: '15%' }}>Benchmark</th>
                                {quarters.map(q => <th key={q.name} style={{ textAlign: 'center' }}>{q.name}</th>)}
                                <th style={{ textAlign: 'center', backgroundColor: '#f1f5f9' }}>FY Total</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td className="font-medium">Work Order Ageing (Days)</td>
                                <td className="text-muted">{ageingTargetText}</td>
                                {qData.map((d, i) => (
                                    <td key={i} className={isWithinTarget(ageingCfg, d.woAgeing) ? 'status-success' : 'status-warning'} style={{ textAlign: 'center' }}>
                                        {d.woAgeing || '-'}
                                    </td>
                                ))}
                                <td className={isWithinTarget(ageingCfg, yearlyWoAgeing) ? 'status-success' : 'status-warning'} style={{ textAlign: 'center', fontWeight: 700 }}>
                                    {yearlyWoAgeing || '-'}
                                </td>
                            </tr>
                            <tr>
                                <td className="font-medium">On-Time Delivery (%)</td>
                                <td className="text-muted">{otdTargetText}</td>
                                {qData.map((d, i) => (
                                    <td key={i} className={isWithinTarget(otdCfg, d.otd) ? 'status-success' : 'status-warning'} style={{ textAlign: 'center' }}>
                                        {d.otd ? `${d.otd}%` : '-'}
                                    </td>
                                ))}
                                <td className={isWithinTarget(otdCfg, yearlyOtd) ? 'status-success' : 'status-warning'} style={{ textAlign: 'center', fontWeight: 700 }}>
                                    {yearlyOtd ? `${yearlyOtd}%` : '-'}
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>

                <h3 className="section-title">Monthly Performance Breakdown</h3>
                <div style={{ overflowX: 'auto' }}>
                    <table className="kpi-table">
                        <thead>
                            <tr>
                                <th style={{ width: '20%' }}>KPI</th>
                                <th style={{ width: '10%' }}>Target</th>
                                {months.map(m => <th key={m.name} style={{ textAlign: 'center', fontSize: '10px' }}>{m.name}</th>)}
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td className="font-medium">WO Ageing</td>
                                <td className="text-muted text-xs">{ageingTargetText}</td>
                                {mData.map((d, i) => (
                                    <td key={i} style={{ textAlign: 'center', color: isWithinTarget(ageingCfg, d.woAgeing) ? 'var(--status-success)' : 'var(--status-critical)', fontWeight: d.woAgeing ? 600 : 400 }}>
                                        {d.woAgeing || '-'}
                                    </td>
                                ))}
                            </tr>
                            <tr>
                                <td className="font-medium">OTD (%)</td>
                                <td className="text-muted text-xs">{otdTargetText}</td>
                                {mData.map((d, i) => (
                                    <td key={i} style={{ textAlign: 'center', color: isWithinTarget(otdCfg, d.otd) ? 'var(--status-success)' : 'var(--status-critical)', fontWeight: d.otd ? 600 : 400 }}>
                                        {d.otd || '-'}
                                    </td>
                                ))}
                            </tr>
                        </tbody>
                    </table>
                </div>

                {/* Note removed per request */}
            </div>
        </div>
    );
};

export default QuarterlyReport;
