import argparse
import os
import time

from stable_baselines3 import PPO
from dingo_coppelia_env import DingoCoppeliaEnv


def main():
    default_model = os.path.join(os.path.dirname(__file__), '..', 'models', 'dingo_ppo.zip')
    parser = argparse.ArgumentParser(description='Evaluate trained PPO policy on Dingo in CoppeliaSim')
    parser.add_argument('--model', type=str, default=default_model)
    parser.add_argument('--episodes', type=int, default=3)
    args = parser.parse_args()

    env = DingoCoppeliaEnv()
    model = PPO.load(args.model)

    try:
        for ep in range(args.episodes):
            obs, _ = env.reset()
            total_reward = 0.0
            done = False
            while not done:
                action, _ = model.predict(obs, deterministic=True)
                obs, reward, terminated, truncated, info = env.step(action)
                total_reward += reward
                done = terminated or truncated
                time.sleep(0.01)
            print(f'Episode {ep + 1}: reward={total_reward:.2f}, final_x={info["x"]:.2f} m')
    finally:
        env.close()


if __name__ == '__main__':
    main()
