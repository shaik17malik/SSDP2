import { useEffect, useRef, useState } from "react";
import { Link, NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import {
  BarChart3,
  Bell,
  BookOpen,
  ChevronLeft,
  ChevronRight,
  ClipboardCheck,
  Database,
  FileText,
  GraduationCap,
  KeyRound,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  Search,
  Settings,
  ShieldAlert,
  Sparkles,
  Sun,
  TrendingUp,
  User,
  UserCheck,
  Users,
  X,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import api from "../services/api";

const NAV_BY_ROLE = {
  student: [
    { to: "/student", label: "Dashboard", icon: LayoutDashboard, end: true },
    { to: "/student/modules", label: "Soft Skills Modules", icon: BookOpen },
    { to: "/student/assessments", label: "Weekly Assessments", icon: ClipboardCheck },
    { to: "/student/ai-lab", label: "AI Skills Lab", icon: Sparkles },
    { to: "/student/progress", label: "My Progress", icon: TrendingUp },
    { to: "/student/profile", label: "My Profile", icon: User },
    { to: "/student/settings", label: "Settings", icon: Settings },
  ],
  faculty: [
    { to: "/faculty", label: "Faculty Dashboard", icon: LayoutDashboard, end: true },
    { to: "/faculty/students", label: "Assigned Students", icon: Users },
    { to: "/faculty/submissions", label: "Homework Review", icon: FileText },
    { to: "/faculty/modules", label: "Modules & Homework", icon: BookOpen },
    { to: "/faculty/assessments", label: "Question Bank & Tests", icon: Database },
    { to: "/faculty/reports", label: "Cohort Reports", icon: BarChart3 },
  ],
  admin: [
    { to: "/admin", label: "Admin Overview", icon: LayoutDashboard, end: true },
    { to: "/admin/users", label: "User Directory", icon: Users },
    { to: "/admin/assignments", label: "Faculty Assignments", icon: UserCheck },
    { to: "/admin/audit-logs", label: "Audit Logs", icon: ShieldAlert },
    { to: "/faculty/modules", label: "Sections & Modules", icon: BookOpen },
    { to: "/faculty/assessments", label: "Question Bank & Tests", icon: Database },
    { to: "/admin/settings", label: "Settings", icon: Settings },
  ],
};

export default function DashboardLayout() {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  const location = useLocation();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const profileRef = useRef(null);

  const navItems = NAV_BY_ROLE[user?.role] || NAV_BY_ROLE.student;

  const fetchNotifications = async () => {
    try {
      const res = await api.get("/notifications");
      setNotifications(res.data.data.notifications || []);
      setUnreadCount(res.data.data.unread_count || 0);
    } catch {
      // ignore polling error
    }
  };

  useEffect(() => {
    fetchNotifications();
    const timer = setInterval(fetchNotifications, 30000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    setMobileOpen(false);
    setNotifOpen(false);
    setProfileOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    const onOutside = (e) => {
      if (profileRef.current && !profileRef.current.contains(e.target)) {
        setProfileOpen(false);
      }
    };
    document.addEventListener("mousedown", onOutside);
    return () => document.removeEventListener("mousedown", onOutside);
  }, []);

  const markRead = async (id) => {
    try {
      await api.patch(`/notifications/${id}/read`);
      fetchNotifications();
    } catch {
      // ignore
    }
  };

  const markAllRead = async () => {
    try {
      await api.post("/notifications/read-all");
      fetchNotifications();
    } catch {
      // ignore
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  const handleGlobalSearch = (e) => {
    e.preventDefault();
    if (!searchTerm.trim()) return;
    if (user?.role === "student") {
      navigate(`/student/modules?search=${encodeURIComponent(searchTerm.trim())}`);
    } else {
      navigate(`/faculty/modules`);
    }
  };

  const activeNav = navItems.find((n) =>
    n.end ? location.pathname === n.to : location.pathname.startsWith(n.to)
  );

  const initials = (user?.full_name || "S")
    .split(" ")
    .map((p) => p[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();

  const SidebarContent = () => (
    <div className="flex h-full flex-col justify-between bg-gradient-to-b from-[#2e1065] via-[#3b1c8c] to-[#4c1d95] text-white dark:from-[#0c1326] dark:via-[#0c1326] dark:to-[#0c1326]">
      <div>
        <div className="flex h-16 items-center justify-between border-b border-white/10 px-4 dark:border-slate-800/80">
          <Link to="/" className="flex items-center gap-2.5 overflow-hidden">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-white/15 text-white shadow-inner backdrop-blur-sm dark:bg-gradient-to-br dark:from-violet-500 dark:to-purple-600">
              <GraduationCap className="h-5 w-5" />
            </div>
            {!collapsed && (
              <div className="truncate">
                <p className="text-sm font-bold tracking-tight text-white">SSDP</p>
                <p className="text-[10px] text-violet-200/80 dark:text-slate-400">
                  Student Skill Development Platform
                </p>
              </div>
            )}
          </Link>
          <button
            onClick={() => setCollapsed((c) => !c)}
            className="hidden rounded-lg p-1.5 text-violet-200 hover:bg-white/10 hover:text-white lg:block"
            title="Toggle sidebar"
          >
            {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
          </button>
        </div>

        <nav className="mt-4 space-y-1 px-3">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium transition-all ${
                    isActive
                      ? "bg-gradient-to-r from-violet-500 to-purple-500 text-white shadow-md shadow-purple-950/30 dark:bg-indigo-600/20 dark:from-indigo-600/20 dark:to-purple-600/20 dark:text-indigo-200 dark:border dark:border-indigo-500/30"
                      : "text-violet-100/80 hover:bg-white/10 hover:text-white dark:text-slate-400 dark:hover:bg-slate-800/60"
                  }`
                }
              >
                <Icon className="h-4 w-4 shrink-0" />
                {!collapsed && <span className="truncate">{item.label}</span>}
              </NavLink>
            );
          })}
        </nav>
      </div>

      <div className="border-t border-white/10 p-3 dark:border-slate-800/80">
        {!collapsed && (
          <div className="mb-3 rounded-xl bg-white/10 p-3 backdrop-blur-sm dark:bg-[#121b36]/80">
            <p className="truncate text-sm font-semibold text-white">{user?.full_name}</p>
            <p className="truncate text-xs text-violet-200/80 dark:text-slate-400">{user?.email}</p>
            <div className="mt-2 flex items-center">
              <span className="rounded-full bg-white/15 px-2.5 py-0.5 text-[11px] font-medium uppercase text-violet-100 dark:bg-indigo-500/20 dark:text-indigo-300">
                {user?.role}
              </span>
            </div>
          </div>
        )}
        <button
          onClick={handleLogout}
          className="flex w-full items-center justify-center gap-2 rounded-xl border border-white/15 bg-white/10 px-3 py-2 text-sm font-medium text-white transition hover:bg-rose-500/80 hover:border-rose-400/50 dark:border-slate-800 dark:bg-slate-900/60 dark:text-slate-300"
        >
          <LogOut className="h-4 w-4 shrink-0" />
          {!collapsed && <span>Logout</span>}
        </button>
      </div>
    </div>
  );

  return (
    <div className="flex min-h-screen bg-[#f6f5fb] text-slate-900 dark:bg-[#070b19] dark:text-slate-100">
      <aside className={`hidden transition-all duration-200 lg:block ${collapsed ? "w-20" : "w-64"}`}>
        <div className="sticky top-0 h-screen">
          <SidebarContent />
        </div>
      </aside>

      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="fixed inset-0 bg-black/50 backdrop-blur-sm" onClick={() => setMobileOpen(false)} />
          <aside className="relative z-10 w-64">
            <button
              onClick={() => setMobileOpen(false)}
              className="absolute right-3 top-4 z-20 rounded-lg p-1 text-violet-200 hover:text-white"
            >
              <X className="h-5 w-5" />
            </button>
            <SidebarContent />
          </aside>
        </div>
      )}

      <div className="flex flex-1 flex-col min-w-0">
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-4 border-b border-slate-200/80 bg-white/90 px-4 backdrop-blur-md dark:border-slate-800/80 dark:bg-[#0c1326]/90 sm:px-6">
          <div className="flex items-center gap-3 min-w-0">
            <button
              onClick={() => setMobileOpen(true)}
              className="rounded-lg p-2 text-slate-600 hover:bg-violet-50 dark:text-slate-300 dark:hover:bg-slate-800 lg:hidden"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="truncate">
              <p className="text-[10px] font-semibold uppercase tracking-wider text-violet-600 dark:text-indigo-400">
                Workspace
              </p>
              <h1 className="truncate text-sm font-bold text-slate-900 dark:text-white sm:text-base">
                {activeNav?.label || "Overview"}
              </h1>
            </div>
          </div>

          {/* Global Search Bar */}
          <form onSubmit={handleGlobalSearch} className="hidden max-w-sm flex-1 md:block">
            <div className="relative">
              <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Search topics, modules..."
                className="w-full rounded-xl border border-slate-200 bg-slate-50 py-2 pl-9 pr-3 text-xs text-slate-900 placeholder-slate-400 focus:border-violet-500 focus:bg-white focus:outline-none dark:border-slate-700/80 dark:bg-[#070b19] dark:text-white"
              />
            </div>
          </form>

          <div className="relative flex items-center gap-2">
            {/* Dark / Light Theme Toggle */}
            <button
              type="button"
              onClick={toggleTheme}
              aria-label={theme === "dark" ? "Switch to light mode" : "Switch to dark mode"}
              title={theme === "dark" ? "Switch to Light Theme" : "Switch to Dark Theme"}
              className="rounded-xl border border-slate-200 bg-white p-2 text-slate-600 transition hover:border-violet-300 hover:bg-violet-50 hover:text-violet-700 dark:border-slate-800 dark:bg-[#121b36] dark:text-slate-300 dark:hover:border-indigo-500/40 dark:hover:text-white"
            >
              {theme === "dark" ? <Sun className="h-4 w-4 text-amber-400" /> : <Moon className="h-4 w-4 text-violet-600" />}
            </button>

            {/* Notifications */}
            <div className="relative">
              <button
                onClick={() => {
                  setNotifOpen((o) => !o);
                  setProfileOpen(false);
                }}
                className="relative rounded-xl border border-slate-200 bg-white p-2 text-slate-600 transition hover:border-violet-300 hover:bg-violet-50 hover:text-violet-700 dark:border-slate-800 dark:bg-[#121b36] dark:text-slate-300 dark:hover:border-indigo-500/40 dark:hover:text-white"
                title="Notifications"
              >
                <Bell className="h-4 w-4" />
                {unreadCount > 0 && (
                  <span className="absolute -right-1 -top-1 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-rose-500 px-1 text-[10px] font-bold text-white">
                    {unreadCount}
                  </span>
                )}
              </button>

              {notifOpen && (
                <div className="absolute right-0 top-12 z-50 w-80 rounded-2xl border border-slate-200 bg-white p-4 shadow-2xl dark:border-slate-700/80 dark:bg-[#0c1326]">
                  <div className="flex items-center justify-between border-b border-slate-200 pb-2.5 dark:border-slate-800">
                    <span className="text-sm font-semibold text-slate-900 dark:text-white">Notifications</span>
                    <button
                      onClick={markAllRead}
                      className="text-xs font-medium text-violet-600 hover:text-violet-500 dark:text-indigo-400"
                    >
                      Mark all read
                    </button>
                  </div>
                  <div className="mt-2 max-h-64 space-y-2 overflow-y-auto">
                    {notifications.length === 0 ? (
                      <p className="py-6 text-center text-xs text-slate-400">No notifications yet.</p>
                    ) : (
                      notifications.map((n) => (
                        <button
                          key={n.id}
                          onClick={() => {
                            markRead(n.id);
                            if (n.link) navigate(n.link);
                          }}
                          className={`w-full rounded-xl border p-2.5 text-left transition ${
                            n.is_read
                              ? "border-slate-200 bg-slate-50 text-slate-500 dark:border-slate-800/60 dark:bg-slate-900/30 dark:text-slate-400"
                              : "border-violet-200 bg-violet-50/80 text-slate-900 dark:border-indigo-500/30 dark:bg-indigo-500/10 dark:text-slate-100"
                          }`}
                        >
                          <p className="text-xs font-semibold">{n.title}</p>
                          <p className="mt-0.5 text-xs opacity-80">{n.message}</p>
                        </button>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* Candidate Profile Dropdown beside Notification Icon */}
            <div ref={profileRef} className="relative">
              <button
                type="button"
                onClick={() => {
                  setProfileOpen((o) => !o);
                  setNotifOpen(false);
                }}
                aria-label="Open profile menu"
                className="flex items-center gap-2 rounded-full border border-violet-200 bg-violet-50/80 p-1 pr-2.5 text-xs font-semibold text-slate-800 transition hover:border-violet-400 dark:border-slate-700 dark:bg-[#121b36] dark:text-white"
              >
                {user?.avatar_url ? (
                  <img src={user.avatar_url} alt={user.full_name} className="h-7 w-7 rounded-full object-cover" />
                ) : (
                  <span className="flex h-7 w-7 items-center justify-center rounded-full bg-gradient-to-br from-violet-600 to-purple-600 text-xs font-bold text-white">
                    {initials}
                  </span>
                )}
                <span className="hidden max-w-[100px] truncate sm:inline">{user?.full_name?.split(" ")[0]}</span>
              </button>

              {profileOpen && (
                <div className="absolute right-0 top-12 z-50 w-56 rounded-2xl border border-slate-200 bg-white p-2 shadow-2xl dark:border-slate-700/80 dark:bg-[#0c1326]">
                  <div className="border-b border-slate-200 px-3 py-2 dark:border-slate-800">
                    <p className="truncate text-xs font-bold text-slate-900 dark:text-white">{user?.full_name}</p>
                    <p className="truncate text-[11px] text-slate-500 dark:text-slate-400">{user?.email}</p>
                  </div>
                  {user?.role === "student" && (
                    <div className="py-1 space-y-0.5 text-xs">
                      <Link to="/student/profile" className="flex items-center gap-2 rounded-lg px-3 py-2 text-slate-700 hover:bg-violet-50 dark:text-slate-200 dark:hover:bg-slate-800">
                        <User className="h-3.5 w-3.5" /> My Profile
                      </Link>
                      <Link to="/student/settings" className="flex items-center gap-2 rounded-lg px-3 py-2 text-slate-700 hover:bg-violet-50 dark:text-slate-200 dark:hover:bg-slate-800">
                        <Settings className="h-3.5 w-3.5" /> Settings
                      </Link>
                      <Link to="/student/profile?password=1" className="flex items-center gap-2 rounded-lg px-3 py-2 text-slate-700 hover:bg-violet-50 dark:text-slate-200 dark:hover:bg-slate-800">
                        <KeyRound className="h-3.5 w-3.5" /> Change Password
                      </Link>
                    </div>
                  )}
                  <div className="border-t border-slate-200 pt-1 dark:border-slate-800">
                    <button
                      onClick={handleLogout}
                      className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-xs font-medium text-rose-600 hover:bg-rose-50 dark:text-rose-400 dark:hover:bg-rose-500/10"
                    >
                      <LogOut className="h-3.5 w-3.5" /> Logout
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
