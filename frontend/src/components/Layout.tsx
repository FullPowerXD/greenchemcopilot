import { useState } from "react"
import { Link, useLocation } from "react-router-dom"
import { cn } from "@/lib/utils"
import {
  Atom,
  Upload,
  BarChart3,
  BookOpen,
  History,
  Menu,
  X,
  FlaskConical,
  GitBranch,
  Search,
  TrendingUp,
} from "lucide-react"

const navItems = [
  { path: "/", label: "Dashboard", icon: BarChart3 },
  { path: "/upload", label: "New Analysis", icon: Upload },
  { path: "/history", label: "History", icon: History },
  { path: "/knowledge", label: "Knowledge Base", icon: BookOpen },
  { path: "/rag-explorer", label: "RAG Explorer", icon: Search },
  { path: "/analytics", label: "Analytics", icon: TrendingUp },
]

export default function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation()
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="fixed top-0 z-50 w-full border-b bg-white/80 backdrop-blur-lg">
        <div className="flex h-16 items-center px-4 lg:px-8">
          <button
            className="mr-4 lg:hidden"
            onClick={() => setSidebarOpen(!sidebarOpen)}
          >
            {sidebarOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
          </button>
          <Link to="/" className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-green-500 to-emerald-700">
              <FlaskConical className="h-4 w-4 text-white" />
            </div>
            <span className="text-lg font-bold text-gray-900">GreenChem Copilot</span>
          </Link>
          <div className="ml-auto flex items-center gap-4">
            <span className="hidden text-sm text-muted-foreground sm:block">
              v2.0 · InNOChem Compliant
            </span>
          </div>
        </div>
      </nav>

      <aside
        className={cn(
          "fixed left-0 top-16 z-40 h-[calc(100vh-4rem)] w-64 border-r bg-white transition-transform lg:translate-x-0",
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        )}
      >
        <nav className="space-y-1 p-4">
          {navItems.map((item) => {
            const Icon = item.icon
            const active = location.pathname === item.path
            return (
              <Link
                key={item.path}
                to={item.path}
                onClick={() => setSidebarOpen(false)}
                className={cn(
                  "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors",
                  active
                    ? "bg-green-50 text-green-700"
                    : "text-gray-600 hover:bg-gray-100 hover:text-gray-900"
                )}
              >
                <Icon className="h-4 w-4" />
                {item.label}
              </Link>
            )
          })}
        </nav>
        <div className="absolute bottom-0 left-0 right-0 border-t p-4">
          <div className="flex items-center gap-3 rounded-lg bg-gradient-to-r from-green-50 to-emerald-50 p-3">
            <Atom className="h-5 w-5 text-green-600" />
            <div>
              <p className="text-xs font-medium text-green-800">InNOChem Compliant</p>
              <p className="text-[10px] text-green-600">XAI + Traceability + Validation</p>
            </div>
          </div>
        </div>
      </aside>

      <main className={cn("pt-16 transition-all lg:pl-64")}>
        <div className="bg-amber-50 border-b border-amber-200 px-4 py-2 text-center text-xs text-amber-700 lg:px-8">
          ⚠ Proof of Concept — All metrics and scores are <strong>illustrative demos</strong> (see METHODOLOGY.md and DATA_SOURCES.md in project root).
        </div>
        <div className="p-4 lg:p-8">{children}</div>
        <div className="border-t px-4 pb-3 pt-4 text-center text-xs text-gray-400 lg:px-8">
          Developed by Rayan Abdelmoumen &amp; Najem Eddine Menzli
        </div>
      </main>
    </div>
  )
}
