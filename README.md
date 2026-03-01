# Lane Change  (Q-learning, Q-table)

A simple 3-lane obstacle avoidance "racing" game where an agent learns lane-changing decisions using Q-learning (Q-table).

## Features
- 3 lanes (left/middle/right)
- Obstacles spawn randomly and move downward (car is considered moving forward)
- Discrete actions: KEEP / LEFT / RIGHT
- Q-learning with epsilon-greedy exploration
- Simple, stable reward design:
  - +1 per step alive
  - -100 on crash
  - -5 on invalid lane change (e.g., left when already in leftmost lane)

## Project Structure