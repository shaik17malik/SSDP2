import { useState } from "react";
import { Link } from "react-router-dom";
import toast from "react-hot-toast";
import { Button, Card } from "../../components/ui";
import api, { extractErrorMessage } from "../../services/api";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [devToken, setDevToken] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await api.post("/auth/forgot-password", { email });
      toast.success(res.data.data.message);
      if (res.data.data.dev_reset_token) {
        setDevToken(res.data.data.dev_reset_token);
      }
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#070b19] p-4">
      <Card className="w-full max-w-md p-6 sm:p-8">
        <h1 className="text-xl font-bold text-white">Reset Password</h1>
        <p className="mt-1 text-sm text-slate-400">
          Enter your registered email to generate a reset token.
        </p>
        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="student@college.edu"
            className="w-full rounded-xl border border-slate-700/80 bg-[#070b19] px-3 py-2.5 text-sm text-white focus:border-indigo-500 focus:outline-none"
          />
          <Button type="submit" loading={loading} className="w-full">
            Request Reset Link
          </Button>
        </form>
        {devToken && (
          <div className="mt-4 rounded-xl border border-indigo-500/30 bg-indigo-500/10 p-3 text-xs text-indigo-200">
            <p className="font-semibold">Development Reset Token:</p>
            <p className="mt-1 break-all font-mono">{devToken}</p>
            <Link to={`/reset-password?token=${encodeURIComponent(devToken)}`} className="mt-2 inline-block underline">
              Continue to Reset Password →
            </Link>
          </div>
        )}
        <p className="mt-5 text-center text-xs text-slate-400">
          <Link to="/login" className="text-indigo-400 hover:text-indigo-300">
            Back to Sign In
          </Link>
        </p>
      </Card>
    </div>
  );
}
