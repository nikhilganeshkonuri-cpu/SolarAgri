import { useState } from 'react';
import {
  AlertTriangle,
  Bot,
  CheckCircle2,
  Send,
  Sparkles,
  Upload,
} from 'lucide-react';
import { api } from '../api/client';
import type { AdvisoryInput, AdvisoryReport, VisionAnalysis } from '../types/farm';

interface ChatMsg {
  role: 'user' | 'assistant';
  text: string;
  mode?: string;
}

export function AdvisoryView({ initialDiseaseContext }: { initialDiseaseContext?: string | null }) {
  const [form, setForm] = useState<AdvisoryInput>({
    crop_name: 'Tomato',
    soil_type: 'Loamy',
    soil_moisture: 36,
    temperature: 28,
    humidity: 60,
    ph_value: 6.4,
    location: 'Semi-Arid Agrivoltaic Zone',
    season: 'Summer',
    available_water: 4200,
  });

  const [report, setReport] = useState<AdvisoryReport | null>(null);
  const [diseaseScan, setDiseaseScan] = useState<VisionAnalysis | null>(null);
  const [diseaseContext, setDiseaseContext] = useState<string>(initialDiseaseContext ?? '');
  const [question, setQuestion] = useState('');
  const [messages, setMessages] = useState<ChatMsg[]>([
    {
      role: 'assistant',
      text: 'Hello! I am **AgriSmart AI Assistant**. Enter your field conditions on the left and ask any question in simple English—like whether to irrigate today, fertilizer ratios, or pest prevention.',
      mode: 'rule_based_ml',
    },
  ]);
  const [loadingReport, setLoadingReport] = useState(false);
  const [loadingChat, setLoadingChat] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleGenerateReport = async () => {
    setLoadingReport(true);
    setError(null);
    try {
      const res = await api.getAdvisoryReport(form);
      setReport(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate advisory report');
    } finally {
      setLoadingReport(false);
    }
  };

  const handleLeafUpload = async (file?: File) => {
    if (!file) return;
    setError(null);
    try {
      const res = await api.analyzeVisionFile('disease', file);
      setDiseaseScan(res);
      setDiseaseContext(`${res.primary_label} (${res.confidence_pct}% est. confidence, ${res.affected_area_pct}% area)`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Image analysis failed');
    }
  };

  const handleSendChat = async (customPrompt?: string) => {
    const q = (customPrompt ?? question).trim();
    if (!q) return;
    setMessages((prev) => [...prev, { role: 'user', text: q }]);
    if (!customPrompt) setQuestion('');
    setLoadingChat(true);
    setError(null);

    try {
      const res = await api.chatAgriSmart(form, q, diseaseContext || undefined);
      setMessages((prev) => [...prev, { role: 'assistant', text: res.answer, mode: res.engine_mode }]);
      setReport(res.structured_report);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'AgriSmart AI request failed');
    } finally {
      setLoadingChat(false);
    }
  };

  const updateField = <K extends keyof AdvisoryInput>(key: K, value: AdvisoryInput[K]) => {
    setForm((prev) => ({ ...prev, [key]: value }));
  };

  return (
    <div className="space-y-6">
      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-xs text-red-800">{error}</div>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
        {/* Left: Farm Condition Form + Optional Leaf Image */}
        <div className="xl:col-span-5 glass-card rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-emerald-950">Field & Crop Parameters</h3>
              <p className="text-xs text-slate-500">Used by ML Crop Engine & AgriSmart AI Assistant</p>
            </div>
            <Sparkles className="h-5 w-5 text-emerald-700" />
          </div>

          <div className="grid grid-cols-2 gap-3 text-xs">
            <div>
              <label className="block font-semibold text-slate-600 mb-1">Crop Name</label>
              <input
                value={form.crop_name}
                onChange={(e) => updateField('crop_name', e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3 py-2"
                placeholder="e.g. Tomato, Lettuce, Wheat"
              />
            </div>
            <div>
              <label className="block font-semibold text-slate-600 mb-1">Soil Type</label>
              <select
                value={form.soil_type}
                onChange={(e) => updateField('soil_type', e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2"
              >
                <option>Loamy</option>
                <option>Sandy Loam</option>
                <option>Clay Loam</option>
                <option>Silty</option>
                <option>Sandy</option>
              </select>
            </div>
            <div>
              <label className="block font-semibold text-slate-600 mb-1">Soil Moisture (%)</label>
              <input
                type="number"
                value={form.soil_moisture}
                onChange={(e) => updateField('soil_moisture', Number(e.target.value))}
                className="w-full rounded-xl border border-slate-200 px-3 py-2"
              />
            </div>
            <div>
              <label className="block font-semibold text-slate-600 mb-1">Temperature (°C)</label>
              <input
                type="number"
                value={form.temperature}
                onChange={(e) => updateField('temperature', Number(e.target.value))}
                className="w-full rounded-xl border border-slate-200 px-3 py-2"
              />
            </div>
            <div>
              <label className="block font-semibold text-slate-600 mb-1">Humidity (%)</label>
              <input
                type="number"
                value={form.humidity}
                onChange={(e) => updateField('humidity', Number(e.target.value))}
                className="w-full rounded-xl border border-slate-200 px-3 py-2"
              />
            </div>
            <div>
              <label className="block font-semibold text-slate-600 mb-1">Soil pH</label>
              <input
                type="number"
                step="0.1"
                value={form.ph_value}
                onChange={(e) => updateField('ph_value', Number(e.target.value))}
                className="w-full rounded-xl border border-slate-200 px-3 py-2"
              />
            </div>
            <div>
              <label className="block font-semibold text-slate-600 mb-1">Location</label>
              <input
                value={form.location}
                onChange={(e) => updateField('location', e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3 py-2"
              />
            </div>
            <div>
              <label className="block font-semibold text-slate-600 mb-1">Season</label>
              <select
                value={form.season}
                onChange={(e) => updateField('season', e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2"
              >
                <option>Summer</option>
                <option>Spring</option>
                <option>Monsoon</option>
                <option>Winter</option>
              </select>
            </div>
            <div className="col-span-2">
              <label className="block font-semibold text-slate-600 mb-1">Available Water (Liters / day)</label>
              <input
                type="number"
                value={form.available_water}
                onChange={(e) => updateField('available_water', Number(e.target.value))}
                className="w-full rounded-xl border border-slate-200 px-3 py-2"
              />
            </div>
          </div>

          {/* Optional Leaf Photo Upload */}
          <div className="rounded-xl border border-dashed border-emerald-700/30 bg-emerald-50/60 p-3 space-y-2 text-xs">
            <div className="flex items-center justify-between">
              <span className="font-semibold text-emerald-950">Optional Crop Leaf Image (Disease Screen)</span>
              <label className="inline-flex items-center gap-1.5 rounded-lg bg-white border border-emerald-800/20 px-2.5 py-1 font-semibold text-emerald-900 cursor-pointer hover:bg-emerald-100">
                <Upload className="h-3.5 w-3.5" /> Upload Leaf
                <input
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={(e) => void handleLeafUpload(e.target.files?.[0])}
                />
              </label>
            </div>
            {diseaseScan && (
              <div className="text-[11px] text-emerald-900">
                <strong>Screen:</strong> {diseaseScan.primary_label} ({diseaseScan.confidence_pct}% est.)
              </div>
            )}
          </div>

          <button
            onClick={() => void handleGenerateReport()}
            disabled={loadingReport}
            className="w-full rounded-xl bg-emerald-800 py-2.5 text-xs font-bold text-white hover:bg-emerald-900 transition cursor-pointer"
          >
            {loadingReport ? 'Computing ML Agronomic Report...' : 'Generate 9-Point Crop Advisory Report'}
          </button>
        </div>

        {/* Right: AgriSmart AI Assistant Chatbot */}
        <div className="xl:col-span-7 glass-card rounded-2xl p-5 flex flex-col h-[580px]">
          <div className="flex items-center justify-between pb-3 border-b border-emerald-900/10">
            <div className="flex items-center gap-2.5">
              <div className="h-9 w-9 rounded-xl bg-emerald-800 text-white flex items-center justify-center">
                <Bot className="h-5 w-5" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-emerald-950">AgriSmart AI Assistant</h3>
                <p className="text-[11px] text-slate-500">
                  Practical farming guidance grounded in your supplied crop & sensor data
                </p>
              </div>
            </div>
            <span className="rounded-full bg-emerald-100 text-emerald-800 px-2.5 py-0.5 text-[11px] font-semibold">
              Rule-Based + ML Ready
            </span>
          </div>

          {/* Quick Prompts */}
          <div className="flex flex-wrap gap-1.5 py-2.5 border-b border-slate-100">
            {[
              'Should I irrigate today?',
              'What fertilizer schedule should I use?',
              'How should I tilt solar panels in summer heat?',
              'When will my crop be ready to harvest?',
            ].map((q) => (
              <button
                key={q}
                onClick={() => void handleSendChat(q)}
                className="rounded-full bg-emerald-50 border border-emerald-800/15 px-3 py-1 text-[11px] font-medium text-emerald-900 hover:bg-emerald-100 cursor-pointer"
              >
                {q}
              </button>
            ))}
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto py-4 space-y-3 pr-1">
            {messages.map((m, idx) => (
              <div
                key={idx}
                className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[85%] rounded-2xl px-4 py-3 text-xs leading-relaxed whitespace-pre-line ${
                    m.role === 'user'
                      ? 'bg-emerald-800 text-white'
                      : 'bg-white border border-emerald-900/10 text-slate-800 shadow-sm'
                  }`}
                >
                  {m.text}
                  {m.mode && (
                    <div className="mt-1.5 text-[10px] text-emerald-700 font-semibold">
                      Engine: {m.mode === 'llm_api' ? 'LLM API + Farm Context' : 'Offline Rule-Based + Scikit-learn ML'}
                    </div>
                  )}
                </div>
              </div>
            ))}
            {loadingChat && (
              <div className="text-xs text-slate-500 italic">AgriSmart AI is analyzing your field parameters...</div>
            )}
          </div>

          {/* Input */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void handleSendChat();
            }}
            className="pt-3 border-t border-emerald-900/10 flex gap-2"
          >
            <input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask AgriSmart AI in simple English..."
              className="flex-1 rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-xs focus:outline-none focus:ring-2 focus:ring-emerald-600"
            />
            <button
              type="submit"
              disabled={loadingChat}
              className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-800 px-4 py-2.5 text-xs font-semibold text-white hover:bg-emerald-900 cursor-pointer"
            >
              <Send className="h-3.5 w-3.5" /> Ask
            </button>
          </form>
        </div>
      </div>

      {/* 9-Point Structured Advisory Report */}
      {report && (
        <div className="glass-card rounded-2xl p-5 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-emerald-900/10 pb-3">
            <div>
              <h3 className="text-base font-bold text-emerald-950">
                9-Point Intelligent Crop Advisory Report — {form.crop_name}
              </h3>
              <p className="text-xs text-slate-500">
                ML Suitability Score: <strong className="text-emerald-800">{report.suitability_score}/100 ({report.suitability_verdict})</strong>
              </p>
            </div>
            <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-100 px-3 py-1 text-xs font-bold text-emerald-900">
              <CheckCircle2 className="h-3.5 w-3.5" /> Best Matches: {report.recommended_alternatives.join(', ')}
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            {[
              ['1. Crop Suitability', report.crop_suitability],
              ['2. Irrigation Recommendation', report.irrigation_recommendation],
              ['3. Soil Health', report.soil_health_recommendation],
              ['4. Fertilizer Guidance', report.fertilizer_guidance],
              ['5. Weather & Solar Advice', report.weather_advice],
              ['6. Disease Identification Screen', report.disease_identification],
              ['7. Crop Growth Monitoring', report.crop_growth_monitoring],
              ['8. Pest Management', report.pest_management],
              ['9. Harvest Readiness', report.harvest_readiness],
            ].map(([title, body]) => (
              <div key={title} className="rounded-xl border border-emerald-900/10 bg-white/80 p-3.5 space-y-1.5">
                <h4 className="font-bold text-emerald-950">{title}</h4>
                <p className="text-slate-600 leading-relaxed">{body}</p>
              </div>
            ))}
          </div>

          <div className="rounded-xl border border-amber-200 bg-amber-50 p-3 flex items-start gap-2 text-xs text-amber-900">
            <AlertTriangle className="h-4 w-4 text-amber-700 shrink-0 mt-0.5" />
            <span>{report.disclaimer}</span>
          </div>
        </div>
      )}
    </div>
  );
}
