import React, { useState } from 'react';
import { useData } from '../context/DataContext';
import { Plus, Save } from 'lucide-react';

const DataEntry = () => {
    const { addWorkOrder, addSalesOrder } = useData();
    const [activeTab, setActiveTab] = useState('wo'); // 'wo' or 'so'

    // Form States
    const [woForm, setWoForm] = useState({ workOrderNumber: '', actualStartDate: '', actualEndDate: '' });
    const [soForm, setSoForm] = useState({ salesOrderNumber: '', deliveryDate: '', statusChangeDate: '' });

    const handleWoSubmit = (e) => {
        e.preventDefault();
        addWorkOrder(woForm);
        setWoForm({ workOrderNumber: '', actualStartDate: '', actualEndDate: '' });
        alert('Work Order Added');
    };

    const handleSoSubmit = (e) => {
        e.preventDefault();
        addSalesOrder(soForm);
        setSoForm({ salesOrderNumber: '', deliveryDate: '', statusChangeDate: '' });
        alert('Sales Order Added');
    };

    return (
        <div>
            <header className="erp-header">
                <div className="erp-title">Data Entry</div>
                <div style={{ display: 'flex', gap: '8px' }}>
                    <button
                        className="btn-small"
                        style={{
                            background: activeTab === 'wo' ? 'var(--primary)' : 'white',
                            color: activeTab === 'wo' ? 'white' : 'var(--gray-800)',
                            borderColor: activeTab === 'wo' ? 'var(--primary)' : 'var(--gray-300)'
                        }}
                        onClick={() => setActiveTab('wo')}
                    >
                        Work Orders
                    </button>
                    <button
                        className="btn-small"
                        style={{
                            background: activeTab === 'so' ? 'var(--primary)' : 'white',
                            color: activeTab === 'so' ? 'white' : 'var(--gray-800)',
                            borderColor: activeTab === 'so' ? 'var(--primary)' : 'var(--gray-300)'
                        }}
                        onClick={() => setActiveTab('so')}
                    >
                        Sales Orders
                    </button>
                </div>
            </header>
            <div style={{ padding: '24px' }} className="card-block">

            {activeTab === 'wo' ? (
                <form onSubmit={handleWoSubmit}>
                    <div className="form-group">
                        <label className="form-label">Work Order Number</label>
                        <input
                            type="text"
                            className="form-input"
                            required
                            value={woForm.workOrderNumber}
                            onChange={e => setWoForm({ ...woForm, workOrderNumber: e.target.value })}
                        />
                    </div>
                    <div className="form-group">
                        <label className="form-label">Actual Start Date</label>
                        <input
                            type="date"
                            className="form-input"
                            required
                            value={woForm.actualStartDate}
                            onChange={e => setWoForm({ ...woForm, actualStartDate: e.target.value })}
                        />
                    </div>
                    <div className="form-group">
                        <label className="form-label">Actual End Date</label>
                        <input
                            type="date"
                            className="form-input"
                            required
                            value={woForm.actualEndDate}
                            onChange={e => setWoForm({ ...woForm, actualEndDate: e.target.value })}
                        />
                    </div>
                    <button type="submit" className="btn btn-primary">
                        <Save size={18} /> Save Work Order
                    </button>
                </form>
            ) : (
                <form onSubmit={handleSoSubmit}>
                    <div className="form-group">
                        <label className="form-label">Sales Order Number</label>
                        <input
                            type="text"
                            className="form-input"
                            required
                            value={soForm.salesOrderNumber}
                            onChange={e => setSoForm({ ...soForm, salesOrderNumber: e.target.value })}
                        />
                    </div>
                    <div className="form-group">
                        <label className="form-label">Delivery Date (Promised)</label>
                        <input
                            type="date"
                            className="form-input"
                            required
                            value={soForm.deliveryDate}
                            onChange={e => setSoForm({ ...soForm, deliveryDate: e.target.value })}
                        />
                    </div>
                    <div className="form-group">
                        <label className="form-label">Status Change Date (Completed)</label>
                        <input
                            type="date"
                            className="form-input"
                            required
                            value={soForm.statusChangeDate}
                            onChange={e => setSoForm({ ...soForm, statusChangeDate: e.target.value })}
                        />
                    </div>
                    <button type="submit" className="btn-small\" style={{ background: 'var(--primary)', color: 'white', borderColor: 'var(--primary)' }}>
                        <Save size={16} /> Save Sales Order
                    </button>
                </form>
            )}
        </div>
        </div>
    );
};

export default DataEntry;
