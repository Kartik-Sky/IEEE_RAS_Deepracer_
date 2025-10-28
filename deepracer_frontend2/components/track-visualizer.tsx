"use client"

import { useEffect, useRef } from "react"
import type { Track, CarState } from "@/lib/types"
import { generateTrackPath } from "@/lib/mock-data"

interface TrackVisualizerProps {
  track: Track
  carState?: CarState
  carColor?: string
  carWidth?: number
  carLength?: number
  showCheckpoints?: boolean
  highlightedCheckpoint?: number
  scale?: number
}

export function TrackVisualizer({
  track,
  carState,
  carColor = "#EF4444",
  carWidth = 20,
  carLength = 30,
  showCheckpoints = false,
  highlightedCheckpoint,
  scale = 1,
}: TrackVisualizerProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return

    const ctx = canvas.getContext("2d")
    if (!ctx) return

    // Clear canvas
    ctx.fillStyle = track.backgroundColor
    ctx.fillRect(0, 0, canvas.width, canvas.height)

    const trackPath = generateTrackPath(track)

    // Draw track with gradient and shadow
    ctx.strokeStyle = "#10B981"
    ctx.lineWidth = track.width
    ctx.lineCap = "round"
    ctx.lineJoin = "round"

    // Glow effect
    ctx.shadowColor = "#10B98166"
    ctx.shadowBlur = 20
    ctx.shadowOffsetX = 0
    ctx.shadowOffsetY = 0

    ctx.beginPath()
    ctx.moveTo(trackPath[0].x, trackPath[0].y)
    for (let i = 1; i < trackPath.length; i++) {
      ctx.lineTo(trackPath[i].x, trackPath[i].y)
    }
    ctx.stroke()

    // Reset shadow
    ctx.shadowColor = "transparent"

    // Draw start/finish line
    const startPos = track.startLine.position
    const startOrient = track.startLine.orientation
    const lineLength = 40

    ctx.strokeStyle = "#FBBF24"
    ctx.lineWidth = 4
    ctx.setLineDash([5, 5])
    ctx.beginPath()
    ctx.moveTo(startPos[0] - Math.sin(startOrient) * lineLength, startPos[1] + Math.cos(startOrient) * lineLength)
    ctx.lineTo(startPos[0] + Math.sin(startOrient) * lineLength, startPos[1] - Math.cos(startOrient) * lineLength)
    ctx.stroke()
    ctx.setLineDash([])

    if (showCheckpoints) {
      for (const checkpoint of track.checkpoints) {
        const isHighlighted = checkpoint.id === highlightedCheckpoint
        ctx.fillStyle = isHighlighted ? "#EC4899" : "#8B5CF6"
        ctx.beginPath()
        ctx.arc(checkpoint.position[0], checkpoint.position[1], isHighlighted ? 8 : 5, 0, Math.PI * 2)
        ctx.fill()

        if (isHighlighted) {
          ctx.strokeStyle = "#EC4899"
          ctx.lineWidth = 2
          ctx.beginPath()
          ctx.arc(checkpoint.position[0], checkpoint.position[1], 12, 0, Math.PI * 2)
          ctx.stroke()
        }
      }
    }

    if (carState) {
      ctx.save()
      ctx.translate(carState.position[0], carState.position[1])
      ctx.rotate(carState.rotation)

      // Car body with gradient
      const gradient = ctx.createLinearGradient(-carWidth / 2, -carLength / 2, -carWidth / 2, carLength / 2)
      gradient.addColorStop(0, carColor)
      gradient.addColorStop(1, carColor + "CC")
      ctx.fillStyle = gradient
      ctx.fillRect(-carWidth / 2, -carLength / 2, carWidth, carLength)

      // Car direction indicator
      ctx.fillStyle = "#FCD34D"
      ctx.beginPath()
      ctx.arc(0, -carLength / 2 - 5, 4, 0, Math.PI * 2)
      ctx.fill()

      // Drop shadow
      ctx.shadowColor = "#00000044"
      ctx.shadowBlur = 8
      ctx.shadowOffsetX = 2
      ctx.shadowOffsetY = 2

      ctx.restore()
    }
  }, [track, carState, carColor, carWidth, carLength, showCheckpoints, highlightedCheckpoint])

  return (
    <canvas
      ref={canvasRef}
      width={1000}
      height={520}
      className="w-full border border-slate-700 rounded-lg bg-slate-950"
    />
  )
}
