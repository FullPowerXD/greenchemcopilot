import { useState, useRef } from "react"
import { useNavigate } from "react-router-dom"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { api } from "@/lib/api"
import { Upload, FileText, Loader2, CheckCircle2, FlaskConical } from "lucide-react"

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null)
  const [title, setTitle] = useState("")
  const [uploading, setUploading] = useState(false)
  const [status, setStatus] = useState<string | null>(null)
  const [resultId, setResultId] = useState<number | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const navigate = useNavigate()

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    const f = e.dataTransfer.files[0]
    if (f && f.type === "application/pdf") {
      setFile(f)
      setTitle(f.name.replace(".pdf", ""))
    }
  }

  const handleUpload = async () => {
    if (!file) return
    setUploading(true)
    setStatus("Uploading and extracting text...")
    try {
      const formData = new FormData()
      formData.append("file", file)
      formData.append("title", title || file.name)
      const result = await api.uploadAnalysis(formData)
      setResultId(result.id)
      setStatus("Analysis complete! Redirecting...")
      setTimeout(() => navigate(`/analysis/${result.id}`), 1500)
    } catch (err: any) {
      setStatus(`Error: ${err.message}`)
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="mx-auto max-w-2xl space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">New Analysis</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Upload a chemistry experiment PDF for green chemistry analysis
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Upload PDF</CardTitle>
          <CardDescription>
            Drag and drop your chemistry experiment PDF, or click to browse
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {!file ? (
            <div
              onDrop={handleDrop}
              onDragOver={(e) => e.preventDefault()}
              onClick={() => fileInputRef.current?.click()}
              className="flex cursor-pointer flex-col items-center gap-3 rounded-lg border-2 border-dashed p-12 transition-colors hover:border-green-400 hover:bg-green-50/50"
            >
              <Upload className="h-10 w-10 text-gray-400" />
              <div className="text-center">
                <p className="text-sm font-medium">Drop PDF here or click to browse</p>
                <p className="text-xs text-muted-foreground">PDF files only</p>
              </div>
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf"
                className="hidden"
                onChange={(e) => {
                  const f = e.target.files?.[0]
                  if (f) {
                    setFile(f)
                    setTitle(f.name.replace(".pdf", ""))
                  }
                }}
              />
            </div>
          ) : (
            <div className="flex items-center gap-4 rounded-lg border bg-gray-50 p-4">
              <FileText className="h-8 w-8 text-green-600" />
              <div className="flex-1">
                <p className="text-sm font-medium">{file.name}</p>
                <p className="text-xs text-muted-foreground">
                  {(file.size / 1024).toFixed(1)} KB
                </p>
              </div>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => {
                  setFile(null)
                  setStatus(null)
                }}
              >
                Remove
              </Button>
            </div>
          )}

          {file && (
            <>
              <div>
                <label className="text-sm font-medium">Analysis Title</label>
                <input
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  className="mt-1 block w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                  placeholder="My Experiment"
                />
              </div>

              <Button onClick={handleUpload} disabled={uploading} className="w-full">
                {uploading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Processing...
                  </>
                ) : (
                  <>
                    <FlaskConical className="mr-2 h-4 w-4" />
                    Analyze with GreenChem Copilot
                  </>
                )}
              </Button>
            </>
          )}

          {status && (
            <div className="flex items-center gap-2 rounded-lg border bg-blue-50 p-3 text-sm text-blue-700">
              {uploading ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <CheckCircle2 className="h-4 w-4 text-green-600" />
              )}
              {status}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
