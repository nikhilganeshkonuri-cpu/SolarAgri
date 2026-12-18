import { useEffect, useState } from 'react';
import { Layout, type NavTab } from './components/Layout';
import { DashboardView } from './pages/DashboardView';
import { AgrivoltaicsView } from './pages/AgrivoltaicsView';
import { RobotsView } from './pages/RobotsView';
import { AdvisoryView } from './pages/AdvisoryView';
import { SensorsView } from './pages/SensorsView';
import { ReportsView } from './pages/ReportsView';

export function App() {
  const [activeTab, setActiveTab] = useState<NavTab>('dashboard');
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  const [lastUpdated, setLastUpdated] = useState(() => new Date().toLocaleTimeString());
  const [diseaseContext, setDiseaseContext] = useState<string | null>(null);

  const handleRefresh = () => {
    setRefreshTrigger((n) => n + 1);
    setLastUpdated(new Date().toLocaleTimeString());
  };

  useEffect(() => {
    const id = setInterval(() => {
      setRefreshTrigger((n) => n + 1);
      setLastUpdated(new Date().toLocaleTimeString());
    }, 15000);
    return () => clearInterval(id);
  }, []);

  return (
    <Layout
      activeTab={activeTab}
      onSelectTab={setActiveTab}
      onRefresh={handleRefresh}
      lastUpdated={lastUpdated}
    >
      {activeTab === 'dashboard' && <DashboardView refreshTrigger={refreshTrigger} />}
      {activeTab === 'agrivoltaics' && <AgrivoltaicsView refreshTrigger={refreshTrigger} />}
      {activeTab === 'robots' && (
        <RobotsView
          refreshTrigger={refreshTrigger}
          onDiseaseDetected={(summary) => setDiseaseContext(summary)}
        />
      )}
      {activeTab === 'advisory' && <AdvisoryView initialDiseaseContext={diseaseContext} />}
      {activeTab === 'sensors' && <SensorsView refreshTrigger={refreshTrigger} />}
      {activeTab === 'reports' && <ReportsView />}
    </Layout>
  );
}

export default App;
