import { useEffect, useState } from "react"
import { Link } from "react-router-dom"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { api } from "@/lib/api"
import { formatDate, getStatusColor } from "@/lib/utils"
import { FileText, Clock, BarChart3, FlaskConical, ArrowUpRight } from "lucide-react"

export default function HistoryPage() {
  const [analyses, setAnalyses] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.listAnalyses().then((a) => {
      setAnalyses(a)
      setLoading(false)
    })
  }, [])

  const validated = analyses.filter((a) => a.status === "validated").length
  const error = analyses.filter((a) => a.status === "error").length
  const pending = analyses.filter((a) => a.status !== "validated" && a.status !== "error").length

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Analysis History</h1>
        <p className="mt-1 text-sm text-muted-foreground">All past green chemistry analyses</p>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Total</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <BarChart3 className="h-5 w-5 text-blue-600" />
              <span className="text-2xl font-bold">{analyses.length}</span>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Validated</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <FlaskConical className="h-5 w-5 text-green-600" />
              <span className="text-2xl font-bold text-green-600">{validated}</span>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Pending</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <Clock className="h-5 w-5 text-orange-600" />
              <span className="text-2xl font-bold text-orange-600">{pending}</span>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>All Analyses</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="flex justify-center py-8">
              <div className="h-6 w-6 animate-spin rounded-full border-4 border-green-500 border-t-transparent" />
            </div>
          ) : analyses.length === 0 ? (
            <div className="flex flex-col items-center py-12 text-center">
              <FileText className="mb-3 h-10 w-10 text-gray-300" />
              <p className="text-sm font-medium text-gray-500">No analyses yet</p>
              <Link
                to="/upload"
                className="mt-3 inline-flex items-center gap-1 text-sm font-medium text-green-600 hover:text-green-700"
              >
                Upload your first PDF <ArrowUpRight className="h-3 w-3" />
              </Link>
            </div>
          ) : (
            <div className="space-y-2">
              {analyses.map((a) => (
                <Link
                  key={a.id}
                  to={`/analysis/${a.id}`}
                  className="flex items-center justify-between rounded-lg border p-4 transition-colors hover:bg-gray-50"
                >
                  <div className="flex items-center gap-3">
                    <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-gradient-to-br from-green-100 to-emerald-100">
                      <FileText className="h-4 w-4 text-green-700" />
                    </div>
                    <div>
                      <p className="text-sm font-medium">{a.title}</p>
                      <p className="text-xs text-muted-foreground">{formatDate(a.created_at)}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    {a.overall_green_score != null && (
                      <div className="text-right">
                        <Progress value={a.overall_green_score} className="h-1.5 w-16" indicatorClassName="bg-green-500" />
                        <p className="mt-1 text-xs font-medium text-green-600">{a.overall_green_score}</p>
                      </div>
                    )}
                    <Badge variant="outline" className={getStatusColor(a.status)}>
                      {a.status}
                    </Badge>
                    <ArrowUpRight className="h-4 w-4 text-gray-300" />
                  </div>
                </Link>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
