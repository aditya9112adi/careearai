import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { MotionConfig } from 'framer-motion';
import { AuthProvider } from './context/AuthContext';
import { ToastProvider } from './context/ToastContext';
import { ThemeProvider } from './context/ThemeContext';
import ProtectedRoute from './routes/ProtectedRoute';
import AppLayout from './layouts/AppLayout';

// Public pages
import LandingPage from './pages/public/LandingPage';
import LoginPage from './pages/public/LoginPage';
import RegisterPage from './pages/public/RegisterPage';

// Candidate pages
import DashboardPage from './pages/candidate/DashboardPage';
import UploadResumePage from './pages/candidate/UploadResumePage';
import EvaluationPage from './pages/candidate/EvaluationPage';
import RecommendationsPage from './pages/candidate/RecommendationsPage';
import CareerDetailPage from './pages/candidate/CareerDetailPage';
import SkillGapHubPage from './pages/candidate/SkillGapHubPage';
import RoadmapHubPage from './pages/candidate/RoadmapHubPage';
import RoadmapPage from './pages/candidate/RoadmapPage';
import ProgressPage from './pages/candidate/ProgressPage';
import HistoryPage from './pages/candidate/HistoryPage';
import BenchmarkLabPage from './pages/candidate/BenchmarkLabPage';
import SettingsPage from './pages/candidate/SettingsPage';
import ProfilePage from './pages/candidate/ProfilePage';

// Admin pages
import AdminDashboardPage from './pages/admin/AdminDashboardPage';
import AdminUsersPage from './pages/admin/AdminUsersPage';
import AdminRolesPage from './pages/admin/AdminRolesPage';
import AdminSkillsPage from './pages/admin/AdminSkillsPage';
import AdminResourcesPage from './pages/admin/AdminResourcesPage';
import AdminIndexPage from './pages/admin/AdminIndexPage';

export default function App() {
  return (
    <ThemeProvider>
      <MotionConfig reducedMotion="user">
        <AuthProvider>
          <ToastProvider>
            <BrowserRouter>
              <Routes>
                {/* Public */}
                <Route path="/" element={<LandingPage />} />
                <Route path="/login" element={<LoginPage />} />
                <Route path="/register" element={<RegisterPage />} />

                {/* Candidate */}
                <Route
                  element={
                    <ProtectedRoute>
                      <AppLayout />
                    </ProtectedRoute>
                  }
                >
                  <Route path="/dashboard" element={<DashboardPage />} />
                  <Route path="/profile" element={<ProfilePage />} />
                  <Route path="/upload" element={<UploadResumePage />} />
                  <Route path="/evaluation" element={<EvaluationPage />} />
                  <Route path="/recommendations" element={<RecommendationsPage />} />
                  <Route path="/recommendations/:recId" element={<CareerDetailPage />} />
                  <Route path="/skill-gap" element={<SkillGapHubPage />} />
                  <Route path="/roadmap" element={<RoadmapHubPage />} />
                  <Route path="/roadmap/:recId" element={<RoadmapPage />} />
                  <Route path="/progress" element={<ProgressPage />} />
                  <Route path="/history" element={<HistoryPage />} />
                  <Route path="/benchmarks" element={<BenchmarkLabPage />} />
                  <Route path="/settings" element={<SettingsPage />} />
                </Route>

                {/* Admin */}
                <Route
                  path="/admin"
                  element={
                    <ProtectedRoute requireAdmin>
                      <AppLayout isAdminSection />
                    </ProtectedRoute>
                  }
                >
                  <Route index element={<AdminDashboardPage />} />
                  <Route path="users" element={<AdminUsersPage />} />
                  <Route path="roles" element={<AdminRolesPage />} />
                  <Route path="skills" element={<AdminSkillsPage />} />
                  <Route path="resources" element={<AdminResourcesPage />} />
                  <Route path="index" element={<AdminIndexPage />} />
                </Route>

                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </BrowserRouter>
          </ToastProvider>
        </AuthProvider>
      </MotionConfig>
    </ThemeProvider>
  );
}
