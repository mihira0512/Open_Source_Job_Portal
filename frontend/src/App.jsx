import { Routes, Route, Navigate } from 'react-router-dom'
import Dashboard3D from './components/Dashboard3D'
import JobList from './pages/JobList'
import JobDetail from './pages/JobDetail'
import ApplicationsPage from './pages/ApplicationsPage'
import ProfilePage from './pages/ProfilePage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import Layout from './components/Layout'
import ProtectedRoute from './components/ProtectedRoute'

function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      
      <Route path="/" element={<Layout />}>
        <Route index element={<Navigate to="/dashboard" replace />} />
        
        <Route 
          path="/dashboard" 
          element={
            <ProtectedRoute>
              <Dashboard3D />
            </ProtectedRoute>
          } 
        />
        
        <Route 
          path="/jobs" 
          element={
            <ProtectedRoute>
              <JobList />
            </ProtectedRoute>
          } 
        />
        
        <Route 
          path="/jobs/:id" 
          element={
            <ProtectedRoute>
              <JobDetail />
            </ProtectedRoute>
          } 
        />
        
        <Route 
          path="/applications" 
          element={
            <ProtectedRoute>
              <ApplicationsPage />
            </ProtectedRoute>
          } 
        />
        
        <Route 
          path="/profile" 
          element={
            <ProtectedRoute>
              <ProfilePage />
            </ProtectedRoute>
          } 
        />
      </Route>
    </Routes>
  )
}

export default App
