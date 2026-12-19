"""Typical human: opens rock, win-stay/lose-shift, no 3 in a row, 20% noise."""
import random
MOVES = ["rock", "paper", "scissors"]
NEXT  = dict(rock="paper", paper="scissors", scissors="rock")
BEATS = dict(rock="scissors", paper="rock", scissors="paper")

def play(me, them):
  if not me: return "rock" if random.random() < .5 else random.choice(MOVES)
  if random.random() < .2: v = random.choice(MOVES)
  elif BEATS[me[-1]] == them[-1]: v = me[-1]           # won: stay
  else: v = NEXT[me[-1]]                               # lost/drew: shift
  return NEXT[v] if me[-2:] == [v, v] else v           # avoid a 3rd repeat
