"Assume they play win-stay, lose-shift; beat what that predicts."
NEXT = dict(rock="paper", paper="scissors", scissors="rock")
BEAT = dict(rock="paper", paper="scissors", scissors="rock")
BEATS = dict(rock="scissors", paper="rock", scissors="paper")
def play(me, them):
  if not them: return "paper"
  won = BEATS[them[-1]] == me[-1]
  return BEAT[them[-1] if won else NEXT[them[-1]]]
