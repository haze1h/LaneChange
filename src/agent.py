# src/agent.py

import json
import random
from typing import Dict, Tuple

from .config import ALPHA, GAMMA


def state_to_key(state: Tuple[int, int, int, int]) -> str:
    return f"{state[0]}|{state[1]}|{state[2]}|{state[3]}"


class QAgent:
    def __init__(self):
        self.q: Dict[str, Dict[str, float]] = {}

    def _ensure_state(self, s_key: str):
        if s_key not in self.q:
            self.q[s_key] = {"0": 0.0, "1": 0.0, "2": 0.0}

    def max_q(self, s_key: str) -> float:
        self._ensure_state(s_key)
        return max(self.q[s_key].values())

    def best_action(self, s_key: str) -> int:
        self._ensure_state(s_key)
        items = self.q[s_key]
        best = max(items, key=lambda k: items[k])  # "0"/"1"/"2"
        return int(best)

    def choose_action(self, s_key: str, epsilon: float, rng: random.Random) -> int:
        if rng.random() < epsilon:
            return rng.choice([0, 1, 2])
        return self.best_action(s_key)

    def update(self, s_key: str, action: int, reward: float, next_key: str):
        self._ensure_state(s_key)
        self._ensure_state(next_key)
        old = self.q[s_key][str(action)]
        target = reward + GAMMA * self.max_q(next_key)
        new = (1 - ALPHA) * old + ALPHA * target
        self.q[s_key][str(action)] = float(new)

    def save(self, path: str):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.q, f, ensure_ascii=False, indent=2)

    def load(self, path: str):
        with open(path, "r", encoding="utf-8") as f:
            self.q = json.load(f)