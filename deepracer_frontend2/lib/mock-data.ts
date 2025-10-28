import type { DeepRacerModel, CarConfig, Track, SimulationFrame } from "./types"

export const mockModels: DeepRacerModel[] = [
  {
    id: "model-1",
    name: "PPO Racer v1",
    algorithm: "PPO",
    creationDate: "2024-10-15",
    hyperparameters: { learning_rate: 0.0003, batch_size: 64 },
    trainingStats: { episodesTrained: 5000, avgLapTime: 42.3, avgReward: 87.5 },
    status: "idle",
  },
  {
    id: "model-2",
    name: "SAC Optimizer",
    algorithm: "SAC",
    creationDate: "2024-10-10",
    hyperparameters: { learning_rate: 0.0001, batch_size: 128 },
    trainingStats: { episodesTrained: 8000, avgLapTime: 38.7, avgReward: 92.1 },
    status: "idle",
  },
  {
    id: "model-3",
    name: "DDPG Champion",
    algorithm: "DDPG",
    creationDate: "2024-09-28",
    hyperparameters: { learning_rate: 0.0002, batch_size: 32 },
    trainingStats: { episodesTrained: 12000, avgLapTime: 35.2, avgReward: 95.8 },
    status: "idle",
  },
]

export const mockCars: CarConfig[] = [
  {
    id: "car-red",
    name: "Red Racer",
    color: "#EF4444",
    topSpeed: 2.0,
    acceleration: 0.15,
    width: 20,
    length: 30,
  },
  {
    id: "car-blue",
    name: "Blue Thunder",
    color: "#3B82F6",
    topSpeed: 2.2,
    acceleration: 0.18,
    width: 20,
    length: 30,
  },
  {
    id: "car-white",
    name: "White Lightning",
    color: "#F5F5F5",
    topSpeed: 1.8,
    acceleration: 0.12,
    width: 20,
    length: 30,
  },
]

export const f1Track: Track = {
  id: "track-f1-classic",
  name: "F1 Grand Circuit",
  difficulty: "Intermediate",
  lengthMeters: 320,
  backgroundColor: "#0F172A",
  width: 60,
  segments: [
    // Start/finish straight
    {
      id: "seg-1",
      type: "straight",
      start: [500, 450],
      end: [500, 350],
      length: 100,
    },
    // Turn 1 - tight right curve
    {
      id: "seg-2",
      type: "curve",
      start: [500, 350],
      end: [600, 250],
      controlPoints: [
        [550, 350],
        [600, 300],
      ],
      curvature: 0.8,
      length: 150,
    },
    // Straight section
    {
      id: "seg-3",
      type: "straight",
      start: [600, 250],
      end: [750, 150],
      length: 150,
    },
    // Turn 2 - fast left curve
    {
      id: "seg-4",
      type: "curve",
      start: [750, 150],
      end: [850, 100],
      controlPoints: [
        [800, 120],
        [850, 100],
      ],
      curvature: -0.6,
      length: 120,
    },
    // Chicane - right
    {
      id: "seg-5",
      type: "curve",
      start: [850, 100],
      end: [900, 80],
      controlPoints: [
        [875, 85],
        [900, 80],
      ],
      curvature: 0.5,
      length: 80,
    },
    // Chicane - left
    {
      id: "seg-6",
      type: "curve",
      start: [900, 80],
      end: [850, 50],
      controlPoints: [
        [875, 60],
        [850, 50],
      ],
      curvature: -0.7,
      length: 90,
    },
    // Long straight
    {
      id: "seg-7",
      type: "straight",
      start: [850, 50],
      end: [500, 30],
      length: 350,
    },
    // Turn 3 - slow hairpin left
    {
      id: "seg-8",
      type: "curve",
      start: [500, 30],
      end: [300, 80],
      controlPoints: [
        [400, 30],
        [300, 50],
      ],
      curvature: -0.9,
      length: 220,
    },
    // Straight section
    {
      id: "seg-9",
      type: "straight",
      start: [300, 80],
      end: [150, 150],
      length: 180,
    },
    // Turn 4 - medium right curve
    {
      id: "seg-10",
      type: "curve",
      start: [150, 150],
      end: [100, 250],
      controlPoints: [
        [120, 180],
        [100, 220],
      ],
      curvature: 0.7,
      length: 140,
    },
    // Straight section
    {
      id: "seg-11",
      type: "straight",
      start: [100, 250],
      end: [120, 380],
      length: 130,
    },
    // Turn 5 - fast right curve
    {
      id: "seg-12",
      type: "curve",
      start: [120, 380],
      end: [250, 450],
      controlPoints: [
        [150, 420],
        [250, 450],
      ],
      curvature: 0.6,
      length: 180,
    },
    // Final straight back to start
    {
      id: "seg-13",
      type: "straight",
      start: [250, 450],
      end: [500, 450],
      length: 250,
    },
  ],
  checkpoints: [
    { id: 0, position: [500, 450] }, // Start
    { id: 1, position: [600, 250] },
    { id: 2, position: [750, 150] },
    { id: 3, position: [850, 100] },
    { id: 4, position: [500, 30] },
    { id: 5, position: [300, 80] },
    { id: 6, position: [150, 150] },
    { id: 7, position: [100, 250] },
    { id: 8, position: [250, 450] },
  ],
  startLine: { position: [500, 450], orientation: Math.PI / 2 },
}

