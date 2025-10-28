"use client"

import type { DeepRacerModel } from "@/lib/types"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"

interface ModelCardProps {
  model: DeepRacerModel
  onViewDetails: (modelId: string) => void
  onRunSimulation: (modelId: string) => void
}

export function ModelCard({ model, onViewDetails, onRunSimulation }: ModelCardProps) {
  const algorithmColors: Record<string, string> = {
    PPO: "bg-blue-500/20 text-blue-300",
    SAC: "bg-purple-500/20 text-purple-300",
    DDPG: "bg-orange-500/20 text-orange-300",
  }

  return (
    <Card className="bg-slate-900 border-slate-700 hover:border-slate-600 transition-colors">
      <CardHeader>
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <CardTitle className="text-white">{model.name}</CardTitle>
            <CardDescription className="text-slate-400">
              Created {new Date(model.creationDate).toLocaleDateString()}
            </CardDescription>
          </div>
          <Badge className={algorithmColors[model.algorithm]}>{model.algorithm}</Badge>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-3 gap-4">
          <div>
            <p className="text-xs text-slate-400 uppercase tracking-wide">Episodes</p>
            <p className="text-lg font-semibold text-white">{model.trainingStats.episodesTrained.toLocaleString()}</p>
          </div>
          <div>
            <p className="text-xs text-slate-400 uppercase tracking-wide">Avg Reward</p>
            <p className="text-lg font-semibold text-orange-400">{model.trainingStats.avgReward.toFixed(1)}</p>
          </div>
          <div>
            <p className="text-xs text-slate-400 uppercase tracking-wide">Lap Time</p>
            <p className="text-lg font-semibold text-teal-400">{model.trainingStats.avgLapTime.toFixed(1)}s</p>
          </div>
        </div>

        <div className="flex gap-2 pt-2">
          <Button
            variant="outline"
            size="sm"
            className="flex-1 border-slate-600 text-slate-300 hover:bg-slate-800 bg-transparent"
            onClick={() => onViewDetails(model.id)}
          >
            Details
          </Button>
          <Button
            size="sm"
            className="flex-1 bg-orange-600 hover:bg-orange-700 text-white"
            onClick={() => onRunSimulation(model.id)}
          >
            Run Simulation
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}
