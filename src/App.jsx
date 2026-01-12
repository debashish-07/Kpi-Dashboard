import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, NavLink, useLocation, Navigate } from 'react-router-dom';
import {
  LayoutDashboard,
  MessageSquare,
  Users,
  LogIn,
  UserPlus,
  Lock,
  Menu,
  TrendingUp,
  Package,
  DollarSign,
  BookOpen,
  BarChart3,
  ShieldCheck,
  Factory,
  Truck,
  MessageSquare as MessageIcon,
  Settings
} from 'lucide-react';

import Dashboard from './pages/Dashboard';
import QuarterlyReport from './pages/QuarterlyReport';
import KPIMasterTable from './pages/KPIMasterTable';
import KPISummary from './pages/KPISummary';
import ChartsView from './pages/ChartsView';
import MonthlyReport from './pages/MonthlyReport';
import Alerts from './pages/Alerts';
import ChatRoom from './pages/ChatRoom';
import UsersList from './pages/UsersList';
import Login from './pages/Login';
import SignUp from './pages/SignUp';
import AdminSection from './pages/AdminSection';
import KPIGovernance from './pages/KPIGovernance';

// ERP Module Pages
import OperationsOverview from './pages/modules/OperationsOverview';
import SalesOverview from './pages/modules/SalesOverview';
import InventoryOverview from './pages/modules/InventoryOverview';
import HCMOverview from './pages/modules/HCMOverview';
import WorkflowInbox from './pages/modules/WorkflowInbox';
import ReportingCenter from './pages/modules/ReportingCenter';
import SystemAdministration from './pages/modules/SystemAdministration';

import { DataProvider, useData } from './context/DataContext';
import './App.css';

// --- Layouts ---

