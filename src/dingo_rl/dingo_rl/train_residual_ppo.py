import argparse
import os

from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import CheckpointCallback
from stable_baselines3.common.monitor import Monitor

from dingo_residual_env import DingoResidualCoppeliaEnv


def main():
    parser = argparse.ArgumentParser(description='Train Residual PPO on top of analytical Dingo gait')
    parser.add_argument('--timesteps', type=int, default=100000)
    parser.add_argument('--stairs', action='store_true', help='Spawn stairs and train stair climbing')
    parser.add_argument('--vx-min', type=float, default=None)
    parser.add_argument('--vx-max', type=float, default=None)
    parser.add_argument('--wz-min', type=float, default=None)
    parser.add_argument('--wz-max', type=float, default=None)
    parser.add_argument('--residual-scale', type=float, default=None)
    parser.add_argument('--resume', type=str, default=None, help='Path to checkpoint .zip to resume from')
    parser.add_argument('--save-dir', type=str, default=os.path.join(os.path.dirname(__file__), '..', 'models'))
    args = parser.parse_args()

    if args.stairs:
        vx_min = -0.35 if args.vx_min is None else args.vx_min
        vx_max = 0.45 if args.vx_max is None else args.vx_max
        if args.vx_min is None and args.vx_max is None:
            vx_min, vx_max = 0.15, 0.45
        wz_min = -0.20 if args.wz_min is None else args.wz_min
        wz_max = 0.20 if args.wz_max is None else args.wz_max
        res_scale = 0.10 if args.residual_scale is None else args.residual_scale
        ckpt_subdir = 'checkpoints_stairs'
        ckpt_prefix = 'dingo_stairs'
        final_name = 'dingo_ppo_stairs.zip'
    else:
        vx_min = -0.35 if args.vx_min is None else args.vx_min
        vx_max = 0.45 if args.vx_max is None else args.vx_max
        wz_min = -1.0 if args.wz_min is None else args.wz_min
        wz_max = 1.0 if args.wz_max is None else args.wz_max
        res_scale = 0.03 if args.residual_scale is None else args.residual_scale
        ckpt_subdir = 'checkpoints_residual'
        ckpt_prefix = 'dingo_residual'
        final_name = 'dingo_ppo_residual.zip'

    os.makedirs(args.save_dir, exist_ok=True)
    ckpt_dir = os.path.join(args.save_dir, ckpt_subdir)
    os.makedirs(ckpt_dir, exist_ok=True)

    env = Monitor(
        DingoResidualCoppeliaEnv(
            residual_scale=res_scale,
            vx_range=(vx_min, vx_max),
            wz_range=(wz_min, wz_max),
            stairs=args.stairs,
        )
    )

    checkpoint_cb = CheckpointCallback(
        save_freq=5000,
        save_path=ckpt_dir,
        name_prefix=ckpt_prefix,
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
        out_path = os.path.join(args.save_dir, final_name)
        model.save(out_path)
        print(f'Saved trained residual policy to {out_path}')
    finally:
        env.close()


if __name__ == '__main__':
    main()
