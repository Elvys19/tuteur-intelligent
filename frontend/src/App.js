import React, { useEffect } from 'react';
import './App.css';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import LevelsPage from './pages/LevelsPage';
import SubjectsPage from './pages/SubjectsPage';
import LessonsPage from './pages/LessonsPage';
import LessonDetailPage from './pages/LessonDetailPage';
import ExercisesPage from './pages/ExercisesPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import Layout from './components/Layout';
import ProtectedRoute from './components/ProtectedRoute';
import AdminRoute from './components/AdminRoute';
import AdminLayout from './components/AdminLayout';
import SubmitDemoPage from './pages/SubmitDemoPage';
import ProgressPage from './pages/ProgressPage';
import RevisionPage from './pages/RevisionPage';
import DashboardPage from './pages/DashboardPage';
import HomeLandingPage from './pages/HomeLandingPage';
import BadgesPage from './pages/BadgesPage';
import SettingsPage from './pages/SettingsPage';
import AdminDashboardPage from './pages/AdminDashboardPage';
import AdminExercisesPage from './pages/AdminExercisesPage';
import AdminGenerateExercisesPage from './pages/AdminGenerateExercisesPage';
import AdminLevelsPage from './pages/AdminLevelsPage';
import AdminSubjectsPage from './pages/AdminSubjectsPage';
import AdminLessonsPage from './pages/AdminLessonsPage';
import AdminUsersPage from './pages/AdminUsersPage';
import AdminAnalyticsPage from './pages/admin/AdminAnalyticsPage';
import AdminClassesPage from './pages/admin/AdminClassesPage';
import AdminAIExercisesPage from './pages/admin/AdminAIExercisesPage';
import AdminCoursesPage from './pages/admin/AdminCoursesPage';
import AdminCourseFormPage from './pages/admin/AdminCourseFormPage';
import StudentMyClassPage from './pages/StudentMyClassPage';
import AdaptivePracticePage from './pages/AdaptivePracticePage';
import StudentDashboardPage from './pages/StudentDashboardPage';
import UserProfilePage from './pages/UserProfilePage';
import AccessDeniedPage from './pages/AccessDeniedPage';
import AIChatPage from './pages/AIChatPage';
import { AuthProvider } from './context/AuthContext';
import { startSyncEngine } from './utils/syncEngine';

function App() {
  useEffect(() => {
    startSyncEngine();
  }, []);

  return (
    <BrowserRouter>
      <AuthProvider>
        <div className="App">
            <Routes>
              <Route path="/" element={<HomeLandingPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />

              <Route
                path="/app"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <DashboardPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />

              <Route
                path="/profile"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <UserProfilePage />
                    </Layout>
                  </ProtectedRoute>
                }
              />
              <Route
                path="/me/dashboard"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <StudentDashboardPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />

              <Route
                path="/levels"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <LevelsPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />

              <Route
                path="/subjects/:levelId"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <SubjectsPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />

              <Route
                path="/lessons/:subjectId"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <LessonsPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />

              <Route
                path="/lesson/:lessonId"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <LessonDetailPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />
              <Route
                path="/ai/chat/:lessonId"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <AIChatPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />
              <Route
                path="/chat"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <AIChatPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />

              <Route
                path="/exercises/:lessonId"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <ExercisesPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />

              <Route
                path="/demo/submit"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <SubmitDemoPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />

              <Route
                path="/progress"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <ProgressPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />
              <Route
                path="/adaptive"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <AdaptivePracticePage />
                    </Layout>
                  </ProtectedRoute>
                }
              />
              <Route
                path="/revision"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <RevisionPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />
              <Route
                path="/me/classes"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <StudentMyClassPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />
              <Route
                path="/badges"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <BadgesPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />
              <Route
                path="/settings"
                element={
                  <ProtectedRoute>
                    <Layout>
                      <SettingsPage />
                    </Layout>
                  </ProtectedRoute>
                }
              />
              <Route
                path="/admin"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminDashboardPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route path="/admin/dashboard" element={<Navigate to="/admin" replace />} />
              <Route
                path="/admin/cours"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminCoursesPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/cours/new"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminCourseFormPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/cours/:id/edit"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminCourseFormPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/exercices"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminExercisesPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/lecons"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminLessonsPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/matieres"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminSubjectsPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/niveaux"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminLevelsPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/exercises"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminExercisesPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/lessons"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminLessonsPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/courses"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminCoursesPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/ai-generate"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminGenerateExercisesPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/ai-exercises"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminAIExercisesPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/analytics"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminAnalyticsPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/classes"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminClassesPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/admin/users"
                element={
                  <AdminRoute>
                    <Layout>
                      <AdminLayout>
                        <AdminUsersPage />
                      </AdminLayout>
                    </Layout>
                  </AdminRoute>
                }
              />
              <Route
                path="/access-denied"
                element={
                  <Layout>
                    <AccessDeniedPage />
                  </Layout>
                }
              />
              <Route
                path="*"
                element={
                  <Navigate to="/app" replace />
                }
              />
            </Routes>
        </div>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
