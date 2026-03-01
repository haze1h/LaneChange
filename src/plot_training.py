import pandas as pd
import matplotlib.pyplot as plt

data = pd.read_csv("training_history.csv")
print(data.head())

episodes = data["episode"]
survival = data["survival_steps"]

plt.figure()
plt.plot(episodes, survival)
plt.xlabel("Episode")
plt.ylabel("Survival Steps")
plt.title("Training Progress")
plt.grid(True)
plt.show()
