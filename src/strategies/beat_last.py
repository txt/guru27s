"Play what beats their last move."
BEAT = dict(rock="paper", paper="scissors", scissors="rock")
def play(me, them): return BEAT[them[-1]] if them else "paper"
