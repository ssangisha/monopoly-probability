
# The Mathematics of Monopoly
# A Monte Carlo study of landing probabilities under Monopoly rules.

import random
from collections import deque

import numpy as np
import matplotlib.pyplot as plt


# ------------------------------------------------------------
# 1. Simulation settings
# ------------------------------------------------------------

# Fixed seeds make the experiments reproducible.
RANDOM_SEED = 42

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

NUMBER_OF_DICE_ROLLS = 100_000
NUMBER_OF_BASELINE_MOVEMENTS = 500_000
NUMBER_OF_FULL_SIMULATION_TURNS = 500_000


# ------------------------------------------------------------
# 2. Represent the Monopoly board
# ------------------------------------------------------------

# Board positions follow the standard 40-square layout.
board = [
    "GO",
    "Mediterranean Avenue",
    "Community Chest 1",
    "Baltic Avenue",
    "Income Tax",
    "Reading Railroad",
    "Oriental Avenue",
    "Chance 1",
    "Vermont Avenue",
    "Connecticut Avenue",
    "Jail / Just Visiting",
    "St. Charles Place",
    "Electric Company",
    "States Avenue",
    "Virginia Avenue",
    "Pennsylvania Railroad",
    "St. James Place",
    "Community Chest 2",
    "Tennessee Avenue",
    "New York Avenue",
    "Free Parking",
    "Kentucky Avenue",
    "Chance 2",
    "Indiana Avenue",
    "Illinois Avenue",
    "B. & O. Railroad",
    "Atlantic Avenue",
    "Ventnor Avenue",
    "Water Works",
    "Marvin Gardens",
    "Go To Jail",
    "Pacific Avenue",
    "North Carolina Avenue",
    "Community Chest 3",
    "Pennsylvania Avenue",
    "Short Line",
    "Chance 3",
    "Park Place",
    "Luxury Tax",
    "Boardwalk"
]


# ------------------------------------------------------------
# 3. Define the Chance and Community Chest decks
# ------------------------------------------------------------

# Card names are represented by short identifiers.
# Cards affecting money are retained in the decks, but their
# financial effects are outside the scope of this study.

chance_cards = [
    "boardwalk",
    "go",
    "illinois",
    "st_charles",
    "next_railroad",
    "next_railroad",
    "next_utility",
    "collect_50",
    "get_out_of_jail_free",
    "back_three",
    "jail",
    "repairs",
    "pay_15",
    "reading_railroad",
    "pay_each_player_50",
    "collect_150"
]

community_chest_cards = [
    "collect_100",
    "collect_50",
    "collect_10",
    "pay_50",
    "get_out_of_jail_free",
    "collect_10_from_each_player",
    "jail",
    "collect_20",
    "collect_100",
    "collect_100",
    "pay_100",
    "go",
    "collect_200",
    "pay_50",
    "street_repairs",
    "collect_25"
]


# Each deck is shuffled once and represented as a queue.
# A drawn card normally returns to the bottom of its deck.
# Get Out of Jail Free remains outside the deck until used.

random.shuffle(chance_cards)
random.shuffle(community_chest_cards)

chance_deck = deque(chance_cards)
community_chest_deck = deque(community_chest_cards)

# Store the original deck for each Get Out of Jail Free card held.
held_get_out_of_jail_cards = []


# ------------------------------------------------------------
# 4. Roll dice and move around the board
# ------------------------------------------------------------

def roll_dice():
    """Roll two independent six-sided dice."""

    die_1 = np.random.randint(1, 7)
    die_2 = np.random.randint(1, 7)

    total = die_1 + die_2
    is_double = die_1 == die_2

    return die_1, die_2, total, is_double


def move_player(current_position, dice_total):
    """Move a player forward, wrapping around the 40-square board."""

    return (current_position + dice_total) % len(board)


# ------------------------------------------------------------
# 5. Examine the theoretical and simulated dice probabilities
# ------------------------------------------------------------

def run_dice_experiment(number_of_rolls):
    """Compare simulated dice totals with their theoretical probabilities."""

    frequencies = {total: 0 for total in range(2, 13)}

    for _ in range(number_of_rolls):
        _, _, total, _ = roll_dice()
        frequencies[total] += 1

    # The number of combinations that produce each dice total.
    combinations = {
        2: 1,
        3: 2,
        4: 3,
        5: 4,
        6: 5,
        7: 6,
        8: 5,
        9: 4,
        10: 3,
        11: 2,
        12: 1
    }

    print("\nDICE PROBABILITY EXPERIMENT")
    print("Number of rolls:", number_of_rolls)

    print("\nTheoretical vs Simulated Probabilities")

    for total in range(2, 13):

        theoretical = combinations[total] / 36 * 100
        simulated = frequencies[total] / number_of_rolls * 100

        print(
            f"Total {total:2}: "
            f"Theoretical = {theoretical:6.2f}%, "
            f"Simulated = {simulated:6.2f}%"
        )


