import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import { Eye, EyeOff, Lock, Mail, GraduationCap, ShieldCheck } from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { extractErrorMessage } from "../../services/api";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export default function LoginPage() {
  const { login, logout } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [rememberMe, setRememberMe] = useState(true);
  const [showPassword, setShowPassword] = useState(false);
  const [loginType, setLoginType] = useState("student");
  const [formError, setFormError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setFormError("");

    const trimmedEmail = email.trim();
    if (!EMAIL_RE.test(trimmedEmail)) {
      const msg = "Please enter a valid email address.";
      setFormError(msg);
      toast.error(msg);
      return;
    }
    if (!password) {
      const msg = "Please enter your password.";
      setFormError(msg);
      toast.error(msg);
      return;
    }

    setSubmitting(true);
    try {
      const user = await login(trimmedEmail, password);
      const allowed = loginType === "student"
        ? user.role === "student"
        : user.role === "admin" || user.role === "faculty";

      if (!allowed) {
        await logout();
        const msg = loginType === "student"
          ? "This account is not registered as a student. Choose Admin Login if you are staff."
          : "This account does not have admin or faculty access. Choose Student Login.";
        setFormError(msg);
        toast.error(msg);
        return;
      }

      toast.success(`Welcome back, ${user.full_name}!`);
      if (user.role === "admin") navigate("/admin");
      else if (user.role === "faculty") navigate("/faculty");
      else navigate("/student");
    } catch (err) {
      const msg = extractErrorMessage(err, "Invalid email or password.");
      setFormError(msg);
      toast.error(msg);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#f5f3ff] via-[#faf9ff] to-[#ede9fe] px-4 py-8 dark:from-[#070b19] dark:via-[#0b1024] dark:to-[#111633]">
      <div className="mx-auto w-full max-w-3xl space-y-8">
        <section className="rounded-3xl border border-violet-100 bg-white p-6 shadow-2xl shadow-violet-950/10 sm:p-8 dark:border-slate-800 dark:bg-[#0c1326]">
          <div className="text-center">
            <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-600 to-purple-600 text-white shadow-lg shadow-violet-500/25">
              <GraduationCap className="h-7 w-7" />
            </div>
            <h1 className="mt-4 text-2xl font-extrabold tracking-tight text-[#1e1b4b] dark:text-white sm:text-3xl">
              Sign in to SSDP
            </h1>
            <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
              Access your learning and administration workspace
            </p>
          </div>

          <div className="mt-6 grid grid-cols-2 gap-2 rounded-2xl bg-violet-50 p-1.5 dark:bg-[#070b19]">
            <button
              type="button"
              onClick={() => { setLoginType("student"); setFormError(""); }}
              aria-pressed={loginType === "student"}
              className={`flex items-center justify-center gap-2 rounded-xl px-3 py-3 text-sm font-semibold transition ${
                loginType === "student"
                  ? "bg-white text-violet-700 shadow-sm dark:bg-[#20294a] dark:text-violet-200"
                  : "text-slate-600 hover:text-violet-700 dark:text-slate-400 dark:hover:text-white"
              }`}
            >
              <GraduationCap className="h-4 w-4" /> Student Login
            </button>
            <button
              type="button"
              onClick={() => { setLoginType("admin"); setFormError(""); }}
              aria-pressed={loginType === "admin"}
              className={`flex items-center justify-center gap-2 rounded-xl px-3 py-3 text-sm font-semibold transition ${
                loginType === "admin"
                  ? "bg-white text-violet-700 shadow-sm dark:bg-[#20294a] dark:text-violet-200"
                  : "text-slate-600 hover:text-violet-700 dark:text-slate-400 dark:hover:text-white"
              }`}
            >
              <ShieldCheck className="h-4 w-4" /> Admin Login
            </button>
          </div>

          <form onSubmit={handleSubmit} noValidate className="mt-6 space-y-4">
            {formError && (
              <div role="alert" className="rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs font-medium text-rose-700 dark:border-rose-500/40 dark:bg-rose-500/10 dark:text-rose-300">
                {formError}
              </div>
            )}

            <div className="relative">
              <Mail className="pointer-events-none absolute left-3.5 top-3.5 h-4 w-4 text-violet-700/70 dark:text-slate-400" />
              <input
                id="login-email"
                type="email"
                required
                autoComplete="email"
                value={email}
                onChange={(e) => { setEmail(e.target.value); if (formError) setFormError(""); }}
                placeholder="Email Address"
                className="w-full rounded-xl border border-violet-200/90 bg-white py-3 pl-10 pr-3 text-sm text-slate-900 placeholder-slate-400 transition focus:border-violet-600 focus:outline-none focus:ring-2 focus:ring-violet-500/20 dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
              />
            </div>

            <div className="relative">
              <Lock className="pointer-events-none absolute left-3.5 top-3.5 h-4 w-4 text-violet-700/70 dark:text-slate-400" />
              <input
                id="login-password"
                type={showPassword ? "text" : "password"}
                required
                autoComplete="current-password"
                value={password}
                onChange={(e) => { setPassword(e.target.value); if (formError) setFormError(""); }}
                placeholder="Password"
                className="w-full rounded-xl border border-violet-200/90 bg-white py-3 pl-10 pr-10 text-sm text-slate-900 placeholder-slate-400 transition focus:border-violet-600 focus:outline-none focus:ring-2 focus:ring-violet-500/20 dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
              />
              <button
                type="button"
                onClick={() => setShowPassword((prev) => !prev)}
                aria-label={showPassword ? "Hide password" : "Show password"}
                className="absolute right-2.5 top-2.5 rounded-lg p-1 text-slate-500 hover:bg-violet-50 hover:text-violet-700 dark:text-slate-400 dark:hover:bg-slate-800"
              >
                {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>

            <div className="flex items-center justify-between text-xs">
              <label className="flex cursor-pointer items-center gap-2 text-slate-600 dark:text-slate-300">
                <input
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(e) => setRememberMe(e.target.checked)}
                  className="h-4 w-4 rounded border-violet-300 text-violet-600 accent-violet-600"
                />
                <span>Remember Me</span>
              </label>
              <Link to="/forgot-password" className="font-medium text-violet-600 hover:text-violet-500 dark:text-violet-400">
                Forgot Password?
              </Link>
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="w-full rounded-xl bg-gradient-to-r from-violet-600 to-purple-600 py-3 text-sm font-semibold text-white shadow-lg shadow-violet-600/25 transition hover:from-violet-500 hover:to-purple-500 disabled:opacity-60"
            >
              {submitting ? "Signing in..." : `Sign in as ${loginType === "student" ? "Student" : "Admin"}`}
            </button>
          </form>
        </section>

        <p className="pb-2 text-center text-sm text-slate-600 dark:text-slate-400">
          New student?{" "}
          <Link to="/register" className="font-semibold text-violet-600 hover:text-violet-500 dark:text-violet-400">
            Register here
          </Link>
          <span className="mx-2 text-slate-400">·</span>
          Admin accounts are created by the platform administrator.
        </p>
      </div>
    </div>
  );
}