// Error Boundary to surface runtime issues instead of blank screen
class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }
  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }
  componentDidCatch(error, info) {
    console.error('App runtime error:', error, info);
  }
  render() {
    if (this.state.hasError) {
      return (
        <div style={{ padding: '24px' }}>
          <div className="card" style={{ borderLeft: '4px solid #DC2626' }}>
            <div className="page-title">Something went wrong</div>
            <div className="page-subtitle">The UI hit an error. Please check the console for details.</div>
            <div className="text-sm" style={{ color: '#64748B' }}>{String(this.state.error)}</div>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}

const DashboardLayout = ({ children }) => {
  const { userRole, toggleRole } = useData();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [backendOnline, setBackendOnline] = useState(null);
  const location = useLocation();
  const API = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

  React.useEffect(() => { setSidebarOpen(false); }, [location]);

  // Backend status heartbeat
  React.useEffect(() => {
    const check = async () => {
      try {
        const controller = new AbortController();
        const timeout = setTimeout(() => controller.abort(), 3000);
        const res = await fetch(`${API}/health/system`, { signal: controller.signal });
        clearTimeout(timeout);
        setBackendOnline(res.ok);
      } catch (e) {
        setBackendOnline(false);
      }
    };
    check();
    const interval = setInterval(check, 15000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="app-container">
      {/* Mobile Overlay */}
      {sidebarOpen && (
        <div className="fixed inset-0 bg-black/50 z-40 md:hidden" onClick={() => setSidebarOpen(false)} />
      )}

      {/* Sidebar */}
      <aside className={`sidebar ${sidebarOpen ? 'open' : ''} bg-slate-900 text-slate-300`}>
        <div className="sidebar-header border-b border-slate-800">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
              <TrendingUp className="text-white" />
            </div>
            <span className="text-white font-bold text-lg">ERP System</span>
          </div>
        </div>

        <div className="p-4 text-xs font-bold text-slate-500 uppercase tracking-wider">Core</div>

        <nav className="sidebar-nav pt-0">
          <NavLink to="/" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <LayoutDashboard size={20} />
            <span>Overview</span>
          </NavLink>

          {/* PILLAR 3: GOVERNANCE & CONTROLS */}
          <div className="mt-4 px-4 text-xs font-bold text-slate-500 uppercase tracking-wider">🛡️ Governance</div>

          <NavLink to="/kpi-governance" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <ShieldCheck size={20} />
            <span>Decision Readiness</span>
          </NavLink>

          {/* PILLAR 2: DOMAIN MODULES */}
          <div className="mt-4 px-4 text-xs font-bold text-slate-500 uppercase tracking-wider">📦 Modules</div>

          <NavLink to="/operations/overview" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <Factory size={20} />
            <span>Operations</span>
          </NavLink>

          <NavLink to="/sales/overview" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <Truck size={20} />
            <span>Sales & Delivery</span>
          </NavLink>

          <NavLink to="/inventory/overview" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <Package size={20} />
            <span>Inventory</span>
          </NavLink>

          <NavLink to="/hcm/overview" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <Users size={20} />
            <span>HCM & Workforce</span>
          </NavLink>

          {/* PILLAR 4: WORKFLOWS */}
          <div className="mt-4 px-4 text-xs font-bold text-slate-500 uppercase tracking-wider">⚙️ Process</div>

          <NavLink to="/workflow/inbox" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <MessageIcon size={20} />
            <span>Approvals & Inbox</span>
          </NavLink>

          {/* PILLAR 5: REPORTING & ANALYTICS */}
          <div className="mt-4 px-4 text-xs font-bold text-slate-500 uppercase tracking-wider">📊 Insights</div>

          <NavLink to="/reports/center" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <BarChart3 size={20} />
            <span>Reports & Analytics</span>
          </NavLink>

          <NavLink to="/quarterly-report" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <BookOpen size={20} />
            <span>Quarterly Reports</span>
          </NavLink>

          {/* Legacy Navigation (Refactored Below) */}
          <div className="mt-4 px-4 text-xs font-bold text-slate-500 uppercase tracking-wider">Team</div>

          <NavLink to="/messages" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <MessageSquare size={20} />
            <span>Team Chat / AI</span>
          </NavLink>

          {/* PILLAR 6: EXTENSIBILITY & CONFIGURATION (Admin) */}
          {userRole === 'admin' && (
            <>
              <div className="mt-4 px-4 text-xs font-bold text-slate-500 uppercase tracking-wider">⚡ Admin</div>
              
              <NavLink to="/admin/system" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
                <Settings size={20} />
                <span>System Health</span>
              </NavLink>

              <NavLink to="/admin" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
                <Lock size={20} />
                <span>Deadlines & Updates</span>
              </NavLink>
            </>
          )}

          <div className="mt-auto border-t border-slate-800 pt-4">
            <NavLink to="/login" className="nav-item text-red-300 hover:bg-red-900/20 hover:text-red-200">
              <LogIn size={20} />
              <span>Log Out</span>
            </NavLink>
          </div>
        </nav>
      </aside>

      {/* Main Content */}
      <div className="main-wrapper">
        <header className="top-header">
          <div className="flex items-center gap-4">
            <button className="md:hidden text-slate-600" onClick={() => setSidebarOpen(true)}>
              <Menu size={24} />
            </button>
            <div className="hidden md:flex items-center bg-slate-100 rounded-full px-4 py-1.5 w-64">
              <span className="text-slate-400 text-sm">Search modules...</span>
            </div>
          </div>

          <div className="header-actions">
            <div className="flex items-center gap-2 mr-4">
              <span className="text-xs text-slate-500">Role:</span>
              <button onClick={toggleRole} className={`text-xs px-2 py-1 rounded font-medium ${userRole === 'admin' ? 'bg-purple-100 text-purple-700' : 'bg-slate-100 text-slate-700'}`}>
                {userRole === 'admin' ? 'Admin' : 'User'}
              </button>
            </div>
            <div className="flex items-center gap-2 mr-4">
              <span className="text-xs text-slate-500">Server:</span>
              <span className={`text-xs px-2 py-1 rounded font-medium ${
                backendOnline === true
                  ? 'bg-green-100 text-green-700'
                  : backendOnline === false
                  ? 'bg-red-100 text-red-700'
                  : 'bg-slate-100 text-slate-700'
              }`}>
                {backendOnline === true ? 'Online' : backendOnline === false ? 'Offline' : 'Checking...'}
              </span>
            </div>
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-full bg-blue-500 text-white flex items-center justify-center font-bold">
                {userRole === 'admin' ? 'A' : 'D'}
              </div>
              <span className="text-sm font-medium text-slate-700 hidden sm:block">
                Debashish Rout
              </span>
            </div>
          </div>
        </header>

        <main className="page-content">
          {children}
        </main>
      </div>
    </div>
  );
};

const AuthLayout = ({ children }) => {
  return (
    <div className="min-h-screen bg-slate-50 flex flex-col items-center justify-center p-4">
      <div className="mb-6 flex items-center gap-2">
        <div className="w-10 h-10 bg-primary-600 rounded-lg flex items-center justify-center shadow-lg shadow-blue-200">
          <TrendingUp className="text-white" size={24} />
        </div>
        <span className="text-slate-800 font-bold text-2xl tracking-tight">ERP PRO</span>
      </div>
      {children}
      <div className="mt-8 text-slate-400 text-sm">
        &copy; 2026 ERP System Prototype. All rights reserved.
      </div>
    </div>
  );
};

// --- Main App Component ---

function App() {
  return (
    <ErrorBoundary>
      <DataProvider>
        <Router>
          <Routes>
          {/* Auth Routes - Isolated Layout */}
          <Route path="/login" element={<AuthLayout><Login /></AuthLayout>} />
          <Route path="/signup" element={<AuthLayout><SignUp /></AuthLayout>} />

          {/* Dashboard Routes - Main Layout */}
          <Route path="/*" element={
            <DashboardLayout>
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/kpi-governance" element={<KPIGovernance />} />
                <Route path="/quarterly-report" element={<QuarterlyReport />} />
                <Route path="/reports/company-kpi-objectives" element={<KPIMasterTable />} />
                <Route path="/reports/kpi-summary" element={<KPISummary />} />
                <Route path="/reports/charts" element={<ChartsView />} />
                <Route path="/reports/monthly" element={<MonthlyReport />} />
                <Route path="/alerts" element={<Alerts />} />
                <Route path="/messages" element={<ChatRoom />} />
                <Route path="/users" element={<UsersList />} />
                <Route path="/admin" element={<AdminSection />} />
                
                {/* ERP Module Routes */}
                <Route path="/operations/overview" element={<OperationsOverview />} />
                <Route path="/sales/overview" element={<SalesOverview />} />
                <Route path="/inventory/overview" element={<InventoryOverview />} />
                <Route path="/hcm/overview" element={<HCMOverview />} />
                <Route path="/workflow/inbox" element={<WorkflowInbox />} />
                <Route path="/reports/center" element={<ReportingCenter />} />
                <Route path="/admin/system" element={<SystemAdministration />} />
                
                {/* Fallback */}
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </DashboardLayout>
          } />
          </Routes>
        </Router>
      </DataProvider>
    </ErrorBoundary>
  );
}

export default App;
