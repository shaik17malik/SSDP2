import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import { Eye, EyeOff, Lock, Mail } from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { extractErrorMessage } from "../../services/api";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [rememberMe, setRememberMe] = useState(true);
  const [showPassword, setShowPassword] = useState(false);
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

  const fillDemo = (demoEmail, demoPass) => {
    setFormError("");
    setEmail(demoEmail);
    setPassword(demoPass);
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-[#f5f3ff] via-[#faf9ff] to-[#ede9fe] dark:from-[#070b19] dark:via-[#0b1024] dark:to-[#111633] px-4 py-8">
      <div className="w-full max-w-[410px] rounded-3xl border border-violet-100 bg-white p-8 shadow-2xl shadow-violet-950/10 dark:border-slate-800 dark:bg-[#0c1326]">
        <div className="text-center">
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-violet-100 text-violet-600 dark:bg-violet-500/20 dark:text-violet-300">
            <Lock className="h-6 w-6" />
          </div>
          <h1 className="mt-4 text-2xl font-extrabold tracking-tight text-[#1e1b4b] dark:text-white">
            Welcome Back!
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Sign in to continue your journey
          </p>
        </div>

        <form onSubmit={handleSubmit} noValidate className="mt-6 space-y-4">
          {formError && (
            <div
              role="alert"
              className="rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs font-medium text-rose-700 dark:border-rose-500/40 dark:bg-rose-500/10 dark:text-rose-300"
            >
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
              onChange={(e) => {
                setEmail(e.target.value);
                if (formError) setFormError("");
              }}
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
              onChange={(e) => {
                setPassword(e.target.value);
                if (formError) setFormError("");
              }}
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
            {submitting ? "Signing in..." : "Login"}
          </button>
        </form>

        <div className="my-5 flex items-center gap-3">
          <div className="h-px flex-1 bg-violet-100 dark:bg-slate-800" />
          <span className="text-xs text-slate-400">or</span>
          <div className="h-px flex-1 bg-violet-100 dark:bg-slate-800" />
        </div>

        <button
          type="button"
          onClick={() => {
            fillDemo("student@college.edu", "Password123!");
            toast.success("Filled Student demo credentials — click Login to continue.");
          }}
          className="flex w-full items-center justify-center gap-2.5 rounded-xl border border-violet-200 bg-white py-2.5 text-sm font-medium text-slate-700 transition hover:bg-violet-50/70 dark:border-slate-700 dark:bg-[#070b19] dark:text-slate-200 dark:hover:bg-slate-800"
        >
          <svg className="h-4 w-4" viewBox="0 0 24 24" aria-hidden="true">
            <path fill="#EA4335" d="M12 10.2v3.9h5.5c-.2 1.3-1.5 3.9-5.5 3.9-3.3 0-6-2.7-6-6s2.7-6 6-6c1.9 0 3.1.8 3.8 1.5l2.6-2.5C16.8 3.5 14.6 2.5 12 2.5 6.8 2.5 2.5 6.8 2.5 12s4.3 9.5 9.5 9.5c5.5 0 9.1-3.8 9.1-9.2 0-.6-.1-1.1-.2-1.6H12z" />
          </svg>
          Continue with Google
        </button>

        <div className="mt-4 flex items-center justify-center gap-2">
          <button
            type="button"
            onClick={() => fillDemo("student@college.edu", "Password123!")}
            className="rounded-lg border border-violet-200/80 bg-violet-50/70 px-3 py-1 text-[11px] font-medium text-violet-700 hover:bg-violet-100 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300"
          >
            Student Demo
          </button>
          <button
            type="button"
            onClick={() => fillDemo("admin@ssp.edu", "AdminPass123!")}
            className="rounded-lg border border-violet-200/80 bg-violet-50/70 px-3 py-1 text-[11px] font-medium text-violet-700 hover:bg-violet-100 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300"
          >
            Admin Demo
          </button>
        </div>

        <p className="mt-5 text-center text-xs text-slate-500 dark:text-slate-400">
          Don&apos;t have an account?{" "}
          <Link to="/register" className="font-semibold text-violet-600 hover:text-violet-500 dark:text-violet-400">
            Sign Up
          </Link>
        </p>
      </div>
    </div>
  );
}
