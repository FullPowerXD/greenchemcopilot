import { useEffect, useState } from "react"
import { useParams, Link } from "react-router-dom"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { Button } from "@/components/ui/button"
import { api } from "@/lib/api"
import { formatDate, getStatusColor, getRiskColor, getConfidenceColor, getConfidenceLabel } from "@/lib/utils"
import {
  ArrowLeft, Download, CheckCircle2, XCircle, AlertTriangle, Beaker,
  Shield, Leaf, TrendingUp, BookOpen, Lightbulb, Gauge, ExternalLink,
  ChevronDown, ChevronRight, Search, BarChart3, GitBranch, AlertCircle,
  Info, FlaskConical, Scale, Wind, Thermometer, Droplets, FileText,
  Activity, Upload,
} from "lucide-react"

const GAUGE_EMOJIS: Record<string, string> = {
  "Overall Green Score": "\u{1F60A}",
  "Toxicity": "\u26A0\uFE0F",
  "Biodegradability": "\u{1F343}",
  "Environmental Impact": "\u2601\uFE0F",
}

function GaugeChart({ value, label, color }: { value: number; label: string; color: string }) {
  const clamped = Math.min(100, Math.max(0, value))
  const pct = clamped / 100
  const r = 64, cx = 100, cy = 100, sw = 14
  const circ = 2 * Math.PI * r
  const dashOffset = circ * (1 - pct)
  const emoji = GAUGE_EMOJIS[label] || ""

  return (
    <div className="flex flex-col items-center">
      <div className="relative flex items-center justify-center" style={{ width: 160, height: 140 }}>
        <svg width="160" height="140" viewBox="0 0 200 150" className="absolute inset-0">
          <circle cx={cx} cy={cy} r={r} fill="none" stroke="#f3f4f6" strokeWidth={sw} />
          <circle cx={cx} cy={cy} r={r} fill="none" stroke={color} strokeWidth={sw}
            strokeLinecap="round" strokeDasharray={circ} strokeDashoffset={dashOffset}
            transform={`rotate(-90 ${cx} ${cy})`} style={{ transition: "stroke-dashoffset 0.6s ease", filter: "drop-shadow(0 2px 3px rgba(0,0,0,0.08))" }} />
        </svg>
        <div className="relative z-10 flex flex-col items-center gap-0">
          <span className="text-lg" style={{ lineHeight: 1.2 }}>{emoji}</span>
          <span className="text-2xl font-bold tracking-tight" style={{ color, lineHeight: 1.1 }}>{clamped.toFixed(1)}</span>
          <span className="text-[10px] text-gray-400 font-medium" style={{ lineHeight: 1 }}>/100</span>
        </div>
      </div>
      <p className="mt-0.5 text-[11px] font-semibold text-gray-500 tracking-wide">{label}</p>
    </div>
  )
}

function ExpandableSection({ title, icon: Icon, children, defaultOpen = false }: any) {
  const [open, setOpen] = useState(defaultOpen)
  return (
    <div className="rounded-lg border">
      <button
        onClick={() => setOpen(!open)}
        className="flex w-full items-center gap-2 p-3 text-left text-sm font-medium hover:bg-gray-50"
      >
        {Icon && <Icon className="h-4 w-4 text-gray-500" />}
        <span className="flex-1">{title}</span>
        {open ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />}
      </button>
      {open && <div className="border-t p-4">{children}</div>}
    </div>
  )
}

