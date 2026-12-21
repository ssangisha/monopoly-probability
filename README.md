# The Mathematics of Monopoly

A Python probability project exploring how Monopoly rules influence the likelihood of landing on different board squares.

## Research Question

Which Monopoly square has the highest probability of being landed on, and how do the game's rules influence that probability?

## Initial Prediction

Before running the simulation, I predicted that Jail would be the most frequently landed-on square.

**Confidence: 75%**

This prediction was recorded before the simulation was run.

## Probability Concepts

- Equally likely outcomes
- Probability distributions
- Random variables
- Random walks
- Monte Carlo simulation
- Sampling and pseudo-random numbers

## Tools and Libraries

- Python
- NumPy
- Pandas
- Matplotlib

## Project Approach

I built two Python simulation models to compare landing probabilities.

**1. Baseline model**

A player moves around the 40-square board using two six-sided dice, without Monopoly-specific movement rules.

**2. Full Monopoly model**

The second model includes:
- Doubles and extra rolls
- Three consecutive doubles sending the player to Jail
- Jail release attempts
- Chance and Community Chest movement effects
- Get Out of Jail Free card handling

Both models used a random seed of 42. The baseline model recorded 500,000 movements, while the full model simulated 500,000 turns.

## Results

The baseline model produced landing probabilities close to 2.5% for each square.

When Monopoly rules were introduced, the distribution changed significantly.

**Jail / Just Visiting was the most frequently landed-on square, with a landing frequency of 6.205%.**

Other frequently visited squares included:

| Square | Landing frequency |
|---|---:|
| Jail / Just Visiting | 6.205% |
| Illinois Avenue | 3.171% |
| GO | 3.120% |

The simulation recorded 558,374 landings in the full model because doubles can give a player additional rolls.

The 6.205% figure combines actual Jail entries and ordinary Just Visiting landings.

## Conclusion

My initial prediction was supported by the simulation. Jail had the highest landing frequency in the full Monopoly model.

The experiment showed how game rules and movement effects can change the probability distribution, even when movement begins with equally likely dice outcomes.

## Project Limitations

This is a single-player movement simulation. It does not model property ownership, rent, money management, interactions between players, or game-ending conditions. The results are estimates from the simulated model and may vary with different random seeds or rule interpretations.

## Reproducibility

- Random seed: 42
- Dice experiment: 100,000 rolls
- Baseline simulation: 500,000 movements
- Full Monopoly simulation: 500,000 turns

Run the project using:

```bash
python main.py
```

The program generates a comparison chart of landing probabilities saved as `monopoly_landing_probabilities.png`.