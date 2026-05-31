import { useEffect, useState } from "react"
import { Link } from "react-router-dom"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { api } from "@/lib/api"
import { formatDate, getStatusColor } from "@/lib/utils"
import {
  BarChart3, FileText, TrendingUp, Shield, ArrowUpRight, AlertTriangle,
  Beaker, BookOpen, FlaskConical, ThumbsUp, ThumbsDown, Activity,
} from "lucide-react"

export default function Dashboard() {
  const [analyses, setAnalyses] = useState<any[]>([])
  const [knowledgeStats, setKnowledgeStats] = useState<any>(null)
  const [historical, setHistorical] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.listAnalyses(),
      api.getKnowledgeStats().catch(() => null),
      api.getHistoricalAnalytics().catch(() => null),
    ]).then(([a, k, h]) => {
      setAnalyses(a)
      setKnowledgeStats(k)
      setHistorical(h)
      setLoading(false)
    })
  }, [])

  const validatedCount = analyses.filter((a) => a.status === "validated").length
  const avgScore = analyses.length > 0
    ? Math.round(analyses.reduce((s, a) => s + (a.overall_green_score || 0), 0) / analyses.length)
    : 0

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Green chemistry analysis overview · InNOChem Compliant v2.0
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Total Analyses</CardTitle>
            <BarChart3 className="h-4 w-4 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{analyses.length}</div>
            <p className="text-xs text-muted-foreground">All time analyses</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Validated</CardTitle>
            <Shield className="h-4 w-4 text-blue-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{validatedCount}</div>
            <p className="text-xs text-muted-foreground">Human-approved analyses</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Avg Green Score</CardTitle>
            <TrendingUp className="h-4 w-4 text-emerald-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{avgScore}</div>
            <Progress value={avgScore} className="mt-2" indicatorClassName="bg-green-500" />
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Approval Rate</CardTitle>
            <ThumbsUp className="h-4 w-4 text-emerald-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{historical?.approval_rate || 0}%</div>
            <p className="text-xs text-muted-foreground">Of {historical?.total_feedback_entries || 0} feedback entries</p>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Recent Analyses</CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <p className="text-sm text-muted-foreground">Loading...</p>
            ) : analyses.length === 0 ? (
              <div className="flex flex-col items-center py-8 text-center">
                <FlaskConical className="mb-3 h-8 w-8 text-gray-300" />
                <p className="text-sm text-muted-foreground">No analyses yet</p>
                <Link to="/upload" className="mt-3 inline-flex items-center gap-1 text-sm font-medium text-green-600 hover:text-green-700">
                  Upload your first PDF <ArrowUpRight className="h-3 w-3" />
                </Link>
              </div>
            ) : (
              <div className="space-y-3">
                {analyses.slice(0, 5).map((a) => (
                  <Link
                    key={a.id}
                    to={`/analysis/${a.id}`}
                    className="flex items-center justify-between rounded-lg border p-3 transition-colors hover:bg-gray-50"
                  >
                    <div className="flex items-center gap-3">
                      <FileText className="h-4 w-4 text-gray-400" />
                      <div>
                        <p className="text-sm font-medium">{a.title}</p>
                        <p className="text-xs text-muted-foreground">{formatDate(a.created_at)}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-3">
                      {a.overall_green_score != null && (
                        <span className="text-sm font-semibold text-green-600">{a.overall_green_score}</span>
                      )}
                      <Badge variant="outline" className={getStatusColor(a.status)}>
                        {a.status}
                      </Badge>
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Most Common Chemicals</CardTitle>
            </CardHeader>
            <CardContent>
              {historical?.most_common_chemicals?.length > 0 ? (
                <div className="space-y-2">
                  {historical.most_common_chemicals.slice(0, 5).map((chem: any, i: number) => (
                    <div key={i} className="flex items-center gap-2 text-sm">
                      <Beaker className="h-3 w-3 text-gray-400" />
                      <span className="flex-1">{chem.name}</span>
                      <span className="font-medium">{chem.count}x</span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">No data yet</p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Quick Actions</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Link to="/upload" className="flex items-center gap-4 rounded-lg border p-4 transition-colors hover:bg-green-50">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-green-100">
                  <Beaker className="h-5 w-5 text-green-600" />
                </div>
                <div>
                  <p className="text-sm font-medium">Upload Experiment PDF</p>
                  <p className="text-xs text-muted-foreground">Analyze chemicals and get green recommendations</p>
                </div>
                <ArrowUpRight className="ml-auto h-4 w-4 text-gray-400" />
              </Link>
              <Link to="/rag-explorer" className="flex items-center gap-4 rounded-lg border p-4 transition-colors hover:bg-purple-50">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-purple-100">
                  <Activity className="h-5 w-5 text-purple-600" />
                </div>
                <div>
                  <p className="text-sm font-medium">RAG Source Explorer</p>
                  <p className="text-xs text-muted-foreground">Inspect knowledge base documents and chunks</p>
                </div>
                <ArrowUpRight className="ml-auto h-4 w-4 text-gray-400" />
              </Link>
              <Link to="/analytics" className="flex items-center gap-4 rounded-lg border p-4 transition-colors hover:bg-blue-50">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-100">
                  <BarChart3 className="h-5 w-5 text-blue-600" />
                </div>
                <div>
                  <p className="text-sm font-medium">Historical Analytics</p>
                  <p className="text-xs text-muted-foreground">View trends, rates, and statistics</p>
                </div>
                <ArrowUpRight className="ml-auto h-4 w-4 text-gray-400" />
              </Link>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
