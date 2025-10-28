"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { ModelCard } from "@/components/model-card"
import { mockModels } from "@/lib/mock-data"
import { useRouter } from "next/navigation"

export default function DashboardPage() {
  const router = useRouter()
  const [models] = useState(mockModels)

  const handleViewDetails = (modelId: string) => {
    // Could show a modal or navigate to details page
    alert(`Viewing details for model: ${modelId}`)
  }

  const handleRunSimulation = (modelId: string) => {
    router.push(`/configurator?modelId=${modelId}`)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-950/50 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-white">DeepRacer Simulator</h1>
            <p className="text-slate-400 text-sm mt-1">2D F1-Style Training Visualizer</p>
          </div>
          <Button className="bg-orange-600 hover:bg-orange-700 text-white">+ Add Model</Button>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-12">
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-white mb-2">Available Models</h2>
          <p className="text-slate-400">Select a model to run a simulation or view training details</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {models.map((model) => (
            <ModelCard
              key={model.id}
              model={model}
              onViewDetails={handleViewDetails}
              onRunSimulation={handleRunSimulation}
            />
          ))}
        </div>
      </main>
    </div>
  )
}