# ------------------------------------------------------------
# 6. Run the simplified baseline simulation
# ------------------------------------------------------------

def run_baseline_simulation(number_of_movements):
    """
    Simulate ordinary dice movement around the board.

    This baseline excludes special Monopoly rules, including
    doubles, Jail, Chance and Community Chest cards.
    """

    position = 0

    frequencies = np.zeros(len(board), dtype=np.int64)

    for _ in range(number_of_movements):

        _, _, dice_total, _ = roll_dice()

        position = move_player(position, dice_total)

        # Count the destination of each movement.
        # The initial GO position is not counted as a landing.
        frequencies[position] += 1

    return frequencies


# ------------------------------------------------------------
# 7. Draw cards and apply their movement effects
# ------------------------------------------------------------

def draw_card(deck):
    """
    Draw the top card and move it to the bottom of the deck.

    A Get Out of Jail Free card is removed until it is used.
    """

    card = deck.popleft()

    if card != "get_out_of_jail_free":
        deck.append(card)

    return card


def apply_chance_card(card, position):
    """Apply the movement effect of a Chance card."""

    sent_to_jail = False

    if card == "go":
        position = 0

    elif card == "boardwalk":
        position = 39

    elif card == "illinois":
        position = 24

    elif card == "st_charles":
        position = 11

    elif card == "reading_railroad":
        position = 5

    elif card == "next_railroad":

        # Find the next railroad in the direction of movement.
        if position < 5 or position >= 35:
            position = 5
        elif position < 15:
            position = 15
        elif position < 25:
            position = 25
        else:
            position = 35

    elif card == "next_utility":

        if position < 12 or position >= 28:
            position = 12
        else:
            position = 28

    elif card == "back_three":
        position = (position - 3) % len(board)

    elif card == "jail":
        position = 10
        sent_to_jail = True

    # Other Chance cards do not change the player's position.
    return position, sent_to_jail


def apply_community_chest_card(card, position):
    """Apply the movement effect of a Community Chest card."""

    sent_to_jail = False

    if card == "go":
        position = 0

    elif card == "jail":
        position = 10
        sent_to_jail = True

    # Other Community Chest cards do not change the position.
    return position, sent_to_jail


# ------------------------------------------------------------
# 8. Resolve card squares, including chained card movements
# ------------------------------------------------------------

def resolve_card_landing(
    position,
    chance_deck,
    community_chest_deck,
    held_cards
):
    """
    Draw and apply a card whenever the player reaches a card square.

    If a card moves the player to another card square, resolve
    that second card before recording the final destination.
    """

    while True:

        previous_position = position
        sent_to_jail = False

        # Chance squares are at positions 7, 22 and 36.
        if position in [7, 22, 36]:

            card = draw_card(chance_deck)

            if card == "get_out_of_jail_free":
                held_cards.append("chance")

            position, sent_to_jail = apply_chance_card(
                card, position
            )

        # Community Chest squares are at positions 2, 17 and 33.
        elif position in [2, 17, 33]:

            card = draw_card(community_chest_deck)

            if card == "get_out_of_jail_free":
                held_cards.append("community_chest")

            position, sent_to_jail = apply_community_chest_card(
                card, position
            )

        else:
            break

        # A Jail card ends the movement immediately.
        if sent_to_jail:
            return position, True

        # A card without a movement effect ends card resolution.
        if position == previous_position:
            break

    return position, False


# ------------------------------------------------------------
# 9. Handle Jail entry and release
# ------------------------------------------------------------

def check_go_to_jail(position):
    """Move the player directly to Jail if they land on Go To Jail."""

    if position == 30:
        return 10, True

    return position, False


def attempt_jail_release(jail_attempts):
    """
    Give a jailed player an opportunity to roll doubles.

    On the third unsuccessful attempt, the player pays bail
    and moves using that third roll.
    """

    die_1, die_2, dice_total, is_double = roll_dice()

    jail_attempts += 1

    if is_double:
        return False, jail_attempts, dice_total, "doubles"

    if jail_attempts >= 3:
        return False, jail_attempts, dice_total, "bail"

    return True, jail_attempts, 0, "stay"


