import argparse

from src.config import DEFAULT_Q_PATH
from src.train import run_train
from src.demo import run_demo
from src.play import run_play
from src.menu import run_menu


def parse_args():
    p = argparse.ArgumentParser(description="Lane Change / Obstacle Avoidance (Q-learning Q-table)")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="Start with menu (choose Human or AI).")
    p_run.add_argument("--q-path", type=str, default=DEFAULT_Q_PATH)
    p_run.add_argument("--seed", type=int, default=0)

    p_train = sub.add_parser("train", help="Train the Q-learning agent.")
    p_train.add_argument("--episodes", type=int, default=800)
    p_train.add_argument("--epsilon-start", type=float, default=1.0)
    p_train.add_argument("--epsilon-min", type=float, default=0.05)
    p_train.add_argument("--epsilon-decay", type=float, default=0.995)
    p_train.add_argument("--save-every", type=int, default=50)
    p_train.add_argument("--q-path", type=str, default=DEFAULT_Q_PATH)
    p_train.add_argument("--seed", type=int, default=0)

    p_demo = sub.add_parser("demo", help="Run a greedy demo using the learned Q-table.")
    p_demo.add_argument("--q-path", type=str, default=DEFAULT_Q_PATH)
    p_demo.add_argument("--seed", type=int, default=0)
    

    p_play = sub.add_parser("play", help="Play the game manually.")
    p_play.add_argument("--seed", type=int, default=0)

    return p.parse_args()


def main():
    args = parse_args()
    if args.cmd == "train":
        run_train(
            episodes=args.episodes,
            epsilon_start=args.epsilon_start,
            epsilon_min=args.epsilon_min,
            epsilon_decay=args.epsilon_decay,
            save_every=args.save_every,
            q_path=args.q_path,
            seed=args.seed,
        )
    elif args.cmd == "demo":
        run_demo(q_path=args.q_path, seed=args.seed)

    elif args.cmd == "play":
        run_play(seed=args.seed)
    elif args.cmd == "run":
        run_menu(q_path=args.q_path, seed=args.seed)


if __name__ == "__main__":
    main()