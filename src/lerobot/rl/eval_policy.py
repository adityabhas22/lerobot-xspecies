# !/usr/bin/env python

# Copyright 2025 The HuggingFace Inc. team. All rights reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
import logging

from lerobot.cameras import opencv  # noqa: F401
from lerobot.configs import parser
from lerobot.configs.train import TrainRLServerPipelineConfig
from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.policies.factory import make_policy
from lerobot.robots import (  # noqa: F401
    RobotConfig,
    make_robot_from_config,
    so100_follower,
)
from lerobot.teleoperators import (
    gamepad,  # noqa: F401
    so101_leader,  # noqa: F401
)

from .gym_manipulator import make_robot_env, make_processors, step_env_and_process_transition

from lerobot.processor import create_transition, TransitionKey

logging.basicConfig(level=logging.INFO)


def eval_policy(env, policy, env_processor, action_processor, n_episodes):
    print(f"\n{'='*60}")
    print(f"Starting evaluation for {n_episodes} episodes")
    print(f"{'='*60}\n")
    
    sum_reward_episode = []
    for episode_idx in range(n_episodes):
        print(f"Episode {episode_idx + 1}/{n_episodes} starting...")
        
        obs, info = env.reset()
        env_processor.reset()
        action_processor.reset()
        
        # Process initial observation
        transition = create_transition(observation=obs, info=info)
        transition = env_processor(transition)
        
        episode_reward = 0.0
        step_count = 0
        while True:
            # Get policy action
            action = policy.select_action(transition[TransitionKey.OBSERVATION])
            
            # Step environment with processors
            transition = step_env_and_process_transition(
                env=env,
                transition=transition,
                action=action,
                env_processor=env_processor,
                action_processor=action_processor
            )
            
            step_count += 1
            episode_reward += transition[TransitionKey.REWARD]
            
            if transition[TransitionKey.DONE] or transition[TransitionKey.TRUNCATED]:
                done_reason = "success" if transition[TransitionKey.DONE] else "truncated"
                print(f"  Episode {episode_idx + 1} ended after {step_count} steps ({done_reason}), reward: {episode_reward:.3f}")
                break
        
        sum_reward_episode.append(episode_reward)

    print(f"\n{'='*60}")
    print(f"EVALUATION COMPLETE")
    print(f"{'='*60}")
    print(f"Episode rewards: {sum_reward_episode}")
    print(f"Average reward: {sum(sum_reward_episode) / len(sum_reward_episode):.3f}")
    print(f"Success rate: {sum(1 for r in sum_reward_episode if r > 0) / len(sum_reward_episode):.1%}")
    print(f"{'='*60}\n")
    
    logging.info(f"Episode rewards: {sum_reward_episode}")
    logging.info(f"Average reward: {sum(sum_reward_episode) / len(sum_reward_episode):.3f}")


@parser.wrap()
def main(cfg: TrainRLServerPipelineConfig):
    env_cfg = cfg.env
    env, teleop_device = make_robot_env(env_cfg)
    dataset_cfg = cfg.dataset
    dataset = LeRobotDataset(repo_id=dataset_cfg.repo_id)
    dataset_meta = dataset.meta

    # Get pretrained policy path from policy config if available
    pretrained_path = cfg.policy.pretrained_path if cfg.policy and cfg.policy.pretrained_path else None
    
    policy = make_policy(
        cfg=cfg.policy,
        # env_cfg=cfg.env,
        ds_meta=dataset_meta,
    )
    
    if pretrained_path:
        policy = policy.from_pretrained(pretrained_path)
    
    policy.eval()
    
    # Create processors to transform observations/actions
    device = cfg.policy.device if cfg.policy and cfg.policy.device else "cpu"
    env_processor, action_processor = make_processors(env, teleop_device, env_cfg, device)

    eval_policy(env, policy=policy, env_processor=env_processor, action_processor=action_processor, n_episodes=10)


if __name__ == "__main__":
    main()