def return_jail_free_card(chance_deck, community_chest_deck, held_cards):
    """Return a used Get Out of Jail Free card to its original deck."""

    if not held_cards:
        return False

    original_deck = held_cards.pop(0)

    if original_deck == "chance":
        chance_deck.append("get_out_of_jail_free")
    else:
        community_chest_deck.append("get_out_of_jail_free")

    return True


# ------------------------------------------------------------
# 10. Resolve one completed movement
# ------------------------------------------------------------

def resolve_player_movement(
    position,
    dice_total,
    chance_deck,
    community_chest_deck,
    held_cards
):
    """
    Move the player, apply Go To Jail and resolve any card effects.

    Returns the final destination and whether the player
    was sent to Jail.
    """

    position = move_player(position, dice_total)

    position, sent_to_jail = check_go_to_jail(position)

    if sent_to_jail:
        return position, True

    position, sent_to_jail = resolve_card_landing(
        position,
        chance_deck,
        community_chest_deck,
        held_cards
    )

    return position, sent_to_jail


# ------------------------------------------------------------
# 11. Simulate a complete player turn
# ------------------------------------------------------------

def play_turn(
    position,
    in_jail,
    jail_attempts,
    chance_deck,
    community_chest_deck,
    held_cards
):
    """
    Simulate one complete player turn.

    Record final destinations after each dice movement and
    distinguish ordinary Jail visits from actual Jail entries.
    """

    landings = []
    jail_entries = 0
    just_visiting = 0

    # Handle a player who starts the turn in Jail.
    if in_jail:

        used_card = return_jail_free_card(
            chance_deck,
            community_chest_deck,
            held_cards
        )

        if used_card:
            in_jail = False
            jail_attempts = 0

        else:
            still_in_jail, jail_attempts, dice_total, reason = (
                attempt_jail_release(jail_attempts)
            )

            if still_in_jail:
                return (
                    position, True, jail_attempts,
                    landings, jail_entries, just_visiting
                )

            in_jail = False
            jail_attempts = 0

            position, sent_to_jail = resolve_player_movement(
                position,
                dice_total,
                chance_deck,
                community_chest_deck,
                held_cards
            )

            landings.append(position)

            if sent_to_jail:
                in_jail = True
                jail_entries += 1
                jail_attempts = 0

            elif position == 10:
                just_visiting += 1

            return (
                position, in_jail, jail_attempts,
                landings, jail_entries, just_visiting
            )

    # Normal turn rules.
    consecutive_doubles = 0

    while True:

        _, _, dice_total, is_double = roll_dice()

        if is_double:
            consecutive_doubles += 1
        else:
            consecutive_doubles = 0

        # Three consecutive doubles send the player to Jail.
        if consecutive_doubles == 3:

            position = 10
            in_jail = True
            jail_attempts = 0

            landings.append(position)
            jail_entries += 1

            break

        position, sent_to_jail = resolve_player_movement(
            position,
            dice_total,
            chance_deck,
            community_chest_deck,
            held_cards
        )

        landings.append(position)

        if sent_to_jail:
            in_jail = True
            jail_attempts = 0
            jail_entries += 1
            break

        # Landing on square 10 without being sent to Jail
        # counts as an ordinary Just Visiting landing.
        if position == 10:
            just_visiting += 1

        if not is_double:
            break

    return (
        position, in_jail, jail_attempts,
        landings, jail_entries, just_visiting
    )

# ------------------------------------------------------------
# 12. Run the full Monopoly simulation
# ------------------------------------------------------------

def run_full_simulation(number_of_turns):
    """
    Simulate Monopoly movement with dice, doubles, Jail rules
    and Chance and Community Chest card effects.

    Financial transactions and property ownership are excluded.
    """

    position = 0
    in_jail = False
    jail_attempts = 0

    # Each simulation gets its own shuffled decks and card holdings.
    local_chance_cards = chance_cards.copy()
    local_community_cards = community_chest_cards.copy()

    random.shuffle(local_chance_cards)
    random.shuffle(local_community_cards)

    local_chance_deck = deque(local_chance_cards)
    local_community_deck = deque(local_community_cards)

    held_cards = []

    frequencies = np.zeros(len(board), dtype=np.int64)

    total_jail_entries = 0
    total_just_visiting = 0

    for _ in range(number_of_turns):

        (
            position,
            in_jail,
            jail_attempts,
            turn_landings,
            turn_jail_entries,
            turn_just_visiting
        ) = play_turn(
            position,
            in_jail,
            jail_attempts,
            local_chance_deck,
            local_community_deck,
            held_cards
        )

        for landing in turn_landings:
            frequencies[landing] += 1

        total_jail_entries += turn_jail_entries
        total_just_visiting += turn_just_visiting

    return (
        frequencies,
        total_jail_entries,
        total_just_visiting
    )

