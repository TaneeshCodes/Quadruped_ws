import argparse
import os

from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import CheckpointCallback
from stable_baselines3.common.monitor import Monitor

from dingo_coppelia_env import DingoCoppeliaEnv


def main():
    parser = argparse.ArgumentParser(description='Train PPO on Dingo in CoppeliaSim')
    parser.add_argument('--timesteps', type=int, default=20000)
    parser.add_argument('--target-vx', type=float, default=0.30)
    parser.add_argument('--resume', type=str, default=None, help='Path to checkpoint .zip to resume from')
    parser.add_argument('--save-dir', type=str, default=os.path.join(os.path.dirname(__file__), '..', 'models'))
    args = parser.parse_args()

    os.makedirs(args.save_dir, exist_ok=True)
    ckpt_dir = os.path.join(args.save_dir, 'checkpoints')
    os.makedirs(ckpt_dir, exist_ok=True)

    env = Monitor(DingoCoppeliaEnv(target_vx=args.target_vx))

    checkpoint_cb = CheckpointCallback(
        save_freq=5000,
        save_path=ckpt_dir,
        name_prefix='dingo_ppo',
    )

    if args.resume:
        print(f'Resuming PPO from {args.resume}')
        model = PPO.load(args.resume, env=env)
        reset_num_timesteps = False
    else:
        model = PPO(
            'MlpPolicy',
            env,
            verbose=1,
            n_steps=512,
            batch_size=64,
            n_epochs=10,
            learning_rate=3e-4,
            gamma=0.99,
            gae_lambda=0.95,
        )
        reset_num_timesteps = True

    try:
        model.learn(
            total_timesteps=args.timesteps,
            callback=checkpoint_cb,
            reset_num_timesteps=reset_num_timesteps,
        )
        out_path = os.path.join(args.save_dir, 'dingo_ppo.zip')
        model.save(out_path)
        print(f'Saved trained policy to {out_path}')
    finally:
        env.close()


if __name__ == '__main__':
    main()