export function generateSimulationFrames(track: Track, totalSteps = 500): SimulationFrame[] {
  const frames: SimulationFrame[] = []
  const trackPath = generateTrackPath(track)

  for (let step = 0; step < totalSteps; step++) {
    const progress = (step / totalSteps) % 1
    const pathIndex = Math.floor(progress * (trackPath.length - 1))
    const nextIndex = (pathIndex + 1) % trackPath.length
    const t = (progress * (trackPath.length - 1)) % 1

    const current = trackPath[pathIndex]
    const next = trackPath[nextIndex]

    // Linear interpolation for position
    const x = current.x + (next.x - current.x) * t
    const y = current.y + (next.y - current.y) * t

    // Calculate rotation from direction
    const rotation = Math.atan2(next.y - current.y, next.x - current.x)

    // Determine checkpoint
    let checkpointReached: number | undefined
    const nearestCheckpoint = track.checkpoints.reduce(
      (nearest, cp, idx) => {
        const dist = Math.hypot(x - cp.position[0], y - cp.position[1])
        if (dist < 30 && dist < nearest.dist) {
          return { idx, dist }
        }
        return nearest
      },
      { idx: -1, dist: Number.POSITIVE_INFINITY },
    )

    if (nearestCheckpoint.idx !== -1) {
      checkpointReached = nearestCheckpoint.idx
    }

    frames.push({
      timestamp: step * 50,
      carState: {
        position: [x, y],
        rotation,
        speed: 1.5 + Math.sin(progress * Math.PI * 2) * 0.5,
        steeringAngle: Math.sin(progress * Math.PI * 4) * 0.3,
        acceleration: Math.random() * 0.1,
        reward: 50 + Math.sin(progress * Math.PI * 2) * 20 + Math.random() * 10,
      },
      trackId: track.id,
      checkpointReached,
    })
  }

  return frames
}

export function generateTrackPath(track: Track): Array<{ x: number; y: number }> {
  const path: Array<{ x: number; y: number }> = []

  for (const segment of track.segments) {
    if (segment.type === "straight") {
      path.push({ x: segment.start[0], y: segment.start[1] })
      path.push({ x: segment.end[0], y: segment.end[1] })
    } else if (segment.type === "curve" && segment.controlPoints) {
      // Generate Bezier curve points
      const steps = Math.ceil((segment.length || 100) / 10)
      for (let i = 0; i <= steps; i++) {
        const t = i / steps
        const point = bezierPoint(segment.start, segment.controlPoints[0], segment.controlPoints[1], segment.end, t)
        path.push(point)
      }
    }
  }

  return path
}

function bezierPoint(
  p0: [number, number],
  p1: [number, number],
  p2: [number, number],
  p3: [number, number],
  t: number,
): { x: number; y: number } {
  const mt = 1 - t
  const mt2 = mt * mt
  const mt3 = mt2 * mt
  const t2 = t * t
  const t3 = t2 * t

  const x = mt3 * p0[0] + 3 * mt2 * t * p1[0] + 3 * mt * t2 * p2[0] + t3 * p3[0]
  const y = mt3 * p0[1] + 3 * mt2 * t * p1[1] + 3 * mt * t2 * p2[1] + t3 * p3[1]

  return { x, y }
}

export function generateRewardHistory(steps: number) {
  const rewards = []
  const baseReward = 50
  for (let i = 0; i < steps; i++) {
    const noise = (Math.random() - 0.5) * 20
    const trend = (i / steps) * 30
    rewards.push(Math.max(0, baseReward + trend + noise))
  }
  return rewards
}
