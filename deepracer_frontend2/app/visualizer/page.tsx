"use client"

import { useState, useEffect } from "react"
import { useSearchParams, useRouter } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { TrackVisualizer } from "@/components/track-visualizer"
import { mockModels, mockCars, f1Track, generateSimulationFrames, generateRewardHistory } from "@/lib/mock-data"
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts"

export default function VisualizerPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const [isRunning, setIsRunning] = useState(true)
  const [speed, setSpeed] = useState(1)
  const [showCheckpoints, setShowCheckpoints] = useState(false)

  const modelId = searchParams.get("modelId")
  const carId = searchParams.get("carId")
  const mode = (searchParams.get("mode") as "training" | "inference") || "inference"

  const model = mockModels.find((m) => m.id === modelId)
  const car = mockCars.find((c) => c.id === carId)

  const [currentStep, setCurrentStep] = useState(0)
  const [simulationFrames] = useState(() => generateSimulationFrames(f1Track, 500))
  const [rewardHistory] = useState(() => generateRewardHistory(500))
  const [highlightedCheckpoint, setHighlightedCheckpoint] = useState<number | undefined>()

  const totalSteps = simulationFrames.length
  const lapProgress = (currentStep / totalSteps) * 100
  const currentFrame = simulationFrames[currentStep]

  useEffect(() => {
    if (currentFrame?.checkpointReached !== undefined) {
      setHighlightedCheckpoint(currentFrame.checkpointReached)
    }
  }, [currentFrame])

  // Animation loop
  useEffect(() => {
    if (!isRunning) return

    const interval = setInterval(() => {
      setCurrentStep((prev) => {
        const next = prev + speed
        return next >= totalSteps ? 0 : next
      })
    }, 50 / speed)

    return () => clearInterval(interval)
  }, [isRunning, speed, totalSteps])

  if (!model || !car) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center">
        <div className="text-center">
          <p className="text-white text-lg mb-4">Invalid simulation configuration</p>
          <Button onClick={() => router.push("/")} className="bg-orange-600 hover:bg-orange-700">
            Back to Dashboard
          </Button>
        </div>
      </div>
    )
  }

  const chartData = rewardHistory.map((reward, idx) => ({
    step: idx,
    reward: Math.round(reward * 10) / 10,
  }))

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-950/50 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-white">Simulation Visualizer</h1>
            <p className="text-slate-400 text-sm mt-1">
              {model.name} • {car.name} • {mode === "training" ? "Training Mode" : "Evaluation Mode"}
            </p>
          </div>
          <Button
            variant="outline"
            onClick={() => router.push("/")}
            className="border-slate-600 text-slate-300 hover:bg-slate-800"
          >
            Back to Dashboard
          </Button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Main Visualization */}
          <div className="lg:col-span-3 space-y-6">
            {/* Track Canvas */}
            <Card className="bg-slate-900 border-slate-700 overflow-hidden">
              <CardHeader className="pb-3">
                <CardTitle className="text-white">{f1Track.name}</CardTitle>
              </CardHeader>
              <CardContent>
                <TrackVisualizer
                  track={f1Track}
                  carState={currentFrame?.carState}
                  carColor={car.color}
                  carWidth={car.width}
                  carLength={car.length}
                  showCheckpoints={showCheckpoints}
                  highlightedCheckpoint={highlightedCheckpoint}
                />
              </CardContent>
            </Card>

            {/* Controls */}
            <Card className="bg-slate-900 border-slate-700">
              <CardContent className="pt-6">
                <div className="flex flex-wrap items-center gap-4">
                  <Button
                    onClick={() => setIsRunning(!isRunning)}
                    className={isRunning ? "bg-red-600 hover:bg-red-700" : "bg-green-600 hover:bg-green-700"}
                  >
                    {isRunning ? "Pause" : "Resume"}
                  </Button>
                  <Button
                    variant="outline"
                    onClick={() => {
                      setCurrentStep(0)
                      setIsRunning(false)
                    }}
                    className="border-slate-600 text-slate-300 hover:bg-slate-800"
                  >
                    Restart
                  </Button>

                  <div className="flex items-center gap-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => setCurrentStep(Math.max(0, currentStep - 1))}
                      className="border-slate-600 text-slate-300 hover:bg-slate-800"
                    >
                      ← Step Back
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => setCurrentStep(Math.min(totalSteps - 1, currentStep + 1))}
                      className="border-slate-600 text-slate-300 hover:bg-slate-800"
                    >
                      Step Forward →
                    </Button>
                  </div>

                  <div className="flex items-center gap-2">
                    <span className="text-sm text-slate-400">Speed:</span>
                    {[1, 2, 4].map((s) => (
                      <Button
                        key={s}
                        size="sm"
                        variant={speed === s ? "default" : "outline"}
                        onClick={() => setSpeed(s)}
                        className={
                          speed === s
                            ? "bg-orange-600 hover:bg-orange-700"
                            : "border-slate-600 text-slate-300 hover:bg-slate-800"
                        }
                      >
                        {s}×
                      </Button>
                    ))}
                  </div>

                  <Button
                    size="sm"
                    variant={showCheckpoints ? "default" : "outline"}
                    onClick={() => setShowCheckpoints(!showCheckpoints)}
                    className={
                      showCheckpoints
                        ? "bg-purple-600 hover:bg-purple-700"
                        : "border-slate-600 text-slate-300 hover:bg-slate-800"
                    }
                  >
                    {showCheckpoints ? "Hide" : "Show"} Checkpoints
                  </Button>
                </div>
              </CardContent>
            </Card>

            {/* Reward Chart */}
            <Card className="bg-slate-900 border-slate-700">
              <CardHeader>
                <CardTitle className="text-white">Reward vs Step</CardTitle>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis dataKey="step" stroke="#94A3B8" />
                    <YAxis stroke="#94A3B8" />
                    <Tooltip
                      contentStyle={{ backgroundColor: "#1E293B", border: "1px solid #475569" }}
                      labelStyle={{ color: "#E2E8F0" }}
                    />
                    <Line type="monotone" dataKey="reward" stroke="#F97316" dot={false} isAnimationActive={false} />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </div>

          {/* Metrics Panel */}
          <div className="space-y-4">
            {/* Current Metrics */}
            <Card className="bg-slate-900 border-slate-700 sticky top-24">
              <CardHeader>
                <CardTitle className="text-white text-lg">Metrics</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide mb-1">Current Step</p>
                  <p className="text-2xl font-bold text-orange-400">{currentStep}</p>
                  <p className="text-xs text-slate-500">of {totalSteps}</p>
                </div>

                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide mb-2">Lap Progress</p>
                  <div className="w-full bg-slate-800 rounded-full h-2">
                    <div
                      className="bg-gradient-to-r from-orange-500 to-orange-400 h-2 rounded-full transition-all"
                      style={{ width: `${lapProgress}%` }}
                    ></div>
                  </div>
                  <p className="text-xs text-slate-400 mt-1">{lapProgress.toFixed(1)}%</p>
                </div>

                {currentFrame && (
                  <>
                    <div>
                      <p className="text-xs text-slate-400 uppercase tracking-wide mb-1">Speed</p>
                      <p className="text-xl font-semibold text-teal-400">
                        {(currentFrame.carState.speed * 100).toFixed(0)} m/s
                      </p>
                    </div>

                    <div>
                      <p className="text-xs text-slate-400 uppercase tracking-wide mb-1">Steering Angle</p>
                      <p className="text-xl font-semibold text-cyan-400">
                        {(currentFrame.carState.steeringAngle * 57.3).toFixed(1)}°
                      </p>
                    </div>
                  </>
                )}

                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide mb-1">Cumulative Reward</p>
                  <p className="text-2xl font-bold text-teal-400">
                    {rewardHistory
                      .slice(0, currentStep + 1)
                      .reduce((a, b) => a + b, 0)
                      .toFixed(1)}
                  </p>
                </div>

                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide mb-1">Current Reward</p>
                  <p className="text-xl font-semibold text-orange-300">
                    {rewardHistory[currentStep]?.toFixed(1) || "0.0"}
                  </p>
                </div>

                <div className="pt-4 border-t border-slate-700">
                  <p className="text-xs text-slate-400 uppercase tracking-wide mb-2">Model Info</p>
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-slate-400 text-sm">Algorithm</span>
                      <Badge className="bg-blue-500/20 text-blue-300">{model.algorithm}</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-400 text-sm">Avg Reward</span>
                      <span className="text-white font-semibold">{model.trainingStats.avgReward.toFixed(1)}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-400 text-sm">Avg Lap Time</span>
                      <span className="text-white font-semibold">{model.trainingStats.avgLapTime.toFixed(1)}s</span>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>
    </div>
  )
}
