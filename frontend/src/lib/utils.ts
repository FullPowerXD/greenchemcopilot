import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  })
}

export function getStatusColor(status: string): string {
  const map: Record<string, string> = {
    uploaded: "bg-blue-100 text-blue-800",
    extracting: "bg-yellow-100 text-yellow-800",
    extracting_chemicals: "bg-yellow-100 text-yellow-800",
    rag_query: "bg-purple-100 text-purple-800",
    generating_recommendations: "bg-indigo-100 text-indigo-800",
    awaiting_validation: "bg-orange-100 text-orange-800",
    validated: "bg-green-100 text-green-800",
    error: "bg-red-100 text-red-800",
  }
  return map[status] || "bg-gray-100 text-gray-800"
}

export function getRiskColor(level: string): string {
  const map: Record<string, string> = {
    low: "text-green-600 bg-green-50 border-green-200",
    medium: "text-yellow-600 bg-yellow-50 border-yellow-200",
    high: "text-red-600 bg-red-50 border-red-200",
  }
  return map[level] || "text-gray-600 bg-gray-50 border-gray-200"
}

export function getConfidenceLabel(score: number): string {
  if (score >= 0.8) return "HIGH"
  if (score >= 0.5) return "MEDIUM"
  return "LOW"
}

export function getConfidenceColor(score: number): string {
  if (score >= 0.8) return "text-green-600 bg-green-50"
  if (score >= 0.5) return "text-yellow-600 bg-yellow-50"
  return "text-red-600 bg-red-50"
}
