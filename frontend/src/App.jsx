import { useState } from "react";

import Sidebar from "./components/Sidebar";

import Dashboard from "./pages/Dashboard";
import DiscoverJobs from "./pages/DiscoverJobs";
import ResumeIntelligence from "./pages/ResumeIntelligence";
import CareerCopilot from "./pages/CareerCopilot";

function App() {
  const [activePage, setActivePage] =
    useState("dashboard");

  function renderPage() {
    switch (activePage) {
      case "jobs":
        return <DiscoverJobs />;

      case "resume":
        return <ResumeIntelligence />;

      case "copilot":
        return <CareerCopilot />;

      default:
        return <Dashboard />;
    }
  }

  return (
    <div className="app-shell">
      <Sidebar
        activePage={activePage}
        onNavigate={setActivePage}
      />

      <main className="main-content">
        {renderPage()}
      </main>
    </div>
  );
}

export default App;