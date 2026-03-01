import math
import random
from dataclasses import dataclass
from typing import List, Tuple

import pygame

from .config import (
    LANES, LANE_WIDTH,
    CAR_W, CAR_H, CAR_Y,
    OB_W, OB_H, OB_SPEED, SPAWN_PROB, MIN_SPAWN_GAP,
    BUCKET_SAFE, BUCKET_MED, BUCKET_DANGER, CRASH_DIST,
    SAFE_LANE_CHANGE_DIST,
    REWARD_ALIVE, REWARD_CRASH, REWARD_INVALID,
    ROW_SPAWN_EVERY_FRAMES_MIN, ROW_SPAWN_EVERY_FRAMES_MAX, ROW_MIN_GAP
)


def clamp(v: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, v))


@dataclass
class Obstacle:
    lane: int
    y: float
    passed: bool = False   # 是否已经给过奖励


class LaneChangeEnv:
    """
    A minimal 3-lane obstacle avoidance environment.
    State is discrete: (lane, front_bucket, left_safe, right_safe)
    Actions: 0 keep, 1 left, 2 right
    """
    def __init__(self, seed: int = 0):
        self.rng = random.Random(seed)
        self.reset()

    def reset(self) -> Tuple[int, int, int, int]:
        self.car_lane = 1
        self.obstacles: List[Obstacle] = []
        self.done = False
        self.ticks = 0
        self.spawn_cooldown = self.rng.randint(18, 30)
        self.last_row_y = -10_000  # 上一次生成的“行”y坐标（用于控制间隔）
        return self.get_state()

    def lane_x_center(self, lane: int) -> int:
        lane = clamp(lane, 0, LANES - 1)
        return lane * LANE_WIDTH + LANE_WIDTH // 2

    def car_rect(self) -> pygame.Rect:
        cx = self.lane_x_center(self.car_lane)
        return pygame.Rect(cx - CAR_W // 2, CAR_Y - CAR_H // 2, CAR_W, CAR_H)

    def ob_rect(self, ob: Obstacle) -> pygame.Rect:
        cx = self.lane_x_center(ob.lane)
        return pygame.Rect(cx - OB_W // 2, int(ob.y) - OB_H // 2, OB_W, OB_H)

    def nearest_dy_in_lane(self, lane: int) -> float:
        best = math.inf
        for ob in self.obstacles:
            if ob.lane != lane:
                continue
            dy = CAR_Y - ob.y
            if dy > 0 and dy < best:
                best = dy
        return best

    def spawn_obstacles(self) -> None:
        # cooldown
        self.spawn_cooldown -= 1
        if self.spawn_cooldown > 0:
            return

        new_row_y = -OB_H

        # enforce vertical gap from the current top-most obstacle
        top_most_y = None
        for ob in self.obstacles:
            if top_most_y is None or ob.y < top_most_y:
                top_most_y = ob.y

        if top_most_y is not None:
            if top_most_y - new_row_y < ROW_MIN_GAP:
                self.spawn_cooldown = self.rng.randint(
                    ROW_SPAWN_EVERY_FRAMES_MIN, ROW_SPAWN_EVERY_FRAMES_MAX
                )
                return

        # --- NEW: only spawn if solvable ---
        row_obs = self._try_make_row(new_row_y)
        if row_obs is not None:
            self.obstacles.extend(row_obs)
        # if None: just skip this spawn (try next time)

        self.spawn_cooldown = self.rng.randint(
            ROW_SPAWN_EVERY_FRAMES_MIN, ROW_SPAWN_EVERY_FRAMES_MAX
        )

    def move_obstacles(self) -> None:
        for ob in self.obstacles:
            ob.y += OB_SPEED
        self.obstacles = [ob for ob in self.obstacles if ob.y < 1000]  # safe bound

    def check_collision(self) -> bool:
        car = self.car_rect()
        for ob in self.obstacles:
            if car.colliderect(self.ob_rect(ob)):
                return True
        return False
    
    def _blocked_lanes_at_frame(self, t: int, extra_obs=None):
        """
        Return a set of lanes that would collide with the car at future frame t.
        We approximate collision by checking obstacle y overlap with car y band.
        """
        if extra_obs is None:
            extra_obs = []
        blocked = set()

        # collision band around the car (simple 1D overlap on y)
        # if obstacle center y is within this band, it's dangerous for that lane
        y_low = CAR_Y - (CAR_H + OB_H) * 0.45
        y_high = CAR_Y + (CAR_H + OB_H) * 0.45

        all_obs = list(self.obstacles) + list(extra_obs)

        for ob in all_obs:
            future_y = ob.y + OB_SPEED * t
            if y_low <= future_y <= y_high:
                blocked.add(ob.lane)

        return blocked


    def _is_spawn_solvable(self, extra_obs, horizon_frames: int = 140) -> bool:
        """
        Simulate reachability for the next horizon_frames.
        Player can move at most 1 lane per frame (stay/left/right).
        If at any time no lane is reachable without collision -> unsolvable.
        """
        reachable = {self.car_lane}

        for t in range(horizon_frames):
            # player can move -1,0,+1 each frame
            expanded = set()
            for lane in reachable:
                expanded.add(lane)
                if lane - 1 >= 0:
                    expanded.add(lane - 1)
                if lane + 1 < LANES:
                    expanded.add(lane + 1)

            blocked = set(l for l in range(LANES) if self._will_collide_in_lane_at_t(l, t, extra_obs))
            reachable = {l for l in expanded if l not in blocked}
            if not reachable:
                return False

        return True

    def _try_make_row(self, new_row_y: float):
        """
        Try to create a candidate row (1-2 obstacles) at y=new_row_y
        that keeps the future solvable.
        """
        lanes = list(range(LANES))

        # try multiple times to find a solvable row
        for _ in range(30):
            # 1 or 2 obstacles
            k = 1 if self.rng.random() < 0.35 else 2
            blocked = self.rng.sample(lanes, k)

            extra_obs = [Obstacle(lane=l, y=new_row_y) for l in blocked]

            # horizon can be roughly time to reach the car from top + a buffer
            # (CAR_Y is around 680, OB_SPEED 7 => ~100 frames)
            horizon = 240

            if self._is_spawn_solvable(extra_obs, horizon_frames=horizon):
                return extra_obs  # good row

        return None  # couldn't find within attempts
    
    def _car_rect_in_lane(self, lane: int):
        cx = self.lane_x_center(lane)
        return pygame.Rect(cx - CAR_W // 2, CAR_Y - CAR_H // 2, CAR_W, CAR_H)

    def _will_collide_in_lane_at_t(self, lane: int, t: int, extra_obs=None) -> bool:
        if extra_obs is None:
            extra_obs = []
        car = self._car_rect_in_lane(lane)

        for ob in list(self.obstacles) + list(extra_obs):
            future = Obstacle(lane=ob.lane, y=ob.y + OB_SPEED * t)
            if car.colliderect(self.ob_rect(future)):
                return True
        return False

    def get_state(self) -> Tuple[int, int, int, int]:
        dy_front = self.nearest_dy_in_lane(self.car_lane)

        if dy_front == math.inf:
            front_bucket = 0
        else:
            if dy_front <= BUCKET_DANGER:
                front_bucket = 3 if dy_front <= CRASH_DIST else 2
            elif dy_front <= BUCKET_MED:
                front_bucket = 2
            elif dy_front <= BUCKET_SAFE:
                front_bucket = 1
            else:
                front_bucket = 0

        left_safe = 0
        right_safe = 0

        if self.car_lane > 0:
            dy_left = self.nearest_dy_in_lane(self.car_lane - 1)
            left_safe = 1 if (dy_left == math.inf or dy_left > SAFE_LANE_CHANGE_DIST) else 0

        if self.car_lane < LANES - 1:
            dy_right = self.nearest_dy_in_lane(self.car_lane + 1)
            right_safe = 1 if (dy_right == math.inf or dy_right > SAFE_LANE_CHANGE_DIST) else 0

        return (self.car_lane, front_bucket, left_safe, right_safe)

    def step(self, action: int):
        if self.done:
            return self.get_state(), 0, True

        reward = REWARD_ALIVE

        # Apply action
        if action == 1:
            if self.car_lane == 0:
                reward += REWARD_INVALID
            else:
                self.car_lane -= 1
        elif action == 2:
            if self.car_lane == LANES - 1:
                reward += REWARD_INVALID
            else:
                self.car_lane += 1

        # Move world
        self.move_obstacles()
        self.spawn_obstacles()
        self.ticks += 1

        # 🚧 Reward: obstacle passed safely
        for ob in self.obstacles:
            if not ob.passed and ob.y > CAR_Y + CAR_H // 2:
                ob.passed = True
                reward += 2

        # Collision check
        if self.check_collision():
            self.done = True
            return self.get_state(), REWARD_CRASH, True

        return self.get_state(), reward, False