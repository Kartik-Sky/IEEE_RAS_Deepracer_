"""
Geometry and path utilities for simulation
"""
import math
import numpy as np
from typing import Tuple, List

Coord = Tuple[float, float]


def distance(p1: Coord, p2: Coord) -> float:
    """Euclidean distance between two points"""
    return math.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)


def distance_squared(p1: Coord, p2: Coord) -> float:
    """Squared distance (faster for comparisons)"""
    return (p2[0] - p1[0])**2 + (p2[1] - p1[1])**2


def cubic_bezier(p0: Coord, p1: Coord, p2: Coord, p3: Coord, t: float) -> Coord:
    """
    Cubic Bezier curve evaluation at parameter t [0, 1]
    B(t) = (1-t)³P0 + 3(1-t)²tP1 + 3(1-t)t²P2 + t³P3
    """
    t2 = t * t
    t3 = t2 * t
    mt = 1 - t
    mt2 = mt * mt
    mt3 = mt2 * mt
    
    x = mt3 * p0[0] + 3 * mt2 * t * p1[0] + 3 * mt * t2 * p2[0] + t3 * p3[0]
    y = mt3 * p0[1] + 3 * mt2 * t * p1[1] + 3 * mt * t2 * p2[1] + t3 * p3[1]
    
    return (x, y)


def quadratic_bezier(p0: Coord, p1: Coord, p2: Coord, t: float) -> Coord:
    """
    Quadratic Bezier curve evaluation at parameter t [0, 1]
    B(t) = (1-t)²P0 + 2(1-t)tP1 + t²P2
    """
    mt = 1 - t
    mt2 = mt * mt
    t2 = t * t
    
    x = mt2 * p0[0] + 2 * mt * t * p1[0] + t2 * p2[0]
    y = mt2 * p0[1] + 2 * mt * t * p1[1] + t2 * p2[1]
    
    return (x, y)


def sample_bezier_curve(p0: Coord, p1: Coord, p2: Coord, p3: Coord, num_points: int) -> List[Coord]:
    """Sample cubic Bezier curve into discrete points"""
    points = []
    for i in range(num_points):
        t = i / (num_points - 1) if num_points > 1 else 0
        points.append(cubic_bezier(p0, p1, p2, p3, t))
    return points


def sample_line(p0: Coord, p1: Coord, num_points: int) -> List[Coord]:
    """Sample straight line into discrete points"""
    points = []
    for i in range(num_points):
        t = i / (num_points - 1) if num_points > 1 else 0
        x = p0[0] + t * (p1[0] - p0[0])
        y = p0[1] + t * (p1[1] - p0[1])
        points.append((x, y))
    return points


def compute_tangent_angle(p1: Coord, p2: Coord) -> float:
    """
    Compute angle of tangent from p1 to p2 in radians
    Returns angle in range [-π, π]
    """
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    return math.atan2(dy, dx)


def unwrap_angle(prev_angle: float, new_angle: float) -> float:
    """
    Unwrap angle to ensure continuous rotation
    Prevents jumps from π to -π
    """
    diff = new_angle - prev_angle
    if diff > math.pi:
        new_angle -= 2 * math.pi
    elif diff < -math.pi:
        new_angle += 2 * math.pi
    return new_angle


def compute_curvature(p0: Coord, p1: Coord, p2: Coord) -> float:
    """
    Estimate curvature at p1 based on three consecutive points
    Returns signed curvature (positive = left turn, negative = right turn)
    """
    # Vectors
    v1x, v1y = p1[0] - p0[0], p1[1] - p0[1]
    v2x, v2y = p2[0] - p1[0], p2[1] - p1[1]
    
    # Cross product (z-component)
    cross = v1x * v2y - v1y * v2x
    
    # Magnitudes
    mag1 = math.sqrt(v1x**2 + v1y**2)
    mag2 = math.sqrt(v2x**2 + v2y**2)
    
    if mag1 < 1e-6 or mag2 < 1e-6:
        return 0.0
    
    # Curvature approximation
    sin_angle = cross / (mag1 * mag2)
    return sin_angle / ((mag1 + mag2) / 2)


def smooth_values(values: List[float], window: int = 3) -> List[float]:
    """Apply simple moving average smoothing"""
    if len(values) < window:
        return values
    
    smoothed = []
    half_window = window // 2
    
    for i in range(len(values)):
        start = max(0, i - half_window)
        end = min(len(values), i + half_window + 1)
        smoothed.append(sum(values[start:end]) / (end - start))
    
    return smoothed


def interpolate_smooth(values: List[float], factor: int) -> List[float]:
    """Interpolate values to increase resolution smoothly"""
    if len(values) < 2 or factor <= 1:
        return values
    
    result = []
    for i in range(len(values) - 1):
        v1, v2 = values[i], values[i + 1]
        for j in range(factor):
            t = j / factor
            result.append(v1 + t * (v2 - v1))
    result.append(values[-1])
    
    return result


def is_point_near_checkpoint(point: Coord, checkpoint: Coord, radius: float) -> bool:
    """Check if point is within radius of checkpoint"""
    return distance_squared(point, checkpoint) < radius * radius


def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp value to range [min_val, max_val]"""
    return max(min_val, min(max_val, value))