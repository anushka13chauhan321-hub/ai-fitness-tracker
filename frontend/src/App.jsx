import { Navigate, Route, Routes } from "react-router-dom";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import WorkoutTracker from "./pages/WorkoutTracker";
import DietTracker from "./pages/DietTracker";
import WaterTracker from "./pages/WaterTracker";
import WeightTracker from "./pages/WeightTracker";
import GoalTracker from "./pages/GoalTracker";
import Analytics from "./pages/Analytics";
import BMICalculator from "./pages/BMICalculator";
import AIAssistant from "./pages/AIAssistant";
import Reports from "./pages/Reports";
import Reminders from "./pages/Reminders";
import Profile from "./pages/Profile";
import Admin from "./pages/Admin";
import NotFound from "./pages/NotFound";
import Layout from "./components/Layout";
import ProtectedRoute from "./components/ProtectedRoute";

export default function App() {
  return (
    <Routes>
      {/* Public routes */}
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      {/* Protected routes wrapped in the app layout */}
      <Route
        element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }
      >
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/workouts" element={<WorkoutTracker />} />
        <Route path="/diet" element={<DietTracker />} />
        <Route path="/water" element={<WaterTracker />} />
        <Route path="/weight" element={<WeightTracker />} />
        <Route path="/goals" element={<GoalTracker />} />
        <Route path="/analytics" element={<Analytics />} />
        <Route path="/bmi" element={<BMICalculator />} />
        <Route path="/ai" element={<AIAssistant />} />
        <Route path="/reports" element={<Reports />} />
        <Route path="/reminders" element={<Reminders />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/admin" element={<Admin />} />
        <Route path="*" element={<NotFound />} />
      </Route>

      {/* Defaults */}
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}
