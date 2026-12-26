from WordTile import WordTile
from Game import Game
import Constants
from colorama import just_fix_windows_console

from setup import init_full_clue_set
from spymaster import best_clue_for_two_words, good_calc_2, good_calc_3, launch_machine_1_spymaster
from visual import clear_terminal
from human import launch_operative, launch_human_spymaster

def main():
    # Overwrite secret file that writes answers for all clues
    with open("secret_clue/secret_clue.txt", "w") as _:
        pass
    just_fix_windows_console() # Enables ANSI escapes nodes needed for clearing terminal, must run from terminal

    # Set Spymaster Based off Config
    spymaster_fun = launch_human_spymaster if Constants.SPYMASTER == Constants.HUMAN else launch_machine_1_spymaster

    # Set Blue to go First
    turn_player = Constants.BLUE_TURN

    # Initialize Game State
    game_state = Game(turn_player)

    # Set Clue set
    init_full_clue_set(game_state)

    # Create Fake Test Board
    game_state.board = create_test_board_1(game_state)

    # Test Cases
    print_test_case_results(game_state)

    # Runt the Normal Game on Fake Board
    run = True
    while run:
        spymaster_fun(game_state)
        print("Hiding Spymaster Board")
        clear_terminal()
        if launch_operative(game_state):
            run = False
        game_state.turn_player = Constants.RED_TURN if game_state.turn_player == Constants.BLUE_TURN else Constants.BLUE_TURN
    print("Game Over!")

def print_test_case_results(game_state):
    best_clue = best_clue_for_two_words("CAPITAL", "ENGLAND", game_state, good_calc_2)
    print(best_clue)
    best_clue = best_clue_for_two_words("CAPITAL", "ENGLAND", game_state, good_calc_3)
    print(best_clue)

    best_clue = best_clue_for_two_words("ENGLAND", "MASS", game_state, good_calc_2)
    print(best_clue)
    best_clue = best_clue_for_two_words("ENGLAND", "MASS", game_state, good_calc_3)
    print(best_clue)

    best_clue = best_clue_for_two_words("HAM", "DUCK", game_state, good_calc_2)
    print(best_clue)
    best_clue = best_clue_for_two_words("HAM", "DUCK", game_state, good_calc_3)
    print(best_clue)

    best_clue = best_clue_for_two_words("BERMUDA", "ENGLAND", game_state, good_calc_2)
    print(best_clue)
    best_clue = best_clue_for_two_words("BERMUDA", "ENGLAND", game_state, good_calc_3)
    print(best_clue)

    best_clue = best_clue_for_two_words("GHOST", "BERMUDA", game_state, good_calc_2)
    print(best_clue)
    best_clue = best_clue_for_two_words("GHOST", "BERMUDA", game_state, good_calc_3)
    print(best_clue)

    best_clue = best_clue_for_two_words("GOLD", "CHOCOLATE", game_state, good_calc_2)
    print(best_clue)
    best_clue = best_clue_for_two_words("GOLD", "CHOCOLATE", game_state, good_calc_3)
    print(best_clue)

    best_clue = best_clue_for_two_words("GOLD", "PLASTIC", game_state, good_calc_2)
    print(best_clue)
    best_clue = best_clue_for_two_words("GOLD", "PLASTIC", game_state, good_calc_3)
    print(best_clue)

    best_clue = best_clue_for_two_words("CONCERT", "TEACHER", game_state, good_calc_2)
    print(best_clue)
    best_clue = best_clue_for_two_words("CONCERT", "TEACHER", game_state, good_calc_3)
    print(best_clue)

    best_clue = best_clue_for_two_words("BACK", "PIN", game_state, good_calc_2)
    print(best_clue)
    best_clue = best_clue_for_two_words("BACK", "PIN", game_state, good_calc_3)
    print(best_clue)

    best_clue = best_clue_for_two_words("OLIVE", "MAPLE", game_state, good_calc_2)
    print(best_clue)
    best_clue = best_clue_for_two_words("OLIVE", "MAPLE", game_state, good_calc_3)
    print(best_clue)

    best_clue = best_clue_for_two_words("PIN", "PLASTIC", game_state, good_calc_2)
    print(best_clue)
    best_clue = best_clue_for_two_words("PIN", "PLASTIC", game_state, good_calc_3)
    print(best_clue)

    best_clue = best_clue_for_two_words("BACK", "TEACHER", game_state, good_calc_2)
    print(best_clue)
    best_clue = best_clue_for_two_words("BACK", "TEACHER", game_state, good_calc_3)
    print(best_clue)

