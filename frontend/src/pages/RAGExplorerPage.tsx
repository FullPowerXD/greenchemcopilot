import { useEffect, useState } from "react"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { api } from "@/lib/api"
import { formatDate } from "@/lib/utils"
import { BookOpen, Search, FileText, Database, ChevronRight, ExternalLink, Loader2 } from "lucide-react"

export default function RAGExplorerPage() {
  const [docs, setDocs] = useState<any[]>([])
  const [stats, setStats] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [selectedDoc, setSelectedDoc] = useState<any>(null)
  const [docChunks, setDocChunks] = useState<any[]>([])
  const [chunksLoading, setChunksLoading] = useState(false)
  const [searchQuery, setSearchQuery] = useState("")
  const [searchResults, setSearchResults] = useState<any[] | null>(null)

  useEffect(() => {
    Promise.all([
      api.listKnowledge(),
      api.getKnowledgeStats().catch(() => null),
    ]).then(([d, s]) => {
      setDocs(d)
      setStats(s)
      setLoading(false)
    })
  }, [])

  useEffect(() => {
    if (selectedDoc) {
      setChunksLoading(true)
      api.getKnowledgeChunks(selectedDoc.id)
        .then(setDocChunks)
        .catch(() => setDocChunks([]))
        .finally(() => setChunksLoading(false))
    } else {
      setDocChunks([])
    }
  }, [selectedDoc])

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">RAG Source Explorer</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Inspect knowledge base sources, document chunks, and embedding data
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Total Documents</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <Database className="h-5 w-5 text-purple-600" />
              <span className="text-2xl font-bold">{stats?.total_documents || 0}</span>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Total Chunks</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <FileText className="h-5 w-5 text-green-600" />
              <span className="text-2xl font-bold">{stats?.total_chunks || 0}</span>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Vector DB Status</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <Database className="h-5 w-5 text-blue-600" />
              <span className="text-sm font-medium text-green-600">ChromaDB Active</span>
            </div>
          </CardContent>
        </Card>
      </div>

      {selectedDoc && (
        <div className="text-xs text-muted-foreground">
          {chunksLoading ? "Loading chunks..." : `${docChunks.length} chunks loaded`}
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-1">
          <Card>
            <CardHeader>
              <CardTitle>Document Sources</CardTitle>
              <CardDescription>Click a document to explore its chunks</CardDescription>
            </CardHeader>
            <CardContent>
              {loading ? (
                <Loader2 className="h-5 w-5 animate-spin text-gray-400" />
              ) : docs.length === 0 ? (
                <p className="text-sm text-muted-foreground">No documents uploaded yet</p>
              ) : (
                <div className="space-y-2">
                  {docs.map((doc) => (
                    <button
                      key={doc.id}
                      onClick={() => setSelectedDoc(doc)}
                      className={`w-full rounded-lg border p-3 text-left transition-colors hover:bg-gray-50 ${
                        selectedDoc?.id === doc.id ? "border-green-500 bg-green-50" : ""
                      }`}
                    >
                      <div className="flex items-center gap-2">
                        <FileText className="h-4 w-4 shrink-0 text-red-500" />
                        <span className="text-sm font-medium truncate">{doc.filename}</span>
                      </div>
                      <div className="mt-1 flex items-center gap-2 text-xs text-muted-foreground">
                        <Badge variant="outline" className="text-[10px]">{doc.document_type}</Badge>
                        <span>{doc.chunk_count} chunks</span>
                        <ChevronRight className="h-3 w-3 ml-auto" />
                      </div>
                    </button>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        <div className="lg:col-span-2">
          {selectedDoc ? (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <FileText className="h-5 w-5 text-red-500" />
                  {selectedDoc.filename}
                </CardTitle>
                <CardDescription>
                  {selectedDoc.chunk_count} chunks · Uploaded {formatDate(selectedDoc.created_at)}
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="mb-4">
                  <div className="relative">
                    <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
                    <input
                      type="text"
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      className="w-full rounded-md border border-gray-200 bg-white py-2 pl-10 pr-4 text-sm shadow-sm focus:border-green-500 focus:outline-none focus:ring-1 focus:ring-green-500"
                      placeholder="Search within this document..."
                    />
                  </div>
                </div>

                <div className="space-y-2">
                  {docChunks.length > 0 ? docChunks.map((chunk: any, i: number) => (
                    <div key={i} className="rounded-lg border p-3 transition-colors hover:bg-gray-50">
                      <div className="flex items-center gap-2">
                        <BookOpen className="h-4 w-4 text-purple-500" />
                        <span className="text-xs font-medium text-purple-700">Chunk #{chunk.chunk_index + 1}</span>
                        <Badge variant="outline" className="text-[10px] ml-auto">
                          Embedding dim: 384
                        </Badge>
                      </div>
                      <p className="mt-2 text-xs text-muted-foreground line-clamp-3">
                        {chunk.content}
                      </p>
                      <div className="mt-2 flex items-center gap-2 text-[10px] text-muted-foreground">
                        <Database className="h-3 w-3" />
                        <span>ChromaDB vector ID: doc_{selectedDoc.id}_chunk_{chunk.chunk_index}</span>
                      </div>
                    </div>
                  )) : (
                    <p className="text-sm text-muted-foreground py-4 text-center">No chunk data available</p>
                  )}
                </div>
              </CardContent>
            </Card>
          ) : (
            <Card>
              <CardContent className="flex flex-col items-center py-16 text-center">
                <Search className="mb-3 h-12 w-12 text-gray-300" />
                <p className="text-sm font-medium text-gray-500">Select a document to explore</p>
                <p className="text-xs text-muted-foreground">
                  Click a document from the left panel to inspect its chunks, embeddings, and content
                </p>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}
