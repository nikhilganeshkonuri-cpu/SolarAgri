import { useEffect, useState } from 'react';
import { Cpu, Radio, Send, Wifi } from 'lucide-react';
import { api } from '../api/client';
import type { SensorNode, SensorReading } from '../types/farm';
import { ErrorState, LoadingState, SimulatedBadge } from '../components/SharedUI';

export function SensorsView({ refreshTrigger }: { refreshTrigger: number }) {
  const [nodes, setNodes] = useState<SensorNode[]>([]);
  const [readings, setReadings] = useState<SensorReading[]>([]);
  const [mqttInfo, setMqttInfo] = useState<Awaited<ReturnType<typeof api.getMqttInfo>> | null>(null);
  const [selectedZone, setSelectedZone] = useState<number | undefined>(undefined);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Manual ESP32 Telemetry Simulator Form
  const [testNode, setTestNode] = useState('ESP32-Z1-NORTH');
  const [testMoisture, setTestMoisture] = useState(28.5);
  const [testTemp, setTestTemp] = useState(27.8);
  const [testPh, setTestPh] = useState(6.4);
  const [ingestFeedback, setIngestFeedback] = useState<string | null>(null);

  const loadData = async () => {
    try {
      setError(null);
      const [nRes, rRes, mRes] = await Promise.all([
        api.getSensorNodes(),
        api.getSensorReadings(selectedZone, 24),
        api.getMqttInfo(),
      ]);
      setNodes(nRes);
      setReadings(rRes);
      setMqttInfo(mRes);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load IoT sensor network');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadData();
  }, [selectedZone, refreshTrigger]);

  const handleSimulateEsp32Push = async () => {
    setIngestFeedback(null);
    await api.ingestTelemetry({
      node_id: testNode,
      zone_id: 1,
      soil_moisture_pct: testMoisture,
      soil_temp_c: 22.4,
      ambient_temp_c: testTemp,
      humidity_pct: 58.0,
      soil_ph: testPh,
      solar_irradiance_wm2: 810.0,
      water_flow_lpm: testMoisture < 32 ? 15.0 : 0.0,
      is_simulated: true,
    });
    setIngestFeedback(`Simulated ESP32 telemetry ingested for ${testNode} & published to MQTT topic.`);
    await loadData();
  };

  if (loading) return <LoadingState text="Connecting to ESP32 IoT sensor mesh..." />;
  if (error) return <ErrorState message={error} onRetry={() => void loadData()} />;

  return (
    <div className="space-y-6">
      {/* ESP32 Sensor Nodes */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
        {nodes.map((node) => (
          <div key={node.id} className="glass-card rounded-2xl p-4 space-y-2.5 text-xs">
            <div className="flex items-start justify-between">
              <div>
                <span className="font-mono font-bold text-emerald-800">{node.node_id}</span>
                <h4 className="font-bold text-slate-900 mt-0.5">{node.name}</h4>
              </div>
              <Cpu className="h-4 w-4 text-emerald-700" />
            </div>
            <div className="flex items-center justify-between text-[11px] text-slate-600 pt-1">
              <span className="inline-flex items-center gap-1"><Wifi className="h-3.5 w-3.5 text-emerald-600" /> {node.rssi_dbm} dBm</span>
              <span>Li-Ion: {node.battery_v}V</span>
            </div>
            <div className="rounded-lg bg-slate-50 px-2.5 py-1.5 font-mono text-[10px] text-slate-600 truncate">
              {node.mqtt_topic}
            </div>
            <div className="flex items-center justify-between pt-1">
              <SimulatedBadge label={node.status} />
            </div>
          </div>
        ))}
      </div>

      {/* MQTT Architecture + ESP32 Ingest Tester */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-card rounded-2xl p-5 space-y-3">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-emerald-950">MQTT & ESP32 Architecture</h3>
              <p className="text-xs text-slate-500">{mqttInfo?.mode}</p>
            </div>
            <Radio className="h-5 w-5 text-emerald-700 animate-pulse" />
          </div>
          <div className="rounded-xl bg-emerald-950 text-emerald-100 p-3.5 text-[11px] font-mono space-y-1">
            <div>Broker: {mqttInfo?.broker_host}:{mqttInfo?.broker_port} ({mqttInfo?.broker_connected ? 'Connected' : 'Simulated Bus'})</div>
            <div>Sensors Topic: {mqttInfo?.topics.sensor_telemetry}</div>
            <div>Robots Topic: {mqttInfo?.topics.robot_telemetry}</div>
            <div>Irrigation Cmd: {mqttInfo?.topics.irrigation_command}</div>
          </div>
          <div className="space-y-1.5 max-h-40 overflow-y-auto">
            {mqttInfo?.recent_messages.slice(0, 5).map((m, idx) => (
              <div key={idx} className="rounded-lg border border-emerald-900/10 bg-white px-3 py-2 text-[11px]">
                <span className="font-mono font-semibold text-emerald-800">{m.topic}</span>
                <span className="ml-2 text-slate-400">({m.transport})</span>
                <div className="font-mono text-[10px] text-slate-600 truncate mt-0.5">
                  {JSON.stringify(m.payload)}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="glass-card rounded-2xl p-5 space-y-4">
          <div>
            <h3 className="text-base font-bold text-emerald-950">ESP32 Telemetry Simulator / Ingest Test</h3>
            <p className="text-xs text-slate-500">
              Send a simulated packet to <code className="font-mono">/api/v1/sensors/ingest</code> (triggers low-moisture alert if &lt; 30%)
            </p>
          </div>
          <div className="grid grid-cols-2 gap-3 text-xs">
            <div>
              <label className="block font-semibold text-slate-600 mb-1">Node ID</label>
              <input value={testNode} onChange={(e) => setTestNode(e.target.value)} className="w-full rounded-xl border border-slate-200 px-3 py-2 font-mono" />
            </div>
            <div>
              <label className="block font-semibold text-slate-600 mb-1">Soil Moisture (%)</label>
              <input type="number" step="0.5" value={testMoisture} onChange={(e) => setTestMoisture(Number(e.target.value))} className="w-full rounded-xl border border-slate-200 px-3 py-2" />
            </div>
            <div>
              <label className="block font-semibold text-slate-600 mb-1">Ambient Temp (°C)</label>
              <input type="number" step="0.5" value={testTemp} onChange={(e) => setTestTemp(Number(e.target.value))} className="w-full rounded-xl border border-slate-200 px-3 py-2" />
            </div>
            <div>
              <label className="block font-semibold text-slate-600 mb-1">Soil pH</label>
              <input type="number" step="0.1" value={testPh} onChange={(e) => setTestPh(Number(e.target.value))} className="w-full rounded-xl border border-slate-200 px-3 py-2" />
            </div>
          </div>
          <button
            onClick={() => void handleSimulateEsp32Push()}
            className="inline-flex items-center gap-2 rounded-xl bg-emerald-800 px-4 py-2.5 text-xs font-semibold text-white hover:bg-emerald-900 cursor-pointer"
          >
            <Send className="h-3.5 w-3.5" /> Push Simulated ESP32 Packet
          </button>
          {ingestFeedback && (
            <div className="rounded-xl bg-emerald-50 border border-emerald-200 px-3 py-2 text-xs text-emerald-900 font-medium">
              {ingestFeedback}
            </div>
          )}
        </div>
      </div>

      {/* Sensor Telemetry Log Table */}
      <div className="glass-card rounded-2xl p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="text-base font-bold text-emerald-950">Multi-Sensor Telemetry Stream</h3>
            <p className="text-xs text-slate-500">Soil moisture, temperature, humidity, pH, irradiance, EC & NPK nutrients</p>
          </div>
          <select
            value={selectedZone ?? ''}
            onChange={(e) => setSelectedZone(e.target.value ? Number(e.target.value) : undefined)}
            className="rounded-xl border border-emerald-900/15 bg-white px-3 py-1.5 text-xs font-semibold"
          >
            <option value="">All Zones</option>
            <option value="1">Zone 1 (North)</option>
            <option value="2">Zone 2 (East)</option>
            <option value="3">Zone 3 (South)</option>
            <option value="4">Zone 4 (West)</option>
          </select>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-emerald-900/10 text-slate-500">
                <th className="pb-2 font-semibold">Node</th>
                <th className="pb-2 font-semibold">Moisture</th>
                <th className="pb-2 font-semibold">Soil/Air °C</th>
                <th className="pb-2 font-semibold">Humidity</th>
                <th className="pb-2 font-semibold">pH</th>
                <th className="pb-2 font-semibold">Irradiance</th>
                <th className="pb-2 font-semibold">EC (mS/cm)</th>
                <th className="pb-2 font-semibold">N-P-K (ppm)</th>
                <th className="pb-2 font-semibold">Source</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-emerald-900/5">
              {readings.map((r, i) => (
                <tr key={r.id ?? i} className="hover:bg-emerald-50/40">
                  <td className="py-2.5 font-mono font-semibold text-emerald-900">{r.node_id}</td>
                  <td className="py-2.5 font-semibold">{r.soil_moisture_pct}%</td>
                  <td className="py-2.5">{r.soil_temp_c}° / {r.ambient_temp_c}°</td>
                  <td className="py-2.5">{r.humidity_pct}%</td>
                  <td className="py-2.5">{r.soil_ph}</td>
                  <td className="py-2.5">{r.solar_irradiance_wm2} W/m²</td>
                  <td className="py-2.5">{r.ec_ms_cm ?? 1.4}</td>
                  <td className="py-2.5 font-mono text-[11px]">
                    {r.nitrogen_ppm ?? 45}-{r.phosphorus_ppm ?? 32}-{r.potassium_ppm ?? 40}
                  </td>
                  <td className="py-2.5">
                    <span className="rounded bg-amber-50 border border-amber-200 px-1.5 py-0.5 text-[10px] font-semibold text-amber-800">
                      {r.is_simulated ? 'SIMULATED' : 'ESP32 LIVE'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
