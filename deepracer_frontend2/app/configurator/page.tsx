"use client"

import { useState } from "react"
import { useRouter, useSearchParams } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { mockModels, mockCars, f1Track } from "@/lib/mock-data"

export default function ConfiguratorPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const [step, setStep] = useState(1)
  const [selectedModel, setSelectedModel] = useState(searchParams.get("modelId") || "")
  const [selectedCar, setSelectedCar] = useState("")
  const [selectedMode, setSelectedMode] = useState<"training" | "evaluation">("evaluation")

  const model = mockModels.find((m) => m.id === selectedModel)
  const car = mockCars.find((c) => c.id === selectedCar)

  const handleStartSimulation = () => {
    if (selectedModel && selectedCar) {
      router.push(`/visualizer?modelId=${selectedModel}&carId=${selectedCar}&mode=${selectedMode}`)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-950/50 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <h1 className="text-2xl font-bold text-white">Simulation Configurator</h1>
          <p className="text-slate-400 text-sm mt-1">Step {step} of 3: Configure your simulation</p>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-12">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Steps */}
          <div className="lg:col-span-2 space-y-6">
            {/* Step 1: Model Selection */}
            <Card className="bg-slate-900 border-slate-700">
              <CardHeader>
                <CardTitle className="text-white">Step 1: Select Model</CardTitle>
                <CardDescription>Choose a trained DeepRacer model</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 gap-3">
                  {mockModels.map((m) => (
                    <button
                      key={m.id}
                      onClick={() => {
                        setSelectedModel(m.id)
                        setStep(2)
                      }}
                      className={`p-4 rounded-lg border-2 transition-all text-left ${
                        selectedModel === m.id
                          ? "border-orange-500 bg-orange-500/10"
                          : "border-slate-700 bg-slate-800 hover:border-slate-600"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="font-semibold text-white">{m.name}</p>
                          <p className="text-sm text-slate-400">
                            {m.algorithm} • {m.trainingStats.episodesTrained} episodes
                          </p>
                        </div>
                        <Badge className="bg-orange-500/20 text-orange-300">{m.algorithm}</Badge>
                      </div>
                    </button>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Step 2: Car Selection */}
            {step >= 2 && (
              <Card className="bg-slate-900 border-slate-700">
                <CardHeader>
                  <CardTitle className="text-white">Step 2: Select Car</CardTitle>
                  <CardDescription>Choose a car configuration</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    {mockCars.map((c) => (
                      <button
                        key={c.id}
                        onClick={() => {
                          setSelectedCar(c.id)
                          setStep(3)
                        }}
                        className={`p-4 rounded-lg border-2 transition-all ${
                          selectedCar === c.id
                            ? "border-teal-500 bg-teal-500/10"
                            : "border-slate-700 bg-slate-800 hover:border-slate-600"
                        }`}
                      >
                        <div className="w-12 h-12 rounded mb-3" style={{ backgroundColor: c.color }}></div>
                        <p className="font-semibold text-white text-sm">{c.name}</p>
                        <p className="text-xs text-slate-400 mt-1">{c.topSpeed}m/s top speed</p>
                      </button>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Step 3: Mode Selection */}
            {step >= 3 && (
              <Card className="bg-slate-900 border-slate-700">
                <CardHeader>
                  <CardTitle className="text-white">Step 3: Select Mode</CardTitle>
                  <CardDescription>Choose simulation mode</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 gap-4">
                    <button
                      onClick={() => setSelectedMode("training")}
                      className={`p-4 rounded-lg border-2 transition-all ${
                        selectedMode === "training"
                          ? "border-orange-500 bg-orange-500/10"
                          : "border-slate-700 bg-slate-800 hover:border-slate-600"
                      }`}
                    >
                      <p className="font-semibold text-white">Training</p>
                      <p className="text-xs text-slate-400 mt-1">Continuous learning mode</p>
                    </button>
                    <button
                      onClick={() => setSelectedMode("evaluation")}
                      className={`p-4 rounded-lg border-2 transition-all ${
                        selectedMode === "evaluation"
                          ? "border-teal-500 bg-teal-500/10"
                          : "border-slate-700 bg-slate-800 hover:border-slate-600"
                      }`}
                    >
                      <p className="font-semibold text-white">Evaluation</p>
                      <p className="text-xs text-slate-400 mt-1">Test trained model</p>
                    </button>
                  </div>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Preview Sidebar */}
          <div className="space-y-6">
            <Card className="bg-slate-900 border-slate-700 sticky top-20">
              <CardHeader>
                <CardTitle className="text-white text-lg">Preview</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide mb-2">Model</p>
                  <p className="text-white font-semibold">{model?.name || "Not selected"}</p>
                </div>
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide mb-2">Car</p>
                  <div className="flex items-center gap-2">
                    {car && <div className="w-6 h-6 rounded" style={{ backgroundColor: car.color }}></div>}
                    <p className="text-white font-semibold">{car?.name || "Not selected"}</p>
                  </div>
                </div>
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide mb-2">Mode</p>
                  <Badge
                    className={
                      selectedMode === "training" ? "bg-orange-500/20 text-orange-300" : "bg-teal-500/20 text-teal-300"
                    }
                  >
                    {selectedMode.charAt(0).toUpperCase() + selectedMode.slice(1)}
                  </Badge>
                </div>
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide mb-2">Track</p>
                  <p className="text-white font-semibold">{f1Track.name}</p>
                </div>

                <Button
                  onClick={handleStartSimulation}
                  disabled={!selectedModel || !selectedCar}
                  className="w-full bg-orange-600 hover:bg-orange-700 text-white disabled:opacity-50 disabled:cursor-not-allowed mt-6"
                >
                  Start Simulation
                </Button>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>
    </div>
  )
}