# ------------------------------------------------------------
# 13. Calculate and display landing probabilities
# ------------------------------------------------------------

def calculate_probabilities(frequencies):
    """Convert landing counts into percentages."""

    total_landings = int(np.sum(frequencies))

    if total_landings == 0:
        raise ValueError("The simulation produced no recorded landings.")

    probabilities = frequencies / total_landings * 100

    return probabilities, total_landings


def display_results(title, frequencies):
    """Print landing counts and estimated probabilities."""

    probabilities, total_landings = calculate_probabilities(frequencies)

    print(f"\n{title}")
    print("Total recorded landings:", total_landings)

    for position, frequency in enumerate(frequencies):

        print(
            f"{board[position]:28} "
            f"{frequency:8,} "
            f"({probabilities[position]:.3f}%)"
        )

    highest_position = int(np.argmax(frequencies))

    print("\nMost frequently landed-on square:")
    print(board[highest_position])
    print(f"Estimated probability: {probabilities[highest_position]:.3f}%")

    return probabilities


# ------------------------------------------------------------
# 14. Compare the baseline and full Monopoly models
# ------------------------------------------------------------

def compare_simulations(baseline_probabilities, full_probabilities):

    print("\nBASELINE VS FULL MONOPOLY MODEL")
    print(
        f"{'Board Square':28} "
        f"{'Baseline':>12} "
        f"{'Full Rules':>12}"
    )

    for position in range(len(board)):

        print(
            f"{board[position]:28} "
            f"{baseline_probabilities[position]:11.3f}% "
            f"{full_probabilities[position]:11.3f}%"
        )


# ------------------------------------------------------------
# 15. Visualise the landing probabilities
# ------------------------------------------------------------

def create_landing_chart(baseline_probabilities, full_probabilities):
    """
    Compare the landing probability of each square under
    the simplified baseline and full movement model.
    """

    positions = np.arange(len(board))
    bar_width = 0.4

    plt.figure(figsize=(17, 8))

    plt.bar(
        positions - bar_width / 2,
        baseline_probabilities,
        bar_width,
        label="Baseline"
    )

    plt.bar(
        positions + bar_width / 2,
        full_probabilities,
        bar_width,
        label="Full Monopoly Rules"
    )

    plt.axhline(
        y=2.5,
        linestyle="--",
        linewidth=1,
        label="Uniform baseline (2.5%)"
    )

    plt.xticks(
        positions,
        board,
        rotation=90
    )

    plt.ylabel("Landing probability (%)")
    plt.xlabel("Monopoly board square")
    plt.title("Landing Probabilities: Baseline vs Full Monopoly Rules")

    plt.legend()
    plt.tight_layout()

    plt.savefig("monopoly_landing_probabilities.png", dpi=300)

    plt.show()


# ------------------------------------------------------------
# 16. Main experiment
# ------------------------------------------------------------

def main():

    print("=" * 65)
    print("THE MATHEMATICS OF MONOPOLY")
    print("=" * 65)

    print("\nNumber of board positions:", len(board))
    print("Random seed:", RANDOM_SEED)

    # First examine the distribution of two dice.
    run_dice_experiment(NUMBER_OF_DICE_ROLLS)

    # Run the simplified baseline model.
    print("\nRunning baseline simulation...")

    baseline_frequencies = run_baseline_simulation(
        NUMBER_OF_BASELINE_MOVEMENTS
    )

    baseline_probabilities = display_results(
        "BASELINE SIMULATION RESULTS",
        baseline_frequencies
    )

    # Run the model with Monopoly's movement and Jail rules.
    print("\nRunning full Monopoly simulation...")

    (
    full_frequencies,
    total_jail_entries,
    total_just_visiting
    ) = run_full_simulation(NUMBER_OF_FULL_SIMULATION_TURNS)

    full_probabilities = display_results(
        "FULL MONOPOLY SIMULATION RESULTS",
        full_frequencies
    )

    print("\nAdditional Jail Statistics")
    print(f"Times sent to Jail: {total_jail_entries:,}")
    print(f"Ordinary Just Visiting landings: {total_just_visiting:,}")
    print(
        f"Total Jail-square landings: "
        f"{total_jail_entries + total_just_visiting:,}"
    )

    # Compare the two models.
    compare_simulations(
        baseline_probabilities,
        full_probabilities
    )

    # Save a visual comparison of the results.
    create_landing_chart(
        baseline_probabilities,
        full_probabilities
    )

    print("\nExperiment completed.")
    print("Chart saved as monopoly_landing_probabilities.png")


if __name__ == "__main__":
    main()
