import { useEffect, useState } from 'react';
import { Routes, Route, Navigate, useOutletContext, Outlet } from 'react-router-dom';
import { loadIndex } from './lib/curriculum';
import { useProgress } from './store/useProgress';
import Onboarding from './pages/Onboarding';
import Dashboard from './pages/Dashboard';
import GetReady from './pages/GetReady';
import PhaseView from './pages/PhaseView';
import ModuleView from './pages/ModuleView';
import Notebook from './pages/Notebook';
import Harness from './pages/Harness';
import Glossary from './pages/Glossary';
import Career from './pages/Career';
import Addons from './pages/Addons';
import Settings from './pages/Settings';
import Sidebar from './components/Sidebar';
import Topbar from './components/Topbar';

export function useCurriculum() {
  return useOutletContext();
}

function Splash({ error }) {
  return (
    <div className="app-bg flex min-h-screen items-center justify-center">
      <div className="text-center">
        <div className="text-5xl animate-pulse">🧪</div>
        <p className="mt-4 text-sm" style={{ color: 'var(--text-dim)' }}>
          {error ? `Couldn't load curriculum: ${error}` : 'Loading your bootcamp…'}
        </p>
      </div>
    </div>
  );
}

function Layout({ index }) {
  const [mobileOpen, setMobileOpen] = useState(false);
  return (
    <div className="app-bg min-h-screen lg:flex">
      <Sidebar index={index} mobileOpen={mobileOpen} onClose={() => setMobileOpen(false)} />
      <div className="flex min-w-0 flex-1 flex-col">
        <Topbar onMenu={() => setMobileOpen(true)} />
        <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 sm:px-6 lg:px-10 lg:py-10">
          <Outlet context={{ index }} />
        </main>
      </div>
    </div>
  );
}

export default function App() {
  const theme = useProgress((s) => s.theme);
  const profile = useProgress((s) => s.profile);
  const [index, setIndex] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') root.classList.add('dark');
    else root.classList.remove('dark');
  }, [theme]);

  useEffect(() => {
    loadIndex().then(setIndex).catch((e) => setError(e.message));
  }, []);

  if (error) return <Splash error={error} />;
  if (!index) return <Splash />;
  if (!profile) return <Onboarding index={index} />;

  return (
    <Routes>
      <Route element={<Layout index={index} />}>
        <Route path="/" element={<Dashboard />} />
        <Route path="/start" element={<GetReady />} />
        <Route path="/harness" element={<Harness />} />
        <Route path="/glossary" element={<Glossary />} />
        <Route path="/career" element={<Career />} />
        <Route path="/addons" element={<Addons />} />
        <Route path="/phase/:num" element={<PhaseView />} />
        <Route path="/phase/:num/module/:mid" element={<ModuleView />} />
        <Route path="/phase/:num/capstone" element={<ModuleView capstone />} />
        <Route path="/notebook" element={<Notebook />} />
        <Route path="/settings" element={<Settings />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