def create_test_board_1(game_state):
    board = []        # RED TILES
    w1 = WordTile("MUG", Constants.RED_AGENT, Constants.RED)
    board.append(w1)
    w2 = WordTile("GHOST", Constants.RED_AGENT, Constants.RED)
    board.append(w2)
    w3 = WordTile("CAPITAL", Constants.RED_AGENT, Constants.RED)
    board.append(w3)
    w4 = WordTile("HAM", Constants.RED_AGENT, Constants.RED)
    board.append(w4)
    w5 = WordTile("BERMUDA", Constants.RED_AGENT, Constants.RED)
    board.append(w5)
    w6 = WordTile("DUCK", Constants.RED_AGENT, Constants.RED)
    board.append(w6)
    w7 = WordTile("ENGLAND", Constants.RED_AGENT, Constants.RED)
    board.append(w7)
    w8 = WordTile("MASS", Constants.RED_AGENT, Constants.RED)
    board.append(w8)

    # BLUE TILES
    w9 = WordTile("PIN", Constants.BLUE_AGENT, Constants.BLUE)
    board.append(w9)
    w10 = WordTile("OLIVE", Constants.BLUE_AGENT, Constants.BLUE)
    board.append(w10)
    w11 = WordTile("MAPLE", Constants.BLUE_AGENT, Constants.BLUE)
    board.append(w11)
    w12 = WordTile("PLASTIC", Constants.BLUE_AGENT, Constants.BLUE)
    board.append(w12)
    w13 = WordTile("GOLD", Constants.BLUE_AGENT, Constants.BLUE)
    board.append(w13)
    w14 = WordTile("BACK", Constants.BLUE_AGENT, Constants.BLUE)
    board.append(w14)
    w15 = WordTile("TEACHER", Constants.BLUE_AGENT, Constants.BLUE)
    board.append(w15)
    w16 = WordTile("CHOCOLATE", Constants.BLUE_AGENT, Constants.BLUE)
    board.append(w16)
    w17 = WordTile("CONCERT", Constants.BLUE_AGENT, Constants.BLUE)
    board.append(w17)

    # INNOCENT TILES
    w18 = WordTile("WATER", Constants.INNOCENT_BYSTANDER, Constants.PEACH)
    board.append(w18)
    w19 = WordTile("EYE", Constants.INNOCENT_BYSTANDER, Constants.PEACH)
    board.append(w19)
    w20 = WordTile("TOKYO", Constants.INNOCENT_BYSTANDER, Constants.PEACH)
    board.append(w20)
    w21 = WordTile("BELL", Constants.INNOCENT_BYSTANDER, Constants.PEACH)
    board.append(w21)
    w22 = WordTile("DRILL", Constants.INNOCENT_BYSTANDER, Constants.PEACH)
    board.append(w22)
    w23 = WordTile("PIE", Constants.INNOCENT_BYSTANDER, Constants.PEACH)
    board.append(w23)
    w24 = WordTile("LIMOUSINE", Constants.INNOCENT_BYSTANDER, Constants.PEACH)
    board.append(w24)

    # Assassin
    w25 = WordTile("JAM", Constants.ASSASSIN, Constants.BLACK)
    board.append(w25)

    game_state.red_words = [w.word for w in board if w.tile == Constants.RED_AGENT]
    game_state.blue_words = [w.word for w in board if w.tile == Constants.BLUE_AGENT]
    game_state.innocent_words = [w.word for w in board if w.tile == Constants.INNOCENT_BYSTANDER]
    game_state.assassin = next(w.word for w in board if w.tile == Constants.ASSASSIN)
    return board




if __name__ == "__main__":
    main()