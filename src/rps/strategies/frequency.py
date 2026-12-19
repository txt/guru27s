"Beat their most common move so far."
from collections import Counter
BEAT = dict(rock="paper", paper="scissors", scissors="rock")
def play(me, them):
  return BEAT[Counter(them).most_common(1)[0][0]] if them else "paper"
