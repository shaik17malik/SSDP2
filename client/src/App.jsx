import { BrowserRouter, Route, Routes } from "react-router-dom";
import { Toaster } from "react-hot-toast";
import ErrorBoundary from "./components/ErrorBoundary";
import { ProtectedRoute, RoleRoute } from "./components/RouteGuards";
import { AuthProvider } from "./context/AuthContext";
import { ThemeProvider } from "./context/ThemeContext";
import DashboardLayout from "./layouts/DashboardLayout";
import ForgotPasswordPage from "./pages/auth/ForgotPasswordPage";
import LandingPage from "./pages/auth/LandingPage";
import LoginPage from "./pages/auth/LoginPage";
import RegisterPage from "./pages/auth/RegisterPage";
import ResetPasswordPage from "./pages/auth/ResetPasswordPage";
import AISkillsLabPage from "./pages/student/AISkillsLabPage";
import AssessmentsPage from "./pages/student/AssessmentsPage";
import FileViewerPage from "./pages/student/FileViewerPage";
import ModuleDetailPage from "./pages/student/ModuleDetailPage";
import ModulesPage from "./pages/student/ModulesPage";
import ProgressPage from "./pages/student/ProgressPage";
import SettingsPageStudent from "./pages/student/SettingsPage";
import StudentDashboard from "./pages/student/StudentDashboard";
import StudentProfilePage from "./pages/student/StudentProfilePage";
import AssignedStudentsPage from "./pages/faculty/AssignedStudentsPage";
import FacultyDashboard from "./pages/faculty/FacultyDashboard";
import FacultyReportsPage from "./pages/faculty/FacultyReportsPage";
import ModuleManagePage from "./pages/faculty/ModuleManagePage";
import QuestionBankManagePage from "./pages/faculty/QuestionBankManagePage";
import SubmissionsReviewPage from "./pages/faculty/SubmissionsReviewPage";
import AdminDashboard from "./pages/admin/AdminDashboard";
import AdminSettingsPage from "./pages/admin/AdminSettingsPage";
import AuditLogsPage from "./pages/admin/AuditLogsPage";
import FacultyAssignmentsPage from "./pages/admin/FacultyAssignmentsPage";
import UserDirectoryPage from "./pages/admin/UserDirectoryPage";
import NotFoundPage from "./pages/NotFoundPage";

export default function App() {
  return (
    <ErrorBoundary>
      <ThemeProvider>
        <AuthProvider>
          <BrowserRouter>
            <Toaster
              position="top-right"
              toastOptions={{
                className: "!bg-white !text-slate-900 !border !border-violet-200 dark:!bg-[#0c1326] dark:!text-slate-100 dark:!border-slate-700",
              }}
            />
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />
            <Route path="/reset-password" element={<ResetPasswordPage />} />

            <Route element={<ProtectedRoute />}>
              <Route element={<DashboardLayout />}>
                <Route element={<RoleRoute allowedRoles={["student"]} />}>
                  <Route path="/student" element={<StudentDashboard />} />
                  <Route path="/student/modules" element={<ModulesPage />} />
                  <Route path="/student/modules/:id" element={<ModuleDetailPage />} />
                  <Route path="/student/assessments" element={<AssessmentsPage />} />
                  <Route path="/student/ai-lab" element={<AISkillsLabPage />} />
                  <Route path="/student/progress" element={<ProgressPage />} />
                  <Route path="/student/profile" element={<StudentProfilePage />} />
                  <Route path="/student/settings" element={<SettingsPageStudent />} />
                  <Route path="/student/viewer" element={<FileViewerPage />} />
                </Route>

                <Route element={<RoleRoute allowedRoles={["faculty", "admin"]} />}>
                  <Route path="/faculty" element={<FacultyDashboard />} />
                  <Route path="/faculty/students" element={<AssignedStudentsPage />} />
                  <Route path="/faculty/submissions" element={<SubmissionsReviewPage />} />
                  <Route path="/faculty/modules" element={<ModuleManagePage />} />
                  <Route path="/faculty/assessments" element={<QuestionBankManagePage />} />
                  <Route path="/faculty/reports" element={<FacultyReportsPage />} />
                </Route>

                <Route element={<RoleRoute allowedRoles={["admin"]} />}>
                  <Route path="/admin" element={<AdminDashboard />} />
                  <Route path="/admin/users" element={<UserDirectoryPage />} />
                  <Route path="/admin/assignments" element={<FacultyAssignmentsPage />} />
                  <Route path="/admin/audit-logs" element={<AuditLogsPage />} />
                  <Route path="/admin/settings" element={<AdminSettingsPage />} />
                </Route>
              </Route>
            </Route>

            <Route path="*" element={<NotFoundPage />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
      </ThemeProvider>
    </ErrorBoundary>
  );
}
