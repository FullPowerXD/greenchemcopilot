import { useEffect, useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { api } from "@/lib/api"
import { BarChart3, TrendingUp, ThumbsUp, ThumbsDown, Beaker, Calendar, Activity, AlertTriangle } from "lucide-react"

export default function AnalyticsPage() {
  const [historical, setHistorical] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.getHistoricalAnalytics().then((h) => {
      setHistorical(h)
      setLoading(false)
    })
  }, [])

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-green-500 border-t-transparent" />
      </div>
    )
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Historical Analytics</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Comprehensive analysis of all green chemistry assessments
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Total Analyses</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <BarChart3 className="h-5 w-5 text-blue-600" />
              <span className="text-3xl font-bold">{historical?.total_analyses || 0}</span>
            </div>
            <p className="text-xs text-muted-foreground mt-1">All time</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Average Green Score</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <TrendingUp className="h-5 w-5 text-green-600" />
              <span className="text-3xl font-bold text-green-600">{historical?.average_green_score || 0}</span>
            </div>
            <Progress value={historical?.average_green_score || 0} className="mt-2" indicatorClassName="bg-green-500" />
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Approval Rate</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <ThumbsUp className="h-5 w-5 text-emerald-600" />
              <span className="text-3xl font-bold text-emerald-600">{historical?.approval_rate || 0}%</span>
            </div>
            <p className="text-xs text-muted-foreground mt-1">Human validation</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Rejection Rate</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <ThumbsDown className="h-5 w-5 text-red-600" />
              <span className="text-3xl font-bold text-red-600">{historical?.rejection_rate || 0}%</span>
            </div>
            <p className="text-xs text-muted-foreground mt-1">Recommendations rejected</p>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Most Common Chemicals</CardTitle>
          </CardHeader>
          <CardContent>
            {historical?.most_common_chemicals?.length > 0 ? (
              <div className="space-y-3">
                {historical.most_common_chemicals.map((chem: any, i: number) => {
                  const max = Math.max(...historical.most_common_chemicals.map((c: any) => c.count))
                  return (
                    <div key={i} className="flex items-center gap-3">
                      <Beaker className="h-4 w-4 shrink-0 text-gray-400" />
                      <span className="w-32 text-sm truncate">{chem.name}</span>
                      <div className="flex-1">
                        <Progress value={(chem.count / max) * 100} className="h-2" indicatorClassName="bg-green-500" />
                      </div>
                      <span className="text-sm font-medium w-8 text-right">{chem.count}</span>
                    </div>
                  )
                })}
              </div>
            ) : (
              <p className="text-sm text-muted-foreground">No chemical data available yet</p>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Monthly Trends</CardTitle>
          </CardHeader>
          <CardContent>
            {historical?.monthly_trends?.length > 0 ? (
              <div className="space-y-3">
                {historical.monthly_trends.map((month: any, i: number) => {
                  const max = Math.max(...historical.monthly_trends.map((m: any) => m.count))
                  return (
                    <div key={i} className="flex items-center gap-3">
                      <Calendar className="h-4 w-4 shrink-0 text-gray-400" />
                      <span className="w-20 text-sm">{month.period}</span>
                      <div className="flex-1">
                        <Progress value={max > 0 ? (month.count / max) * 100 : 0} className="h-2" indicatorClassName="bg-blue-500" />
                      </div>
                      <span className="text-sm font-medium w-8 text-right">{month.count}</span>
                    </div>
                  )
                })}
              </div>
            ) : (
              <p className="text-sm text-muted-foreground">No monthly data available yet</p>
            )}
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium">Feedback Analytics</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div>
                <div className="flex items-center justify-between text-sm">
                  <span>Total Feedback</span>
                  <span className="font-bold">{historical?.total_feedback_entries || 0}</span>
                </div>
              </div>
              <div>
                <div className="flex items-center justify-between text-sm">
                  <span>Validated Analyses</span>
                  <span className="font-bold">{historical?.validated_count || 0}</span>
                </div>
              </div>
              <div className="flex items-center gap-2 rounded-lg bg-green-50 p-3">
                <Activity className="h-4 w-4 text-green-600" />
                <span className="text-xs text-green-700">
                  Adaptive learning is tracking approval patterns for improved future recommendations
                </span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium">Risk Distribution</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex h-32 items-center justify-center gap-6">
              {["low", "medium", "high"].map((level) => {
                const key = `${level}_risk_count` as string
                const count = (historical as any)?.[key] || 0
                return (
                  <div key={level} className="flex flex-col items-center gap-1">
                    <div className={`h-16 w-8 rounded-full ${
                      level === "low" ? "bg-green-500" : level === "medium" ? "bg-yellow-500" : "bg-red-500"
                    }`} style={{ opacity: count > 0 ? 0.8 : 0.2 }} />
                    <span className="text-xs font-medium capitalize">{level}</span>
                    <span className="text-lg font-bold">{count}</span>
                  </div>
                )
              })}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium">System Status</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm">RAG Engine</span>
                <Badge className="bg-green-100 text-green-700">Active</Badge>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">ChromaDB</span>
                <Badge className="bg-green-100 text-green-700">Connected</Badge>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">LLM Service</span>
                <Badge className="bg-yellow-100 text-yellow-700">Configurable</Badge>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">SQLite</span>
                <Badge className="bg-green-100 text-green-700">Online</Badge>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">Validation Layer</span>
                <Badge className="bg-green-100 text-green-700">Active</Badge>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
