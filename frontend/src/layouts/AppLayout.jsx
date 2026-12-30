import React, { useState } from 'react';
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LayoutDashboard,
  Upload,
  FileCheck2,
  Compass,
  GitCompare,
  GraduationCap,
  BookOpen,
  History,
  BarChart3,
  Settings,
  User,
  LogOut,
  ShieldCheck,
  Users,
  Briefcase,
  Tags,
  Library,
  Database,
  Menu,
  X,
  Sparkles,
  PanelLeftClose,
  PanelLeftOpen,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { ThemeToggle } from '../components/common/UI';

const candidateNav = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/profile', label: 'My Profile', icon: User },
  { to: '/upload', label: 'Resume Upload', icon: Upload },
  { to: '/evaluation', label: 'Resume Analysis', icon: FileCheck2 },
  { to: '/recommendations', label: 'Career Recommendations', icon: Compass },
  { to: '/skill-gap', label: 'Skill Gap Analysis', icon: GitCompare },
  { to: '/roadmap', label: 'Learning Roadmap', icon: GraduationCap },
  { to: '/progress', label: 'Learning Progress', icon: BookOpen },
  { to: '/history', label: 'Resume History', icon: History },
  { to: '/benchmarks', label: 'AI Benchmark Lab', icon: BarChart3 },
  { to: '/settings', label: 'Settings', icon: Settings },
];

const adminNav = [
  { to: '/admin', label: 'Admin Overview', icon: ShieldCheck, end: true },
  { to: '/admin/users', label: 'Candidates', icon: Users },
  { to: '/admin/roles', label: 'Job Roles', icon: Briefcase },
  { to: '/admin/skills', label: 'Skill Taxonomy', icon: Tags },
  { to: '/admin/resources', label: 'Learning Resources', icon: Library },
  { to: '/admin/index', label: 'Vector Index & Logs', icon: Database },
];

export default function AppLayout({ isAdminSection = false }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [collapsed, setCollapsed] = useState(false);

  const navItems = isAdminSection ? adminNav : candidateNav;

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen flex bg-[#fafafa] dark:bg-[#09090b] text-slate-900 dark:text-zinc-100">
      <AnimatePresence>
        {sidebarOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-slate-950/50 backdrop-blur-xs z-30 lg:hidden"
            onClick={() => setSidebarOpen(false)}
          />
        )}
      </AnimatePresence>

      {/* Sidebar */}
      <aside
        className={`fixed lg:static inset-y-0 left-0 z-40 flex flex-col border-r border-slate-200/80 dark:border-zinc-800/80 bg-white dark:bg-[#0c0c0f] transition-all duration-200 ${
          collapsed ? 'w-[76px]' : 'w-64'
        } ${sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}
      >
        <div className="h-16 px-4 flex items-center justify-between border-b border-slate-200/70 dark:border-zinc-800/70">
          <Link to="/" className="flex items-center gap-2.5 min-w-0">
            <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-indigo-600 to-violet-600 flex items-center justify-center text-white shadow-sm shadow-indigo-500/30 shrink-0">
              <Sparkles className="h-4 w-4" />
            </div>
            {!collapsed && (
              <div className="truncate">
                <p className="text-sm font-bold text-slate-900 dark:text-white leading-tight">CareerPath AI</p>
                <p className="text-[10px] font-medium text-indigo-600 dark:text-indigo-400">
                  {isAdminSection ? 'Admin Console' : 'AI Career Platform'}
                </p>
              </div>
            )}
          </Link>
          <button
            className="hidden lg:flex h-7 w-7 items-center justify-center rounded-lg text-slate-400 hover:bg-slate-100 hover:text-slate-700 dark:hover:bg-zinc-800 dark:hover:text-zinc-200"
            onClick={() => setCollapsed(!collapsed)}
            title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {collapsed ? <PanelLeftOpen className="h-4 w-4" /> : <PanelLeftClose className="h-4 w-4" />}
          </button>
          <button className="lg:hidden text-slate-400" onClick={() => setSidebarOpen(false)}>
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto px-2.5 py-4 space-y-1">
          {navItems.map(({ to, label, icon: Icon, end }) => {
            const active = end ? location.pathname === to : location.pathname.startsWith(to);
            return (
              <NavLink
                key={to}
                to={to}
                end={end}
                onClick={() => setSidebarOpen(false)}
                title={collapsed ? label : undefined}
                className={`relative flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-colors ${
                  active
                    ? 'text-indigo-700 dark:text-white'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100/80 dark:text-zinc-400 dark:hover:text-zinc-100 dark:hover:bg-zinc-900'
                }`}
              >
                {active && (
                  <motion.div
                    layoutId="activeNavIndicator"
                    transition={{ type: 'spring', stiffness: 420, damping: 32 }}
                    className="absolute inset-0 rounded-xl bg-gradient-to-r from-indigo-500/12 to-violet-500/12 border border-indigo-200/70 dark:from-indigo-500/20 dark:to-violet-500/15 dark:border-indigo-500/30"
                  />
                )}
                <Icon className="h-4 w-4 shrink-0 relative z-10" />
                {!collapsed && <span className="relative z-10 truncate">{label}</span>}
              </NavLink>
            );
          })}

          {user?.role === 'admin' && (
            <div className="pt-4 mt-4 border-t border-slate-200/70 dark:border-zinc-800/70">
              <Link
                to={isAdminSection ? '/dashboard' : '/admin'}
                className="flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:bg-indigo-50 dark:hover:bg-indigo-500/10 transition"
              >
                {isAdminSection ? <LayoutDashboard className="h-4 w-4 shrink-0" /> : <ShieldCheck className="h-4 w-4 shrink-0" />}
                {!collapsed && <span>{isAdminSection ? 'Candidate View' : 'Admin Console'}</span>}
              </Link>
            </div>
          )}
        </nav>

        <div className="p-3 border-t border-slate-200/70 dark:border-zinc-800/70">
          {!collapsed && (
            <div className="flex items-center gap-2.5 mb-3 px-1.5">
              <div className="h-9 w-9 rounded-full bg-gradient-to-br from-indigo-500 to-violet-600 text-white flex items-center justify-center text-sm font-bold shrink-0 shadow-sm">
                {user?.full_name?.[0]?.toUpperCase() || 'U'}
              </div>
              <div className="min-w-0">
                <p className="text-sm font-semibold text-slate-900 dark:text-white truncate">{user?.full_name}</p>
                <p className="text-[11px] text-slate-500 dark:text-zinc-400 truncate capitalize">{user?.role}</p>
              </div>
            </div>
          )}
          <button onClick={handleLogout} className="w-full btn-secondary text-xs py-2" title="Sign Out">
            <LogOut className="h-3.5 w-3.5 shrink-0" />
            {!collapsed && <span>Sign Out</span>}
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-16 glass sticky top-0 z-20 px-4 lg:px-8 flex items-center justify-between border-b border-slate-200/70 dark:border-zinc-800/70">
          <div className="flex items-center gap-3">
            <button
              className="lg:hidden p-2 rounded-lg text-slate-600 dark:text-zinc-300 hover:bg-slate-100 dark:hover:bg-zinc-800"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu className="h-5 w-5" />
            </button>
            <p className="hidden md:block text-xs text-slate-500 dark:text-zinc-400">
              AI-powered semantic career guidance & personalized re-education
            </p>
          </div>
          <div className="flex items-center gap-2.5">
            <ThemeToggle />
            <Link to="/upload" className="btn-primary text-xs py-2 px-3.5">
              <Upload className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Analyze Resume</span>
            </Link>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-8 max-w-7xl w-full mx-auto overflow-x-hidden">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
