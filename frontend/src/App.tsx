import { Routes, Route, Link, useLocation } from 'react-router-dom';
import { FileText, LayoutDashboard, Cpu, Settings } from 'lucide-react';
import Dashboard from './pages/Dashboard';
import ApplicationDetail from './pages/ApplicationDetail';
import ModelManagement from './pages/ModelManagement';
import SettingsPage from './pages/Settings';

const navItems = [
  { path: '/', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/models', label: 'Models', icon: Cpu },
  { path: '/settings', label: 'Settings', icon: Settings },
];

export default function App() {
  const location = useLocation();

  return (
    <div className="flex h-screen">
      {/* Sidebar */}
      <aside className="w-64 bg-slate-900 text-white flex flex-col shrink-0">
        <div className="p-6 border-b border-slate-700">
          <div className="flex items-center gap-3">
            <FileText className="w-8 h-8 text-blue-400" />
            <div>
              <h1 className="text-lg font-bold leading-tight">Loan Underwriter</h1>
              <p className="text-xs text-slate-400">Multi-Agent System</p>
            </div>
          </div>
        </div>
        <nav className="flex-1 p-4 space-y-1">
          {navItems.map(({ path, label, icon: Icon }) => {
            const active = location.pathname === path;
            return (
              <Link
                key={path}
                to={path}
                className={`flex items-center gap-3 px-4 py-3 rounded-lg text-sm transition-colors no-underline ${
                  active
                    ? 'bg-blue-600 text-white'
                    : 'text-slate-300 hover:bg-slate-800'
                }`}
              >
                <Icon className="w-5 h-5" />
                {label}
              </Link>
            );
          })}
        </nav>
        <div className="p-4 text-xs text-slate-500 border-t border-slate-700">
          PyTorch + CrewAI + FastAPI
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-auto bg-slate-50">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/application/:id" element={<ApplicationDetail />} />
          <Route path="/models" element={<ModelManagement />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Routes>
      </main>
    </div>
  );
}
