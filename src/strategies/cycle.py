"rock -> paper -> scissors -> rock ..."
NEXT = dict(rock="paper", paper="scissors", scissors="rock")
def play(me, them): return NEXT[me[-1]] if me else "rock"
