import { useEffect, useState } from 'react';
import {
  AlertCircle,
  BatteryCharging,
  Bot,
  Camera,
  Droplets,
  Leaf,
  MapPin,
  Pause,
  Play,
  ScanSearch,
  Sprout,
  Upload,
  Wrench,
} from 'lucide-react';
import { api } from '../api/client';
import type { RobotTask, RobotUnit, VisionAnalysis } from '../types/farm';
import { ErrorState, LoadingState, SimulatedBadge } from '../components/SharedUI';

type RobotOpTab = 'seeding' | 'weeding' | 'irrigation' | 'scouting';

export function RobotsView({
  refreshTrigger,
  onDiseaseDetected,
}: {
  refreshTrigger: number;
  onDiseaseDetected?: (summary: string) => void;
}) {
  const [robots, setRobots] = useState<RobotUnit[]>([]);
  const [tasks, setTasks] = useState<RobotTask[]>([]);
  const [zones, setZones] = useState<{ id: number; code: string; name: string; crop_type: string }[]>([]);
  const [simNotice, setSimNotice] = useState('');
  const [opTab, setOpTab] = useState<RobotOpTab>('seeding');
  const [selectedZoneId, setSelectedZoneId] = useState<number>(1);
  const [cropSeed, setCropSeed] = useState('Tomato Hybrid (Roma-AV)');
  const [seedQty, setSeedQty] = useState(14);
  const [spacingCm, setSpacingCm] = useState(35);
  const [irrLiters, setIrrLiters] = useState(450);

  const [visionResult, setVisionResult] = useState<VisionAnalysis | null>(null);
  const [visionLoading, setVisionLoading] = useState(false);
  const [cmdFeedback, setCmdFeedback] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    try {
      setError(null);
      const res = await api.getRobots();
      setRobots(res.robots);
      setTasks(res.tasks);
      setZones(res.zones);
      setSimNotice(res.simulation_notice);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load robotics fleet');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadData();
  }, [refreshTrigger]);

  const dispatchCommand = async (robotId: number, action: string) => {
    setCmdFeedback(null);
    const res = (await api.sendRobotCommand(robotId, {
      action,
      zone_id: selectedZoneId,
      crop_seed: cropSeed,
      seed_quantity_kg: seedQty,
      plant_spacing_cm: spacingCm,
      irrigation_liters: irrLiters,
    })) as { message: string };
    setCmdFeedback(res.message);
    await loadData();
  };

  const handleFileUpload = async (mode: 'weed' | 'disease', file?: File) => {
    if (!file) return;
    setVisionLoading(true);
    try {
      const res = await api.analyzeVisionFile(mode, file);
      setVisionResult(res);
      if (mode === 'disease' && onDiseaseDetected) {
        onDiseaseDetected(`${res.primary_label} (${res.confidence_pct}% confidence)`);
      }
    } finally {
      setVisionLoading(false);
    }
  };

  const handleSampleScan = async (kind: 'weed' | 'disease') => {
    setVisionLoading(true);
    try {
      const res = await api.analyzeSampleVision(kind);
      setVisionResult(res);
      if (kind === 'disease' && onDiseaseDetected) {
        onDiseaseDetected(`${res.primary_label} (${res.confidence_pct}% confidence)`);
      }
    } finally {
      setVisionLoading(false);
    }
  };

  if (loading) return <LoadingState text="Loading autonomous solar robot fleet..." />;
  if (error) return <ErrorState message={error} onRetry={() => void loadData()} />;

  return (
    <div className="space-y-6">
      {/* Safe Simulation Banner */}
      <div className="rounded-2xl border border-amber-300 bg-amber-50/90 p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="flex items-start gap-3">
          <AlertCircle className="h-5 w-5 text-amber-700 mt-0.5 shrink-0" />
          <div>
            <h3 className="text-sm font-bold text-amber-950">Safe Virtual Robotics Simulation Active</h3>
            <p className="text-xs text-amber-800 mt-0.5">{simNotice}</p>
          </div>
        </div>
        <SimulatedBadge label="No Physical Robot Connected" />
      </div>

      {cmdFeedback && (
        <div className="rounded-xl border border-emerald-300 bg-emerald-50 px-4 py-2.5 text-xs font-semibold text-emerald-900">
          {cmdFeedback}
        </div>
      )}

      {/* Fleet Status Cards + Simulated Farm Map */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="xl:col-span-2 grid grid-cols-1 md:grid-cols-2 gap-4">
          {robots.map((r) => (
            <div key={r.id} className="glass-card rounded-2xl p-4 space-y-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="font-mono text-[11px] font-bold text-emerald-700">{r.code}</span>
                  <h4 className="text-base font-bold text-slate-900">{r.name}</h4>
                  <p className="text-xs text-slate-500">{r.model_type}</p>
                </div>
                <span
                  className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                    r.status === 'Active'
                      ? 'bg-emerald-100 text-emerald-800'
                      : r.status === 'Charging'
                        ? 'bg-amber-100 text-amber-800'
                        : 'bg-slate-100 text-slate-700'
                  }`}
                >
                  {r.status}
                </span>
              </div>

              <p className="text-xs text-slate-700 bg-emerald-50/70 rounded-xl px-3 py-2 border border-emerald-900/5">
                {r.current_activity}
              </p>

              <div className="grid grid-cols-3 gap-2 text-xs">
                <div className="rounded-lg bg-slate-50 p-2">
                  <span className="text-[10px] text-slate-500 block">Battery</span>
                  <span className="font-bold text-slate-900 flex items-center gap-1">
                    {r.battery_pct}% {r.solar_charging && <BatteryCharging className="h-3.5 w-3.5 text-amber-500" />}
                  </span>
                </div>
                <div className="rounded-lg bg-slate-50 p-2">
                  <span className="text-[10px] text-slate-500 block">Task Progress</span>
                  <span className="font-bold text-emerald-800">{r.task_completion_pct}%</span>
                </div>
                <div className="rounded-lg bg-slate-50 p-2">
                  <span className="text-[10px] text-slate-500 block">Hours</span>
                  <span className="font-bold text-slate-900">{r.operating_hours}h</span>
                </div>
              </div>

              {r.maintenance_alert && (
                <div className="flex items-center gap-1.5 text-[11px] font-medium text-amber-800 bg-amber-50 rounded-lg px-2.5 py-1.5 border border-amber-200">
                  <Wrench className="h-3.5 w-3.5 shrink-0" />
                  {r.maintenance_alert}
                </div>
              )}

              <div className="flex items-center justify-between pt-1 border-t border-slate-100 text-[11px]">
                <span className="text-slate-500 flex items-center gap-1">
                  <MapPin className="h-3.5 w-3.5 text-emerald-700" /> Pos ({r.pos_x}%, {r.pos_y}%)
                </span>
                <div className="flex items-center gap-1.5">
                  <button
                    onClick={() => void dispatchCommand(r.id, 'return_to_charge')}
                    className="rounded-lg bg-amber-100 px-2.5 py-1 font-semibold text-amber-900 hover:bg-amber-200 cursor-pointer"
                  >
                    Solar Dock
                  </button>
                  <button
                    onClick={() => void dispatchCommand(r.id, 'pause')}
                    className="rounded-lg bg-slate-100 px-2.5 py-1 font-semibold text-slate-700 hover:bg-slate-200 cursor-pointer"
                  >
                    <Pause className="h-3 w-3 inline mr-0.5" /> Pause
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Simulated Farm Map */}
        <div className="glass-card rounded-2xl p-4 flex flex-col justify-between">
          <div>
            <h4 className="text-sm font-bold text-emerald-950">Simulated Robot Field Map</h4>
            <p className="text-xs text-slate-500 mb-3">Live simulated coordinates across farm zones</p>
          </div>
          <div className="relative rounded-2xl bg-[#0D3B24] border border-emerald-900/20 h-72 overflow-hidden p-3">
            {/* Quadrant Labels */}
            <div className="grid grid-cols-2 grid-rows-2 h-full w-full gap-2">
              {zones.map((z) => (
                <div key={z.id} className="rounded-xl border border-emerald-500/25 bg-emerald-900/40 p-2">
                  <span className="text-[10px] font-bold text-emerald-200 block">{z.code}</span>
                  <span className="text-[10px] text-emerald-300/80">{z.crop_type}</span>
                </div>
              ))}
            </div>

            {/* Robot Markers */}
            {robots.map((r) => (
              <div
                key={r.id}
                style={{ left: `${r.pos_x}%`, top: `${r.pos_y}%` }}
                className="absolute -translate-x-1/2 -translate-y-1/2 transition-all duration-700"
                title={`${r.name}: ${r.current_activity}`}
              >
                <div className="flex flex-col items-center">
                  <div
                    className={`h-7 w-7 rounded-full flex items-center justify-center border-2 border-white shadow-lg ${
                      r.status === 'Active' ? 'bg-amber-400 text-emerald-950' : 'bg-sky-400 text-slate-950'
                    }`}
                  >
                    <Bot className="h-3.5 w-3.5" />
                  </div>
                  <span className="mt-0.5 rounded bg-slate-950/80 px-1.5 py-0.2 text-[9px] font-bold text-white whitespace-nowrap">
                    {r.code.split('-')[1]}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Four Robot Operations Tabs */}
      <div className="glass-card rounded-2xl p-5 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-emerald-900/10 pb-4">
          <div className="flex flex-wrap gap-2">
            {(
              [
                { id: 'seeding', label: 'A. Precision Seeding', icon: <Sprout className="h-4 w-4" /> },
                { id: 'weeding', label: 'B. Intelligent Weeding', icon: <ScanSearch className="h-4 w-4" /> },
                { id: 'irrigation', label: 'C. Smart Irrigation', icon: <Droplets className="h-4 w-4" /> },
                { id: 'scouting', label: 'D. Crop Scouting', icon: <Leaf className="h-4 w-4" /> },
              ] as const
            ).map((tab) => (
              <button
                key={tab.id}
                onClick={() => setOpTab(tab.id)}
                className={`inline-flex items-center gap-2 rounded-xl px-3.5 py-2 text-xs font-semibold transition cursor-pointer ${
                  opTab === tab.id
                    ? 'bg-emerald-800 text-white shadow-sm'
                    : 'bg-emerald-50 text-emerald-900 hover:bg-emerald-100'
                }`}
              >
                {tab.icon}
                {tab.label}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-2 text-xs">
            <span className="font-medium text-slate-500">Target Zone:</span>
            <select
              value={selectedZoneId}
              onChange={(e) => setSelectedZoneId(Number(e.target.value))}
              className="rounded-xl border border-emerald-900/15 bg-white px-3 py-1.5 font-semibold text-emerald-950"
            >
              {zones.map((z) => (
                <option key={z.id} value={z.id}>
                  {z.code} — {z.crop_type}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Tab A: Precision Seeding */}
        {opTab === 'seeding' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="space-y-4">
              <h4 className="text-sm font-bold text-emerald-950">Dispatch Simulated Seeding Mission</h4>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
                <div>
                  <label className="block font-semibold text-slate-600 mb-1">Seed Variety</label>
                  <input
                    value={cropSeed}
                    onChange={(e) => setCropSeed(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 px-3 py-2"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-600 mb-1">Quantity (kg)</label>
                  <input
                    type="number"
                    value={seedQty}
                    onChange={(e) => setSeedQty(Number(e.target.value))}
                    className="w-full rounded-xl border border-slate-200 px-3 py-2"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-600 mb-1">Plant Spacing (cm)</label>
                  <input
                    type="number"
                    value={spacingCm}
                    onChange={(e) => setSpacingCm(Number(e.target.value))}
                    className="w-full rounded-xl border border-slate-200 px-3 py-2"
                  />
                </div>
              </div>
              <button
                onClick={() => robots[0] && void dispatchCommand(robots[0].id, 'start_seeding')}
                className="inline-flex items-center gap-2 rounded-xl bg-emerald-800 px-4 py-2.5 text-xs font-semibold text-white hover:bg-emerald-900 cursor-pointer"
              >
                <Play className="h-3.5 w-3.5" /> Start Simulated Seeding Task
              </button>
            </div>

            <div className="space-y-2.5">
              <h4 className="text-sm font-bold text-emerald-950">Active Seeding Queue</h4>
              {tasks
                .filter((t) => t.task_type === 'seeding')
                .map((t) => (
                  <div key={t.id} className="rounded-xl border border-emerald-900/10 bg-white p-3 text-xs">
                    <div className="flex justify-between font-semibold text-slate-900">
                      <span>{t.title}</span>
                      <span className="text-emerald-700">{t.progress_pct}%</span>
                    </div>
                    <div className="mt-2 h-2 rounded-full bg-emerald-100 overflow-hidden">
                      <div className="h-full bg-emerald-600" style={{ width: `${t.progress_pct}%` }} />
                    </div>
                    <p className="mt-1.5 text-[11px] text-slate-500 font-mono">{t.details_json}</p>
                  </div>
                ))}
            </div>
          </div>
        )}

        {/* Tab B: Intelligent Weeding */}
        {opTab === 'weeding' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="space-y-4">
              <h4 className="text-sm font-bold text-emerald-950">
                OpenCV Weed Detection & Simulated Mechanical Weeding
              </h4>
              <p className="text-xs text-slate-600">
                Upload a field row image or test with our built-in synthetic agrivoltaic field sample to detect inter-row weed clusters.
              </p>
              <div className="flex flex-wrap gap-3">
                <label className="inline-flex items-center gap-2 rounded-xl border border-emerald-800/20 bg-emerald-50 px-4 py-2 text-xs font-semibold text-emerald-900 hover:bg-emerald-100 cursor-pointer">
                  <Upload className="h-4 w-4" />
                  Upload Field Photo
                  <input
                    type="file"
                    accept="image/*"
                    className="hidden"
                    onChange={(e) => void handleFileUpload('weed', e.target.files?.[0])}
                  />
                </label>
                <button
                  onClick={() => void handleSampleScan('weed')}
                  disabled={visionLoading}
                  className="inline-flex items-center gap-2 rounded-xl bg-emerald-800 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-900 cursor-pointer"
                >
                  <Camera className="h-4 w-4" />
                  {visionLoading ? 'Analyzing...' : 'Run Sample Weed Detection'}
                </button>
                <button
                  onClick={() => robots[1] && void dispatchCommand(robots[1].id, 'start_weeding')}
                  className="inline-flex items-center gap-2 rounded-xl bg-amber-500 px-4 py-2 text-xs font-semibold text-emerald-950 hover:bg-amber-400 cursor-pointer"
                >
                  <Play className="h-4 w-4" /> Dispatch Mechanical Weeder (Sim)
                </button>
              </div>
            </div>

            {visionResult && visionResult.mode === 'weed_detection' && (
              <div className="rounded-xl border border-emerald-900/15 bg-white p-4 space-y-3 text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-900">{visionResult.primary_label}</span>
                  <span className="rounded-full bg-amber-100 text-amber-900 px-2.5 py-0.5 font-bold">
                    Weed Coverage: {visionResult.weed_coverage_pct}%
                  </span>
                </div>
                <img
                  src={`data:image/jpeg;base64,${visionResult.annotated_image_base64}`}
                  alt="Annotated weed detections"
                  className="w-full max-h-56 object-contain rounded-lg border border-slate-200 bg-slate-950"
                />
                <p className="text-slate-700">{visionResult.summary}</p>
                <p className="text-emerald-800 font-medium">{visionResult.recommended_action}</p>
                <p className="text-[11px] text-amber-800 bg-amber-50 p-2 rounded-lg">{visionResult.disclaimer}</p>
              </div>
            )}
          </div>
        )}

        {/* Tab C: Smart Irrigation */}
        {opTab === 'irrigation' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="space-y-4">
              <h4 className="text-sm font-bold text-emerald-950">Smart Irrigation Rover Control (Simulated)</h4>
              <p className="text-xs text-slate-600">
                Monitor dry soil alerts and trigger a simulated solar-powered drip irrigation pulse via AquaRover.
              </p>
              <div className="max-w-xs text-xs">
                <label className="block font-semibold text-slate-600 mb-1">Water Allocation (Liters)</label>
                <input
                  type="number"
                  value={irrLiters}
                  onChange={(e) => setIrrLiters(Number(e.target.value))}
                  className="w-full rounded-xl border border-slate-200 px-3 py-2"
                />
              </div>
              <button
                onClick={() => robots[2] && void dispatchCommand(robots[2].id, 'start_irrigation')}
                className="inline-flex items-center gap-2 rounded-xl bg-sky-600 px-4 py-2.5 text-xs font-semibold text-white hover:bg-sky-700 cursor-pointer"
              >
                <Droplets className="h-4 w-4" /> Start Simulated Irrigation Pulse
              </button>
            </div>
            <div className="space-y-2.5">
              <h4 className="text-sm font-bold text-emerald-950">Recent Irrigation Tasks</h4>
              {tasks
                .filter((t) => t.task_type === 'irrigation')
                .map((t) => (
                  <div key={t.id} className="rounded-xl border border-sky-200 bg-sky-50/50 p-3 text-xs">
                    <div className="flex justify-between font-semibold text-slate-900">
                      <span>{t.title}</span>
                      <span className="text-sky-700">{t.progress_pct}%</span>
                    </div>
                    <p className="mt-1 text-[11px] text-slate-600 font-mono">{t.details_json}</p>
                  </div>
                ))}
            </div>
          </div>
        )}

        {/* Tab D: Crop Scouting & Disease Detection */}
        {opTab === 'scouting' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="space-y-4">
              <h4 className="text-sm font-bold text-emerald-950">
                Crop Scouting & Plant Leaf Health Screen
              </h4>
              <p className="text-xs text-slate-600">
                Upload a leaf photograph or run our sample leaf tissue scan to inspect possible chlorosis or necrotic lesions.
              </p>
              <div className="flex flex-wrap gap-3">
                <label className="inline-flex items-center gap-2 rounded-xl border border-emerald-800/20 bg-emerald-50 px-4 py-2 text-xs font-semibold text-emerald-900 hover:bg-emerald-100 cursor-pointer">
                  <Upload className="h-4 w-4" />
                  Upload Leaf Image
                  <input
                    type="file"
                    accept="image/*"
                    className="hidden"
                    onChange={(e) => void handleFileUpload('disease', e.target.files?.[0])}
                  />
                </label>
                <button
                  onClick={() => void handleSampleScan('disease')}
                  disabled={visionLoading}
                  className="inline-flex items-center gap-2 rounded-xl bg-emerald-800 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-900 cursor-pointer"
                >
                  <Camera className="h-4 w-4" />
                  {visionLoading ? 'Scanning...' : 'Run Sample Leaf Disease Scan'}
                </button>
                <button
                  onClick={() => robots[3] && void dispatchCommand(robots[3].id, 'start_scouting')}
                  className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-700 cursor-pointer"
                >
                  <Play className="h-4 w-4" /> Dispatch Scout Bot (Sim)
                </button>
              </div>
            </div>

            {visionResult && visionResult.mode === 'disease_scouting' && (
              <div className="rounded-xl border border-emerald-900/15 bg-white p-4 space-y-3 text-xs">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-bold text-slate-900">{visionResult.primary_label}</span>
                  <span className="rounded-full bg-emerald-100 text-emerald-900 px-2.5 py-0.5 font-bold shrink-0">
                    {visionResult.confidence_pct}% est. confidence
                  </span>
                </div>
                <img
                  src={`data:image/jpeg;base64,${visionResult.annotated_image_base64}`}
                  alt="Annotated leaf scouting"
                  className="w-full max-h-56 object-contain rounded-lg border border-slate-200 bg-slate-100"
                />
                <p className="text-slate-700">{visionResult.summary}</p>
                <p className="text-emerald-800 font-medium">{visionResult.recommended_action}</p>
                <p className="text-[11px] text-amber-800 bg-amber-50 p-2 rounded-lg font-medium">
                  {visionResult.disclaimer}
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
