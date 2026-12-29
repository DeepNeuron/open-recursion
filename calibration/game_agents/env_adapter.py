"""Headless Craftax, optional dependencies imported only for live smoke tests."""
from importlib.metadata import version
from .oracle import Frame, SIZE, DAMAGE, DEFEAT


class Craftax:
    def __init__(self):
        for name, pin in (("craftax", "1.7.0"), ("jax", "0.12.2"),
                          ("jaxlib", "0.12.2"), ("flax", "0.12.12")):
            if version(name) != pin:
                raise RuntimeError(f"require {name}=={pin}")
        import jax
        from craftax.craftax.constants import Action, Achievement
        from craftax.craftax.envs.craftax_symbolic_env import CraftaxSymbolicEnvNoAutoReset
        from craftax.craftax.glyph_renderer import render_craftax_glyphs
        self.random = jax.random
        self.render = render_craftax_glyphs
        self.env = CraftaxSymbolicEnvNoAutoReset()
        self.params = self.env.default_params
        self.actions = tuple(Action(i).name for i in range(len(Action)))
        if (len(self.actions), len(Achievement), Achievement.DAMAGE_NECROMANCER.value,
                Achievement.DEFEAT_NECROMANCER.value) != (43, SIZE, DAMAGE, DEFEAT):
            raise RuntimeError("game schema drift")
        self.done = True

    def _key(self):
        self.key, subkey = self.random.split(self.key)
        return subkey

    def _frame(self, reward):
        return Frame(self.render(self.state), tuple(self.state.achievements.tolist()),
                     int(self.state.player_level), float(reward), self.done)

    def reset(self, seed):
        if type(seed) is not int or not 0 <= seed < 2**32:
            raise ValueError("invalid seed")
        self.key = self.random.PRNGKey(seed)
        _, self.state = self.env.reset(self._key(), self.params)
        self.done = False
        return self._frame(0)

    def step(self, action):
        if self.done:
            raise RuntimeError("reset required")
        index = self.actions.index(action)
        _, self.state, reward, done, _ = self.env.step(
            self._key(), self.state, index, self.params)
        self.done = bool(done)
        return self._frame(reward)
