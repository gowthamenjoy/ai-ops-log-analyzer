import React from "react";
import "./index.css";
import { BrowserRouter, NavLink, Route, Routes } from "react-router-dom";
import Clusters from "./components/Clusters";
import Logs from "./components/Logs";
import AnomalyBanner from "./components/AnomalyBanner";

function NavItem({ to, children }) {
  return (
    <NavLink
      to={to}
      className={({ isActive }) =>
        "px-3 py-1 rounded hover:bg-gray-100 " + (isActive ? "bg-gray-100 font-semibold" : "")
      }
    >
      {children}
    </NavLink>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-white text-gray-900">
        <nav className="px-6 py-3 border-b flex items-center gap-3">
          <span className="font-bold">AI Ops Log Analyzer</span>
          <span className="opacity-60 ml-2 text-sm">· Live Dashboard</span>
          <div className="ml-auto flex gap-2">
            <NavItem to="/">Dashboard</NavItem>
            <NavItem to="/logs">Logs</NavItem>
          </div>
        </nav>

        {/* Spike banner on all pages */}
        <AnomalyBanner windowMinutes={60} />

        <Routes>
          <Route path="/" element={<Clusters />} />
          <Route path="/logs" element={<Logs />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}
