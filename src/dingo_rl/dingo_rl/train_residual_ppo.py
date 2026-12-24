import argparse
import os

from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import CheckpointCallback
from stable_baselines3.common.monitor import Monitor

from dingo_residual_env import DingoResidualCoppeliaEnv


def main():
    parser = argparse.ArgumentParser(description='Train Residual PPO on top of analytical Dingo gait')
    parser.add_argument('--timesteps', type=int, default=100000)
    parser.add_argument('--vx-min', type=float, default=-0.35)
    parser.add_argument('--vx-max', type=float, default=0.0)
    parser.add_argument('--resume', type=str, default=None, help='Path to checkpoint .zip to resume from')
    parser.add_argument('--save-dir', type=str, default=os.path.join(os.path.dirname(__file__), '..', 'models'))
    args = parser.parse_args()

    os.makedirs(args.save_dir, exist_ok=True)
    ckpt_dir = os.path.join(args.save_dir, 'checkpoints_residual')
    os.makedirs(ckpt_dir, exist_ok=True)

    env = Monitor(DingoResidualCoppeliaEnv(vx_range=(args.vx_min, args.vx_max)))

    checkpoint_cb = CheckpointCallback(
        save_freq=5000,
        save_path=ckpt_dir,
        name_prefix='dingo_residual',
    )

    if args.resume:
        print(f'Resuming Residual PPO from {args.resume}')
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
        out_path = os.path.join(args.save_dir, 'dingo_ppo_residual.zip')
        model.save(out_path)
        print(f'Saved trained residual policy to {out_path}')
    finally:
        env.close()


if __name__ == '__main__':
    main()
