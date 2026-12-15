"""Win-stay, lose-shift: how people play (Zhejiang, 2014). After a win,
repeat; after a loss or draw, move on in rock -> paper -> scissors."""
NEXT = dict(rock="paper", paper="scissors", scissors="rock")
BEATS = dict(rock="scissors", paper="rock", scissors="paper")
def play(me, them):
  if not me: return "rock"
  return me[-1] if BEATS[me[-1]] == them[-1] else NEXT[me[-1]]
