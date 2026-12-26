import random

from Game import Game
import Constants
from colorama import just_fix_windows_console
from human import launch_human_spymaster, launch_operative
from spymaster import launch_machine_1_spymaster
from setup import setup_game, init_full_clue_set
from visual import clear_terminal

def main():
    # Overwrite secret file that writes answers for all clues
    with open("secret_clue/secret_clue.txt", "w") as _:
        pass
    just_fix_windows_console() # Enables ANSI escapes nodes needed for clearing terminal, must run from terminal

    # Set Spymaster Based off Config
    spymaster_fun = launch_human_spymaster if Constants.SPYMASTER == Constants.HUMAN else launch_machine_1_spymaster

    # Set Random Turn Player to go First
    turn_player = random.choice([Constants.RED_TURN, Constants.BLUE_TURN])

    # Initialize Game State
    game_state = Game(turn_player)

    # Set up the Game (Random Cards)
    setup_game(game_state)

    # Set Clue Set
    init_full_clue_set(game_state)

    run = True
    while run:
        spymaster_fun(game_state)
        clear_terminal()
        if launch_operative(game_state):
            run = False
        game_state.turn_player = Constants.RED_TURN if game_state.turn_player == Constants.BLUE_TURN else Constants.BLUE_TURN
    print("Game Over!")

if __name__ == "__main__":
    main()
