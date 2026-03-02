# Lane Change (Q-learning)

This project applies the Q-Learning algorithm to develop a 3-lane obstacle avoidance game. Players can control the car manually or observe an AI agent that has learned to avoid obstacles. The agent interacts with the environment, learns from rewards and penalties, and selects optimal lane-changing actions based on the current state.

## Demo
![Game Demo](assets/AgentPlay.gif)
![Game Demo](assets/HumanPlay.gif)


## Features
- 3 lanes (left/middle/right)
- Obstacles spawn randomly and move downward (car is considered moving forward)
- Discrete actions: KEEP / LEFT / RIGHT
- Q-learning with epsilon-greedy exploration
- Reward design:
  - +1 per step alive
  - -100 on crash
  - -5 on invalid lane change (e.g., left when already in leftmost lane)

## Project Structure
      lanechange/  
      ├── src/  
      │ ├── agent.py  
      │ ├── config.py  
      │ ├── demo.py  
      │ ├── env.py  
      │ ├── menu.py  
      │ ├── play.py  
      │ ├── plot_training.py  
      │ ├── render.py  
      │ ├── train.py  
      │ └── main.py  
      ├── requirements.txt  
      ├── README.md  
      ├── q_table.json  
      └── training_history.csv  


## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/lanechange.git
2. Navigate into the project folder:
   ```bash
   cd lanechange
3. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv lanechange_env
4. Activate the virtual environment:
- On Windows:
   ```bash
   .\lanechange_env\Scripts\activate
- On macOS/Linux:
  ```bash
  source lanechange_env/bin/activate
5. Install the required dependencies:
   ```bash
   pip install -r requirements.txt

## Run the Game & Train AI
  ```bash
  python main.py run
  python main.py train --episodes 800
