"Tally, per last round (mine, theirs), what each throw has won."
import random
MOVES = ["rock", "paper", "scissors"]
BEATS = dict(rock="scissors", paper="rock", scissors="paper")

def play(me, them, won={}):
  if not me: won.clear()                      # new match: forget
  if len(me) > 1:                             # score the last round
    k = me[-2], them[-2], me[-1]
    won[k] = (won.get(k, 0) + (BEATS[me[-1]] == them[-1])
                            - (BEATS[them[-1]] == me[-1]))
  if not me: return random.choice(MOVES)
  return max((won.get((me[-1], them[-1], m), 0), 
              random.random(), 
              m)
             for m in MOVES)[2]