export default function AnalysisPage() {
  const { id } = useParams<{ id: string }>()
  const [analysis, setAnalysis] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [decision, setDecision] = useState<string | null>(null)
  const [notes, setNotes] = useState("")
  const [reportUrl, setReportUrl] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState("overview")

  const loadAnalysis = () => {
    if (!id) return
    api.getAnalysis(parseInt(id)).then((a) => {
      setAnalysis(a)
      setDecision(a.human_decision)
      setLoading(false)
    })
  }

  useEffect(() => { loadAnalysis() }, [id])

  const handleValidate = async (decision: string) => {
    if (!id) return
    await api.validateAnalysis(parseInt(id), decision, notes)
    setDecision(decision)
    loadAnalysis()
  }

  const handleGenerateReport = async () => {
    if (!id) return
    try {
      const result = await api.generateReport(parseInt(id))
      setReportUrl(result.download_url)
      window.open(result.download_url, "_blank")
    } catch (e) {
      console.error("Report generation failed:", e)
      alert("Failed to generate report. Check console for details.")
    }
  }

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-green-500 border-t-transparent" />
      </div>
    )
  }
  if (!analysis) return <p>Analysis not found</p>

  const tabs = [
    { id: "overview", label: "Overview", icon: Gauge },
    { id: "chemicals", label: "Chemicals", icon: Beaker },
    { id: "risk", label: "Risk Heatmap", icon: AlertTriangle },
    { id: "metrics", label: "Advanced Metrics", icon: Activity },
    { id: "scores", label: "Green Score", icon: Leaf },
    { id: "rag", label: "RAG Evidence", icon: BookOpen },
    { id: "recommendations", label: "AI Recommendations", icon: Lightbulb },
    { id: "trace", label: "Decision Trace", icon: GitBranch },
    { id: "validation", label: "Validation", icon: Shield },
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Link to="/" className="text-gray-400 hover:text-gray-600">
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold">{analysis.title}</h1>
            <Badge variant="outline" className={getStatusColor(analysis.status)}>
              {analysis.status}
            </Badge>
          </div>
          <p className="text-sm text-muted-foreground">
            Created {formatDate(analysis.created_at)} · {analysis.chemicals?.length || 0} chemicals detected
          </p>
        </div>
      </div>

      <div className="flex gap-2 overflow-x-auto border-b pb-0">
        {tabs.map((tab) => {
          const Icon = tab.icon
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center gap-2 whitespace-nowrap border-b-2 px-4 py-3 text-sm font-medium transition-colors ${
                activeTab === tab.id
                  ? "border-green-500 text-green-700"
                  : "border-transparent text-gray-500 hover:text-gray-700"
              }`}
            >
              <Icon className="h-4 w-4" />
              {tab.label}
            </button>
          )
        })}
      </div>

      {activeTab === "overview" && (
        <div className="space-y-6">
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium">Overall Green Score</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold text-green-600">
                  {analysis.overall_green_score?.toFixed(1) || "N/A"}
                </div>
                <Progress value={analysis.overall_green_score || 0} className="mt-2" indicatorClassName="bg-green-500" />
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium">Chemicals Detected</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">{analysis.chemicals?.length || 0}</div>
                <p className="text-xs text-muted-foreground">From uploaded PDF</p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium">Recommendations</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">{analysis.recommendations?.length || 0}</div>
                <p className="text-xs text-muted-foreground">AI-generated suggestions</p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium">E-Factor</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold text-amber-600">
                  {analysis.e_factor?.toFixed(1) || "—"}
                </div>
                <p className="text-xs text-muted-foreground">Waste-to-product ratio</p>
              </CardContent>
            </Card>
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <Card className="bg-gradient-to-br from-green-50/50 to-emerald-50/30 border-green-100/50 shadow-sm">
              <CardHeader className="pb-1">
                <CardTitle className="text-base flex items-center gap-2">
                  <Leaf className="h-4 w-4 text-green-500" />
                  <span className="text-green-800">Green Chemistry Scores</span>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 gap-1">
                  <GaugeChart value={analysis.overall_green_score || 0} label="Overall Green Score" color="#16a34a" />
                  <GaugeChart value={analysis.chemicals?.[0]?.toxicity_score ?? 50} label="Toxicity" color="#ea580c" />
                  <GaugeChart value={analysis.chemicals?.[0]?.biodegradability_score ?? 50} label="Biodegradability" color="#2563eb" />
                  <GaugeChart value={analysis.chemicals?.[0]?.environmental_score ?? 50} label="Environmental Impact" color="#d97706" />
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Advanced Metrics Overview</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div className="flex items-center justify-between rounded-lg border p-3">
                    <div className="flex items-center gap-2">
                      <Scale className="h-4 w-4 text-purple-600" />
                      <span className="text-sm">Atom Economy</span>
                    </div>
                    <span className="font-semibold">{analysis.atom_economy?.toFixed(1) || "—"}%</span>
                  </div>
                  <div className="flex items-center justify-between rounded-lg border p-3">
                    <div className="flex items-center gap-2">
                      <Wind className="h-4 w-4 text-blue-600" />
                      <span className="text-sm">Waste Score</span>
                    </div>
                    <span className="font-semibold">{analysis.waste_score?.toFixed(1) || "—"}/100</span>
                  </div>
                  <div className="flex items-center justify-between rounded-lg border p-3">
                    <div className="flex items-center gap-2">
                      <Thermometer className="h-4 w-4 text-orange-600" />
                      <span className="text-sm">Energy Score</span>
                    </div>
                    <span className="font-semibold">{analysis.energy_score?.toFixed(1) || "—"}/100</span>
                  </div>
                  <div className="flex items-center justify-between rounded-lg border p-3">
                    <div className="flex items-center gap-2">
                      <Droplets className="h-4 w-4 text-green-600" />
                      <span className="text-sm">Yield Score</span>
                    </div>
                    <span className="font-semibold">{analysis.yield_score?.toFixed(1) || "—"}%</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      )}

      {activeTab === "chemicals" && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Detected Chemicals</CardTitle>
            <CardDescription>Compounds extracted from PDF with PubChem validation</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b text-left">
                    <th className="pb-3 font-medium">Compound</th>
                    <th className="pb-3 font-medium">Formula</th>
                    <th className="pb-3 font-medium">CAS #</th>
                    <th className="pb-3 font-medium">Concentration</th>
                    <th className="pb-3 font-medium">Risk Level</th>
                    <th className="pb-3 font-medium">Green Score</th>
                    <th className="pb-3 font-medium">LogP</th>
                    <th className="pb-3 font-medium">MW</th>
                  </tr>
                </thead>
                <tbody>
                  {analysis.chemicals?.map((chem: any) => (
                    <tr key={chem.id} className="border-b last:border-0">
                      <td className="py-3 font-medium">{chem.name}</td>
                      <td className="py-3 text-muted-foreground">{chem.formula || "—"}</td>
                      <td className="py-3 text-muted-foreground">{chem.cas_number || "—"}</td>
                      <td className="py-3">{chem.concentration || "—"}</td>
                      <td className="py-3">
                        <Badge variant="outline" className={getRiskColor(chem.risk_level)}>
                          {chem.risk_level}
                        </Badge>
                      </td>
                      <td className="py-3">
                        <div className="flex items-center gap-2">
                          <Progress value={chem.green_score} className="h-2 w-20" indicatorClassName="bg-green-500" />
                          <span className="text-sm font-medium">{chem.green_score?.toFixed(1)}</span>
                        </div>
                      </td>
                      <td className="py-3">{chem.log_p ?? "—"}</td>
                      <td className="py-3">{chem.molecular_weight ? `${chem.molecular_weight.toFixed(1)}` : "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {analysis.chemicals?.[0]?.smiles && (
              <div className="mt-4 rounded-lg bg-gray-50 p-3">
                <p className="text-xs font-medium text-gray-700">SMILES Representations</p>
                {analysis.chemicals.map((c: any) => c.smiles && (
                  <p key={c.id} className="mt-1 text-xs text-muted-foreground font-mono">
                    {c.name}: {c.smiles}
                  </p>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {activeTab === "risk" && (
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Interactive Chemical Risk Heatmap</CardTitle>
              <CardDescription>Toxicity vs Environmental Impact — color indicates risk severity</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="relative overflow-hidden rounded-lg border">
                <div className="flex">
                  <div className="flex w-1/6 flex-col items-center justify-center border-r bg-gray-50 p-2">
                    <AlertTriangle className="h-4 w-4 text-red-500" />
                    <span className="mt-1 text-[10px] font-medium text-gray-500" style={{ writingMode: "vertical-lr" }}>
                      TOXICITY →
                    </span>
                  </div>
                  <div className="w-5/6">
                    <div className="flex h-48 items-end gap-2 p-4" style={{
                      background: "linear-gradient(to top, #22c55e 0%, #eab308 50%, #ef4444 100%)",
                    }}>
                      {analysis.chemicals?.map((chem: any, i: number) => {
                        const x = (chem.environmental_score || 50) / 100 * 80 + 10
                        const y = (chem.toxicity_score || 50) / 100 * 80 + 10
                        const size = 40 + (chem.green_score > 50 ? 8 : 0)
                        return (
                          <div
                            key={chem.id}
                            className="group relative flex flex-col items-center"
                            style={{ marginLeft: `${i * 10}%` }}
                          >
                            <div
                              className="flex items-center justify-center rounded-full border-2 border-white shadow-lg transition-transform hover:scale-110"
                              style={{
                                width: size,
                                height: size,
                                backgroundColor: chem.toxicity_score > 70 ? "#ef4444" : chem.toxicity_score > 40 ? "#eab308" : "#22c55e",
                              }}
                            >
                              <span className="text-[10px] font-bold text-white">{chem.name.substring(0, 3)}</span>
                            </div>
                            <span className="mt-1 text-[10px] font-medium text-gray-600">{chem.name}</span>
                            <span className="text-[9px] text-muted-foreground">T:{chem.toxicity_score} E:{chem.environmental_score}</span>
                          </div>
                        )
                      })}
                    </div>
                    <div className="flex h-8 items-center justify-center border-t bg-gray-50">
                      <span className="text-[10px] text-gray-500">← LOW Environmental Impact HIGH →</span>
                    </div>
                  </div>
                </div>
              </div>
              <div className="mt-4 flex items-center justify-center gap-4 text-xs">
                <div className="flex items-center gap-1"><div className="h-3 w-3 rounded-full bg-green-500" /> Low Risk</div>
                <div className="flex items-center gap-1"><div className="h-3 w-3 rounded-full bg-yellow-500" /> Medium Risk</div>
                <div className="flex items-center gap-1"><div className="h-3 w-3 rounded-full bg-red-500" /> High Risk</div>
              </div>
            </CardContent>
          </Card>

          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Chemical Risk Details</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {analysis.chemicals?.map((chem: any) => (
                    <div key={chem.id} className="rounded-lg border p-3">
                      <div className="mb-2 flex items-center justify-between">
                        <span className="font-medium">{chem.name}</span>
                        <Badge variant="outline" className={getRiskColor(chem.risk_level)}>
                          {chem.risk_level}
                        </Badge>
                      </div>
                      <div className="grid grid-cols-3 gap-2 text-xs">
                        <div>
                          <span className="text-muted-foreground">Toxicity</span>
                          <Progress value={chem.toxicity_score} className="mt-1 h-1.5" indicatorClassName="bg-red-500" />
                        </div>
                        <div>
                          <span className="text-muted-foreground">Environmental</span>
                          <Progress value={chem.environmental_score} className="mt-1 h-1.5" indicatorClassName="bg-yellow-500" />
                        </div>
                        <div>
                          <span className="text-muted-foreground">Biodegradability</span>
                          <Progress value={chem.biodegradability_score} className="mt-1 h-1.5" indicatorClassName="bg-blue-500" />
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Risk Distribution</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex h-48 items-center justify-center">
                  <div className="flex gap-8">
                    {["low", "medium", "high"].map((level) => {
                      const count = analysis.chemicals?.filter((c: any) => c.risk_level === level).length || 0
                      const max = analysis.chemicals?.length || 1
                      const pct = (count / max) * 100
                      return (
                        <div key={level} className="flex flex-col items-center gap-2">
                          <div className="flex h-32 w-12 items-end rounded-full bg-gray-100">
                            <div
                              className={`w-full rounded-full transition-all ${
                                level === "low" ? "bg-green-500" : level === "medium" ? "bg-yellow-500" : "bg-red-500"
                              }`}
                              style={{ height: `${pct}%` }}
                            />
                          </div>
                          <span className="text-xs font-medium capitalize">{level}</span>
                          <span className="text-lg font-bold">{count}</span>
                        </div>
                      )
                    })}
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      )}

      {activeTab === "metrics" && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Advanced Green Chemistry Metrics</CardTitle>
            <CardDescription>Extended metrics beyond the standard green score</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="mb-6 rounded-lg bg-gradient-to-r from-purple-50 to-blue-50 p-4">
              <p className="text-sm font-medium text-purple-800">Extended Green Chemistry Assessment</p>
              <p className="text-xs text-purple-600">
                E-Factor, Atom Economy, Waste, Energy, and Yield metrics provide comprehensive process sustainability evaluation.
              </p>
            </div>
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              <div className="rounded-lg border p-4">
                <div className="flex items-center gap-2">
                  <Scale className="h-5 w-5 text-purple-600" />
                  <span className="text-sm font-medium">E-Factor</span>
                </div>
                <p className="mt-2 text-2xl font-bold">{analysis.e_factor?.toFixed(2) || "—"}</p>
                <p className="text-xs text-muted-foreground">kg waste / kg product</p>
                <Progress value={Math.min(100, (analysis.e_factor || 0) * 10)} className="mt-2 h-1.5" indicatorClassName="bg-purple-500" />
              </div>
              <div className="rounded-lg border p-4">
                <div className="flex items-center gap-2">
                  <Activity className="h-5 w-5 text-blue-600" />
                  <span className="text-sm font-medium">Atom Economy</span>
                </div>
                <p className="mt-2 text-2xl font-bold">{analysis.atom_economy?.toFixed(1) || "—"}%</p>
                <p className="text-xs text-muted-foreground">Atoms utilized in product</p>
                <Progress value={analysis.atom_economy || 0} className="mt-2 h-1.5" indicatorClassName="bg-blue-500" />
              </div>
              <div className="rounded-lg border p-4">
                <div className="flex items-center gap-2">
                  <Wind className="h-5 w-5 text-amber-600" />
                  <span className="text-sm font-medium">Waste Score</span>
                </div>
                <p className="mt-2 text-2xl font-bold">{analysis.waste_score?.toFixed(1) || "—"}/100</p>
                <p className="text-xs text-muted-foreground">Higher = less waste</p>
                <Progress value={analysis.waste_score || 0} className="mt-2 h-1.5" indicatorClassName="bg-amber-500" />
              </div>
              <div className="rounded-lg border p-4">
                <div className="flex items-center gap-2">
                  <Thermometer className="h-5 w-5 text-orange-600" />
                  <span className="text-sm font-medium">Energy Score</span>
                </div>
                <p className="mt-2 text-2xl font-bold">{analysis.energy_score?.toFixed(1) || "—"}/100</p>
                <p className="text-xs text-muted-foreground">Higher = more efficient</p>
                <Progress value={analysis.energy_score || 0} className="mt-2 h-1.5" indicatorClassName="bg-orange-500" />
              </div>
              <div className="rounded-lg border p-4">
                <div className="flex items-center gap-2">
                  <Droplets className="h-5 w-5 text-green-600" />
                  <span className="text-sm font-medium">Yield Score</span>
                </div>
                <p className="mt-2 text-2xl font-bold">{analysis.yield_score?.toFixed(1) || "—"}%</p>
                <p className="text-xs text-muted-foreground">Estimated reaction yield</p>
                <Progress value={analysis.yield_score || 0} className="mt-2 h-1.5" indicatorClassName="bg-green-500" />
              </div>
              <div className="rounded-lg border bg-gradient-to-br from-green-50 to-emerald-50 p-4">
                <div className="flex items-center gap-2">
                  <FlaskConical className="h-5 w-5 text-emerald-600" />
                  <span className="text-sm font-medium">Overall Green Score</span>
                </div>
                <p className="mt-2 text-2xl font-bold text-green-600">{analysis.overall_green_score?.toFixed(1) || "—"}</p>
                <p className="text-xs text-muted-foreground">Composite sustainability</p>
                <Progress value={analysis.overall_green_score || 0} className="mt-2 h-1.5" indicatorClassName="bg-emerald-500" />
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {activeTab === "scores" && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Green Chemistry Scoring</CardTitle>
            <CardDescription>Configurable weight model with scientific justification</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="mb-6 rounded-lg bg-green-50 p-4">
              <p className="text-sm font-medium text-green-800">Scoring Formula with Justification</p>
              <p className="mt-1 text-xs text-green-600">
                Green Score = 0.4 × Safety + 0.3 × Biodegradability + 0.3 × Environmental Impact
              </p>
              <p className="mt-1 text-xs text-green-600">
                <b>Justification:</b> Safety is weighted highest (0.4) as human health protection is the primary goal of green chemistry.
                Biodegradability and environmental impact are equally weighted (0.3 each) reflecting the 12 Principles' emphasis
                on degradation and pollution prevention. Weights are configurable in database settings.
              </p>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b text-left">
                    <th className="pb-3 font-medium">Chemical</th>
                    <th className="pb-3 font-medium">Toxicity</th>
                    <th className="pb-3 font-medium">Safety</th>
                    <th className="pb-3 font-medium">Biodegradability</th>
                    <th className="pb-3 font-medium">Env. Impact</th>
                    <th className="pb-3 font-medium">Green Score</th>
                  </tr>
                </thead>
                <tbody>
                  {analysis.chemicals?.map((chem: any) => {
                    const safety = 100 - chem.toxicity_score
                    return (
                      <tr key={chem.id} className="border-b last:border-0">
                        <td className="py-3 font-medium">{chem.name}</td>
                        <td className="py-3">{chem.toxicity_score}</td>
                        <td className="py-3">{safety.toFixed(1)}</td>
                        <td className="py-3">{chem.biodegradability_score}</td>
                        <td className="py-3">{chem.environmental_score}</td>
                        <td className="py-3 font-bold text-green-600">{chem.green_score}</td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}

      {activeTab === "rag" && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">RAG Knowledge Base Evidence</CardTitle>
            <CardDescription>
              Retrieved document chunks used for AI recommendation generation
            </CardDescription>
          </CardHeader>
          <CardContent>
            {analysis.recommendations?.filter((r: any) => r.source_chunk).length > 0 ? (
              <div className="space-y-4">
                {analysis.recommendations
                  .filter((r: any) => r.source_chunk)
                  .map((rec: any, i: number) => (
                    <ExpandableSection
                      key={i}
                      title={`Source Chunk #${i + 1} — ${rec.recommendation_type}`}
                      icon={BookOpen}
                    >
                      <p className="text-sm text-muted-foreground">{rec.source_chunk}</p>
                      {rec.scientific_source && (
                        <p className="mt-2 flex items-center gap-1 text-xs text-purple-600">
                          <ExternalLink className="h-3 w-3" />
                          {rec.scientific_source}
                        </p>
                      )}
                    </ExpandableSection>
                  ))}
              </div>
            ) : (
              <div className="flex flex-col items-center py-8 text-center">
                <BookOpen className="mb-2 h-8 w-8 text-gray-300" />
                <p className="text-sm text-muted-foreground">No RAG source chunks available</p>
                <p className="text-xs text-muted-foreground">
                  Upload documents to the Knowledge Base for richer RAG context
                </p>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {activeTab === "recommendations" && (
        <div className="space-y-6">
          {analysis.recommendations?.length > 0 ? (
            (() => {
              const groups: Record<string, any[]> = {}
              const chemMap: Record<number, any> = {}
              analysis.chemicals?.forEach((c: any) => { chemMap[c.id] = c })
              analysis.recommendations.forEach((rec: any) => {
                const key = rec.chemical_id || "general"
                if (!groups[key]) groups[key] = []
                groups[key].push(rec)
              })
              return Object.entries(groups).map(([key, recs]) => {
                const chem = key !== "general" ? chemMap[Number(key)] : null
                return (
                  <div key={key}>
                    {chem && (
                      <div className="mb-3 flex items-center gap-3">
                        <Beaker className="h-5 w-5 text-green-600" />
                        <div>
                          <h3 className="font-semibold text-lg">{chem.name}</h3>
                          <p className="text-xs text-muted-foreground">{chem.formula || ""} · {chem.concentration || ""} · LogP: {chem.log_p ?? "—"} · MW: {chem.molecular_weight?.toFixed(1) || "—"}</p>
                        </div>
                      </div>
                    )}
                    <div className="grid gap-3 sm:grid-cols-2">
                      {recs.map((rec: any) => {
                        let limitations: string[] = []
                        try {
                          limitations = rec.limitations ? JSON.parse(rec.limitations) : []
                        } catch { limitations = rec.limitations ? [rec.limitations] : [] }
                        return (
                          <Card key={rec.id} className="relative overflow-hidden border-l-4 hover:shadow-md transition-shadow"
                            style={{ borderLeftColor: rec.confidence_score >= 0.8 ? "#22c55e" : rec.confidence_score >= 0.5 ? "#eab308" : "#ef4444" }}>
                            <CardContent className="p-4">
                              <div className="flex items-start gap-2">
                                <Lightbulb className="h-4 w-4 text-green-600 mt-0.5 shrink-0" />
                                <div className="min-w-0 flex-1">
                                  <div className="flex flex-wrap items-center gap-1.5 mb-1">
                                    <span className="font-semibold text-sm">{rec.title}</span>
                                    <Badge variant="outline" className="text-[10px] capitalize bg-blue-50 text-blue-700 border-blue-200">{rec.recommendation_type}</Badge>
                                  </div>

                                  <div className="flex flex-wrap gap-1.5 mb-2">
                                    <Badge variant="outline" className={`text-[10px] ${getConfidenceColor(rec.confidence_score)}`}>
                                      {getConfidenceLabel(rec.confidence_score)}
                                    </Badge>
                                    <Badge variant="outline" className={`text-[10px] ${
                                      rec.uncertainty_level === "LOW" ? "bg-green-50 text-green-700 border-green-200" :
                                      rec.uncertainty_level === "MEDIUM" ? "bg-yellow-50 text-yellow-700 border-yellow-200" :
                                      "bg-red-50 text-red-700 border-red-200"
                                    }`}>U:{rec.uncertainty_level}</Badge>
                                    <Badge variant="outline" className={`text-[10px] ${
                                      rec.validation_status === "VALID" ? "bg-green-50 text-green-700 border-green-200" :
                                      rec.validation_status === "REVIEW_REQUIRED" ? "bg-yellow-50 text-yellow-700 border-yellow-200" :
                                      "bg-red-50 text-red-700 border-red-200"
                                    }`}>{rec.validation_status}</Badge>
                                  </div>

                                  <div className="text-xs text-muted-foreground mb-2">{rec.description}</div>

                                  <ExpandableSection title="WHY this choice" icon={Info} defaultOpen={true}>
                                    <p className="text-xs text-muted-foreground">{rec.scientific_explanation}</p>
                                  </ExpandableSection>

                                  <ExpandableSection title="Evidence & Sources" icon={BookOpen}>
                                    {rec.scientific_source && (
                                      <p className="flex items-center gap-1 text-xs text-purple-600">
                                        <ExternalLink className="h-3 w-3" /> {rec.scientific_source}
                                      </p>
                                    )}
                                    {rec.source_chunk && (
                                      <div className="mt-2 rounded-lg bg-gray-50 p-2">
                                        <p className="text-[10px] font-medium text-gray-700">Retrieved Chunk</p>
                                        <p className="mt-0.5 text-[10px] text-muted-foreground">{rec.source_chunk}</p>
                                      </div>
                                    )}
                                  </ExpandableSection>

                                  <ExpandableSection title={`Confidence: ${(rec.confidence_score * 100).toFixed(0)}%`} icon={BarChart3}>
                                    <Progress value={rec.confidence_score * 100} className="h-1.5" indicatorClassName="bg-green-500" />
                                    <p className="mt-1 text-[10px] text-muted-foreground">Based on LLM certainty and supporting evidence</p>
                                  </ExpandableSection>

                                  {limitations.length > 0 && (
                                    <ExpandableSection title="Limitations" icon={AlertCircle}>
                                      <ul className="list-inside list-disc space-y-0.5">
                                        {limitations.map((lim: string, i: number) => (
                                          <li key={i} className="text-xs text-muted-foreground">{lim}</li>
                                        ))}
                                      </ul>
                                    </ExpandableSection>
                                  )}
                                </div>
                              </div>
                            </CardContent>
                          </Card>
                        )
                      })}
                    </div>
                  </div>
                )
              })
            })()
          ) : (
            <div className="flex flex-col items-center py-12 text-center">
              <Lightbulb className="mb-3 h-10 w-10 text-gray-300" />
              <p className="text-sm text-muted-foreground">No recommendations generated yet</p>
            </div>
          )}
        </div>
      )}

      {activeTab === "trace" && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Decision Trace — Scientific Audit Trail</CardTitle>
            <CardDescription>Complete traceability from PDF upload to final recommendation</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="relative ml-4 space-y-0">
              <div className="absolute left-[7px] top-2 h-[92%] w-0.5 bg-green-200" />
              {[
                { step: 1, name: "PDF Upload", icon: Upload, data: `File: ${analysis.pdf_filename}` },
                { step: 2, name: "Chemical Extraction", icon: Search, data: `${analysis.chemicals?.length || 0} chemicals detected` },
                { step: 3, name: "Risk Scoring", icon: BarChart3, data: `Score: ${analysis.overall_green_score?.toFixed(1) || "—"}/100` },
                { step: 4, name: "RAG Retrieval", icon: BookOpen, data: "Knowledge base queried for relevant context" },
                { step: 5, name: "LLM Reasoning", icon: Lightbulb, data: `${analysis.recommendations?.length || 0} recommendations generated` },
                { step: 6, name: "Recommendation", icon: FileText, data: "Validated by scientific validation layer" },
                { step: 7, name: "Human Validation", icon: Shield, data: analysis.human_decision ? `Decision: ${analysis.human_decision}` : "Awaiting" },
              ].map((item) => (
                <div key={item.step} className="relative flex gap-4 pb-8">
                  <div className="relative z-10 flex h-[15px] w-[15px] items-center justify-center rounded-full bg-green-500 ring-4 ring-white">
                    <span className="text-[8px] font-bold text-white">{item.step}</span>
                  </div>
                  <div className="flex-1 rounded-lg border bg-white p-3">
                    <div className="flex items-center gap-2">
                      <item.icon className="h-4 w-4 text-green-600" />
                      <span className="text-sm font-medium">{item.name}</span>
                    </div>
                    <p className="mt-1 text-xs text-muted-foreground">{item.data}</p>
                  </div>
                </div>
              ))}
            </div>

            {analysis.audit_trail && analysis.audit_trail.length > 0 && (
              <div className="mt-6">
                <h3 className="mb-3 text-sm font-medium">Detailed Audit Log</h3>
                <div className="space-y-2">
                  {analysis.audit_trail.map((entry: any, i: number) => (
                    <ExpandableSection
                      key={i}
                      title={`Step ${entry.step_order}: ${entry.step_name}`}
                      icon={GitBranch}
                    >
                      <div className="space-y-2 text-xs">
                        <div>
                          <span className="font-medium">Input:</span>
                          <pre className="mt-1 overflow-auto rounded bg-gray-50 p-2 text-[10px]">
                            {entry.input_data || "—"}
                          </pre>
                        </div>
                        <div>
                          <span className="font-medium">Output:</span>
                          <pre className="mt-1 overflow-auto rounded bg-gray-50 p-2 text-[10px]">
                            {entry.output_data || "—"}
                          </pre>
                        </div>
                      </div>
                    </ExpandableSection>
                  ))}
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {activeTab === "validation" && (
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Human-in-the-Loop Validation</CardTitle>
              <CardDescription>
                Review AI recommendations with full XAI evidence. Approve, reject, or edit.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {decision ? (
                <div className="rounded-lg border p-6 text-center">
                  <div className="mb-3 flex justify-center">
                    {decision === "approved" ? (
                      <CheckCircle2 className="h-12 w-12 text-green-500" />
                    ) : (
                      <XCircle className="h-12 w-12 text-red-500" />
                    )}
                  </div>
                  <p className="text-lg font-semibold">
                    {decision === "approved" ? "Approved" : "Rejected"}
                  </p>
                  {analysis.decision_notes && (
                    <p className="mt-2 text-sm text-muted-foreground">{analysis.decision_notes}</p>
                  )}
                  {reportUrl ? (
                    <Button className="mt-4" onClick={() => window.open(reportUrl, "_blank")}>
                      <Download className="mr-2 h-4 w-4" /> Download Report
                    </Button>
                  ) : (
                    <Button className="mt-4" variant="outline" onClick={handleGenerateReport}>
                      <Download className="mr-2 h-4 w-4" /> Generate Final Report
                    </Button>
                  )}
                </div>
              ) : (
                <>
                  <div className="mb-4">
                    <h3 className="mb-2 text-sm font-medium">Review Recommendations with Evidence</h3>
                    <div className="space-y-2">
                      {analysis.recommendations?.map((rec: any) => (
                        <div key={rec.id} className="rounded-lg border p-3">
                          <div className="flex items-start gap-3">
                            <input type="checkbox" className="mt-1" defaultChecked />
                            <div className="min-w-0 flex-1">
                              <p className="text-sm font-medium">{rec.title}</p>
                              <div className="mt-1 flex flex-wrap gap-2">
                                <Badge variant="outline" className="text-[10px]">
                                  {rec.recommendation_type}
                                </Badge>
                                <Badge variant="outline" className={`text-[10px] ${getConfidenceColor(rec.confidence_score)}`}>
                                  Conf: {getConfidenceLabel(rec.confidence_score)}
                                </Badge>
                                <Badge variant="outline" className={`text-[10px] ${
                                  rec.validation_status === "VALID" ? "bg-green-50 text-green-700" : "bg-yellow-50 text-yellow-700"
                                }`}>
                                  {rec.validation_status}
                                </Badge>
                              </div>
                              <p className="mt-1 text-xs text-muted-foreground line-clamp-2">{rec.scientific_explanation}</p>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                  <div>
                    <label className="text-sm font-medium">Reviewer Notes</label>
                    <textarea
                      value={notes}
                      onChange={(e) => setNotes(e.target.value)}
                      className="mt-1 block w-full rounded-md border border-gray-200 bg-white px-3 py-2 text-sm shadow-sm focus:border-green-500 focus:outline-none focus:ring-1 focus:ring-green-500"
                      rows={3}
                      placeholder="Add any notes about your decision..."
                    />
                  </div>
                  <div className="flex gap-3">
                    <Button onClick={() => handleValidate("approved")} className="flex-1 bg-green-600 hover:bg-green-700">
                      <CheckCircle2 className="mr-2 h-4 w-4" /> Approve All
                    </Button>
                    <Button onClick={() => handleValidate("rejected")} variant="outline" className="flex-1 border-red-200 text-red-600 hover:bg-red-50">
                      <XCircle className="mr-2 h-4 w-4" /> Reject All
                    </Button>
                  </div>
                </>
              )}
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
