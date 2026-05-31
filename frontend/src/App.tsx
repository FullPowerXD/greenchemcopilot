import { BrowserRouter, Routes, Route } from "react-router-dom"
import Layout from "@/components/Layout"
import DashboardPage from "@/pages/DashboardPage"
import UploadPage from "@/pages/UploadPage"
import AnalysisPage from "@/pages/AnalysisPage"
import KnowledgePage from "@/pages/KnowledgePage"
import HistoryPage from "@/pages/HistoryPage"
import RAGExplorerPage from "@/pages/RAGExplorerPage"
import AnalyticsPage from "@/pages/AnalyticsPage"

export default function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/upload" element={<UploadPage />} />
          <Route path="/analysis/:id" element={<AnalysisPage />} />
          <Route path="/knowledge" element={<KnowledgePage />} />
          <Route path="/history" element={<HistoryPage />} />
          <Route path="/rag-explorer" element={<RAGExplorerPage />} />
          <Route path="/analytics" element={<AnalyticsPage />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}
