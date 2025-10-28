export interface DeepRacerModel {
  id: string
  name: string
  algorithm: "PPO" | "SAC" | "DDPG"
  creationDate: string
  hyperparameters: { learning_rate: number; batch_size: number }
  trainingStats: { episodesTrained: number; avgLapTime: number; avgReward: number }
  status: "idle" | "training" | "evaluating"
}

export interface CarConfig {
  id: string
  name: string
  color: string
  topSpeed: number
  acceleration: number
  width: number
  length: number
}

export interface TrackSegment {
  id: string
  type: "straight" | "curve"
  start: [number, number]
  end: [number, number]
  controlPoints?: [number, number][]
  curvature?: number
  length?: number
}

export interface Track {
  id: string
  name: string
  difficulty: "Beginner" | "Intermediate" | "Advanced"
  lengthMeters: number
  backgroundColor: string
  width: number
  segments: TrackSegment[]
  checkpoints: { id: number; position: [number, number] }[]
  startLine: { position: [number, number]; orientation: number }
}

export interface CarState {
  position: [number, number]
  rotation: number
  speed: number
  steeringAngle: number
  acceleration?: number
  reward?: number
}

export interface SimulationFrame {
  timestamp: number
  carState: CarState
  trackId: string
  checkpointReached?: number
}

export interface SimulationSession {
  sessionId: string
  car: CarConfig
  track: Track
  frames: SimulationFrame[]
  metadata: {
    modelName: string
    totalSteps: number
    currentStep: number
    evaluationMode: "training" | "inference"
  }
}
