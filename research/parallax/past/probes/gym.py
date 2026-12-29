"""Compare wrapper order without training or a policy."""
import gymnasium as gym

assert gym.__version__ == '1.4.0'
for outer in (True, False):
    stats, auto = gym.wrappers.RecordEpisodeStatistics, gym.wrappers.Autoreset
    base = gym.make('CartPole-v1', max_episode_steps=4)
    env = stats(auto(base)) if outer else auto(stats(base))
    try:
        env.reset(seed=18)
        lengths = []
        for i in range(14):
            _, _, term, trunc, info = env.step(i % 2)
            if term or trunc:
                lengths.append(int(info['episode']['l']))
        print('statistics outermost' if outer else 'autoreset outermost', lengths)
        assert lengths == ([4, 9, 14] if outer else [4, 4, 4])
    finally:
        env.close()
