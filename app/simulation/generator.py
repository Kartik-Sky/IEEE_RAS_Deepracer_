"""
Simulation frame generator with realistic car dynamics
"""
import math
import random
from typing import List, Tuple, Optional, Set

from app.models import Track, CarConfig, SimulationFrame, CarState, Checkpoint
from app.config import (
    DEFAULT_FRAMES_COUNT, MIN_SPEED_MPS, MAX_SPEED_MPS,
    REWARD_BASE, REWARD_SPEED_WEIGHT, REWARD_STEERING_PENALTY,
    REWARD_MIN, REWARD_MAX, MAX_STEERING_ANGLE,
    FRAME_INTERVAL_MS, CHECKPOINT_RADIUS_PX, STEERING_SMOOTHING
)
from app.simulation.utils import (
    sample_bezier_curve, sample_line, compute_tangent_angle,
    unwrap_angle, compute_curvature, smooth_values, clamp,
    is_point_near_checkpoint, distance
)

Coord = Tuple[float, float]


class SimulationGenerator:
    """Generate realistic simulation frames for a track and car"""
    
    def __init__(self, track: Track, car: CarConfig, num_frames: int = DEFAULT_FRAMES_COUNT):
        self.track = track
        self.car = car
        self.num_frames = num_frames
        self.path_points: List[Coord] = []
        self.checkpoints_reached: Set[int] = set()
        
    def generate_frames(self) -> List[SimulationFrame]:
        """Generate complete sequence of simulation frames"""
        # Build centerline path from track segments
        self._build_path()
        
        # Sample path to get desired number of frames
        sampled_path = self._sample_path_uniformly(self.num_frames)
        
        # Compute dynamics for each point
        frames = self._compute_frames(sampled_path)
        
        return frames
    
    def _build_path(self):
        """Build continuous path from track segments"""
        self.path_points = []
        
        for segment in self.track.segments:
            if segment.type == "straight":
                # Sample straight line
                num_points = max(10, int(distance(segment.start, segment.end) / 5))
                points = sample_line(segment.start, segment.end, num_points)
                self.path_points.extend(points[:-1])  # Avoid duplicating end points
                
            elif segment.type == "curve":
                # Use cubic Bezier with control points
                if segment.controlPoints and len(segment.controlPoints) >= 2:
                    p0 = segment.start
                    p1 = segment.controlPoints[0]
                    p2 = segment.controlPoints[1]
                    p3 = segment.end
                    
                    # Estimate curve length for sampling density
                    approx_length = distance(p0, p1) + distance(p1, p2) + distance(p2, p3)
                    num_points = max(15, int(approx_length / 5))
                    
                    points = sample_bezier_curve(p0, p1, p2, p3, num_points)
                    self.path_points.extend(points[:-1])
                else:
                    # Fallback to straight line
                    points = sample_line(segment.start, segment.end, 10)
                    self.path_points.extend(points[:-1])
        
        # Close the loop
        if len(self.path_points) > 0:
            self.path_points.append(self.path_points[0])
    
    def _sample_path_uniformly(self, num_samples: int) -> List[Coord]:
        """Sample path uniformly to get exact number of frames"""
        if len(self.path_points) < 2:
            return self.path_points
        
        # Calculate cumulative distances
        distances = [0.0]
        for i in range(1, len(self.path_points)):
            dist = distance(self.path_points[i-1], self.path_points[i])
            distances.append(distances[-1] + dist)
        
        total_distance = distances[-1]
        
        # Sample uniformly along distance
        sampled = []
        for i in range(num_samples):
            target_dist = (i / (num_samples - 1)) * total_distance if num_samples > 1 else 0
            
            # Find segment containing this distance
            for j in range(1, len(distances)):
                if distances[j] >= target_dist:
                    # Interpolate between points j-1 and j
                    segment_start_dist = distances[j-1]
                    segment_end_dist = distances[j]
                    segment_length = segment_end_dist - segment_start_dist
                    
                    if segment_length > 0:
                        t = (target_dist - segment_start_dist) / segment_length
                    else:
                        t = 0
                    
                    p1 = self.path_points[j-1]
                    p2 = self.path_points[j]
                    
                    x = p1[0] + t * (p2[0] - p1[0])
                    y = p1[1] + t * (p2[1] - p1[1])
                    sampled.append((x, y))
                    break
        
        return sampled
    
    def _compute_frames(self, path: List[Coord]) -> List[SimulationFrame]:
        """Compute simulation frames with realistic dynamics"""
        frames = []
        
        # Pre-compute angles
        angles = []
        for i in range(len(path)):
            if i < len(path) - 1:
                angle = compute_tangent_angle(path[i], path[i+1])
            else:
                angle = angles[-1] if angles else 0
            
            # Unwrap for continuity
            if angles:
                angle = unwrap_angle(angles[-1], angle)
            angles.append(angle)
        
        # Smooth angles
        angles = smooth_values(angles, window=5)
        
        # Pre-compute curvatures
        curvatures = []
        for i in range(len(path)):
            if i > 0 and i < len(path) - 1:
                curv = compute_curvature(path[i-1], path[i], path[i+1])
            else:
                curv = 0.0
            curvatures.append(curv)
        
        # Generate speed profile with variation
        speeds = self._generate_speed_profile(len(path), curvatures)
        
        # Generate steering angles based on curvature
        steering_angles = self._generate_steering_profile(curvatures, speeds)
        
        # Generate frames
        timestamp = 0
        self.checkpoints_reached = set()
        
        for i in range(len(path)):
            position = path[i]
            rotation = angles[i]
            speed = speeds[i]
            steering = steering_angles[i]
            
            # Compute acceleration (derivative of speed)
            if i > 0:
                acceleration = (speeds[i] - speeds[i-1]) / (FRAME_INTERVAL_MS / 1000.0)
            else:
                acceleration = 0.0
            
            # Compute reward
            reward = self._compute_reward(speed, steering)
            
            # Check for checkpoint reached
            checkpoint_reached = self._check_checkpoints(position)
            
            # Create car state
            car_state = CarState(
                position=position,
                rotation=rotation,
                speed=speed,
                steeringAngle=steering,
                acceleration=acceleration,
                reward=reward
            )
            
            # Create frame
            frame = SimulationFrame(
                timestamp=timestamp,
                carState=car_state,
                trackId=self.track.id,
                checkpointReached=checkpoint_reached
            )
            
            frames.append(frame)
            timestamp += FRAME_INTERVAL_MS
        
        return frames
    
    def _generate_speed_profile(self, num_points: int, curvatures: List[float]) -> List[float]:
        """Generate realistic speed profile based on track curvature"""
        speeds = []
        
        # Base speed from car config
        base_speed = self.car.maxSpeed * 0.7  # Use 70% of max as baseline
        
        for i in range(num_points):
            # Reduce speed in curves
            curv_factor = abs(curvatures[i])
            speed_reduction = curv_factor * 2.0  # More curvature = slower
            
            # Add some noise for realism
            noise = math.sin(i * 0.1) * 0.15 + random.uniform(-0.1, 0.1)
            
            speed = base_speed * (1 - speed_reduction) + noise
            speed = clamp(speed, MIN_SPEED_MPS, self.car.maxSpeed)
            
            speeds.append(speed)
        
        # Smooth the speed profile
        speeds = smooth_values(speeds, window=7)
        
        return speeds
    
    def _generate_steering_profile(self, curvatures: List[float], speeds: List[float]) -> List[float]:
        """Generate steering angles based on curvature and speed"""
        steering_angles = []
        prev_steering = 0.0
        
        for i in range(len(curvatures)):
            # Steering proportional to curvature
            raw_steering = curvatures[i] * 10.0  # Scale factor
            
            # Adjust for speed (less steering at high speed)
            speed_factor = 1.0 - (speeds[i] - MIN_SPEED_MPS) / (MAX_SPEED_MPS - MIN_SPEED_MPS) * 0.3
            raw_steering *= speed_factor
            
            # Apply smoothing to previous steering
            steering = STEERING_SMOOTHING * prev_steering + (1 - STEERING_SMOOTHING) * raw_steering
            
            # Clamp to limits
            steering = clamp(steering, -MAX_STEERING_ANGLE, MAX_STEERING_ANGLE)
            
            steering_angles.append(steering)
            prev_steering = steering
        
        return steering_angles
    
    def _compute_reward(self, speed: float, steering: float) -> float:
        """Compute reward based on speed and steering"""
        # Normalize speed to [0, 1]
        speed_norm = (speed - MIN_SPEED_MPS) / (MAX_SPEED_MPS - MIN_SPEED_MPS)
        speed_norm = clamp(speed_norm, 0, 1)
        
        # Reward for high speed
        speed_reward = speed_norm * REWARD_SPEED_WEIGHT
        
        # Penalty for excessive steering
        steering_penalty = abs(steering) / MAX_STEERING_ANGLE * REWARD_STEERING_PENALTY
        
        # Base reward + speed bonus - steering penalty + small noise
        reward = REWARD_BASE + speed_reward - steering_penalty
        reward += random.uniform(-3, 3)
        
        return clamp(reward, REWARD_MIN, REWARD_MAX)
    
    def _check_checkpoints(self, position: Coord) -> Optional[int]:
        """Check if car has reached a new checkpoint"""
        for checkpoint in self.track.checkpoints:
            checkpoint_id = checkpoint.id if isinstance(checkpoint, Checkpoint) else checkpoint["id"]
            checkpoint_pos = checkpoint.position if isinstance(checkpoint, Checkpoint) else tuple(checkpoint["position"])
            checkpoint_radius = checkpoint.radius if isinstance(checkpoint, Checkpoint) else checkpoint.get("radius", CHECKPOINT_RADIUS_PX)
            
            if checkpoint_id not in self.checkpoints_reached:
                if is_point_near_checkpoint(position, checkpoint_pos, checkpoint_radius):
                    self.checkpoints_reached.add(checkpoint_id)
                    return checkpoint_id
        
        return None