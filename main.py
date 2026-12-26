import random

from WordTile import WordTile
from Game import Game
import Constants
from colorama import just_fix_windows_console
import numpy as np
from gensim.models import KeyedVectors
import os
from itertools import combinations
from functools import lru_cache

model = KeyedVectors.load(
    "cluewords/GoogleNews-CLUESET.kv",
    mmap='r'
)

def setup_game(game_state):
    print("Welcome to Codenames!")
    print()

    tiles = prepare_tiles(game_state)
    words = prepare_words()
    board = pair_words_with_tiles(game_state, words, tiles)
    game_state.board = board

    output_public_board_state(board)
    print()

# Returns a list with the 25 tile values randomly assigned. Assigns the double agent tile.
def prepare_tiles(game_state):
    tiles = [Constants.ASSASSIN]
    if game_state.turn_player == Constants.BLUE_TURN:
        tiles.append(Constants.BLUE_AGENT)
    else:
        tiles.append(Constants.RED_AGENT)
    for i in range (0, 8):
        tiles.append(Constants.BLUE_AGENT)
        tiles.append(Constants.RED_AGENT)
        tiles.append(Constants.INNOCENT_BYSTANDER)
    tiles.remove(Constants.INNOCENT_BYSTANDER)
    random.shuffle(tiles)
    return tiles

def get_all_codenames_words():
    # fetch random words
    with open(Constants.CODENAMES_WORDS_FILE, "r") as f:
        lines = [line.strip() for line in f]

    return lines

def prepare_words():
    # fetch random words
    with open(Constants.CODENAMES_WORDS_FILE, "r") as f:
        lines = [line.strip() for line in f]

    return random.sample(lines, 25)

# Pairs words with tiles, we need word, tile and color for visual but only word for Spymaster to generate clue
def pair_words_with_tiles(game_state, board_words, board_tiles):
    visual_board = []
    blue_words = []
    red_words = []
    assassin_word = None
    innocent_words = []
    for word,tile in zip(board_words, board_tiles):
        if tile == Constants.BLUE_AGENT:
            color = Constants.BLUE
            blue_words.append(word)
        elif tile == Constants.RED_AGENT:
            color = Constants.RED
            red_words.append(word)
        elif tile == Constants.INNOCENT_BYSTANDER:
            color = Constants.PEACH
            innocent_words.append(word)
        else :
            color = Constants.BLACK
            assassin_word = word
        c = WordTile(word, tile, color)
        visual_board.append(c)

    # Save Word Lists For Clue Generation
    game_state.blue_words = blue_words
    game_state.red_words = red_words
    game_state.innocent_words = innocent_words
    game_state.assassin = assassin_word
    return visual_board

def fetch_clue_words():
    with open("cluewords/cluewords.csv") as file:
        words = [line.split(",")[0].strip().upper()
                 for line in file if float(line.split(",")[1]) == 1.00]
        print(f"NUM WORDS: {len(words)}")
    return words

def output_public_board_state(board):
    print("Here is the public board state:")
    print()
    for i in range (0,5):
        for j in range (0,5):
            board[j + (i * 5)].display_word(False)
            print(" ", end="")
        print("\n", end="")

def clear_terminal():
    os.system('cls' if os.name == 'nt' else 'clear')

def output_spymaster_card(board):
    print("Here is the secret board state: ")
    print()

    for i in range (0,5):
        for j in range (0,5):
            board[j + (i * 5)].display_word(True)
            print(" ", end="")
        print("\n", end="")

def launch_human_spymaster(game_state):
    print(f"{game_state.turn_player} Players Turn!")
    print()
    print(f"Launching for {game_state.turn_player} Spymaster")
    input("Press ENTER key to reveal hidden board: \n")
    output_spymaster_card(game_state.board)
    game_state.current_clue = input("Enter clue: ").upper()
    game_state.current_num_guesses = int(input("Enter num guesses: "))

def calculate_penalty(good_score, word, game_state):
    opposing_words = game_state.red_words if game_state.turn_player == Constants.BLUE_TURN else game_state.blue_words

    assassin_score = similarity(game_state.assassin, word)
    opposing_score = max(similarity(opp, word) for opp in opposing_words)
    innocent_score = max(similarity(inn, word) for inn in game_state.innocent_words)

    penalty = 0.0
    if (good_score - assassin_score) < 0:
        penalty = float("inf")# must be positive
    return penalty

def good_calc_1(score1, score2, word, game_state):
    return min(score1, score2)

def good_calc_2(score1, score2, word, game_state):
    return (score1 + score2) / 2

def good_calc_3(score1, score2, word, game_state):
    penalty = calculate_penalty(((score1 + score2) / 2), word, game_state)
    return ((score1 + score2) / 2) - penalty

def best_clue_for_two_words(word1, word2, game_state, good_calc):
    clue_words = game_state.clue_set

    best_score = float("-inf")
    best_clue = []
    for word in clue_words:
        if word not in model:
            continue
        if len(word) < 2:
            continue
        if check_is_invalid(word, game_state):
            continue
        score1 = similarity(word1, word)
        score2 = similarity(word2, word)

        final_score = good_calc(score1, score2, word, game_state)

        if final_score > best_score:
            best_score = final_score
            best_clue = [word1, word2, word, best_score]
    return best_clue

def launch_machine_1_spymaster(game_state):
    if game_state.turn_player == Constants.BLUE_TURN:
        good_words = game_state.blue_words
    else:
        good_words = game_state.red_words

    pairs = list(combinations(good_words, 2))
    best_clues = []
    for (word1, word2) in pairs:
        best_clue = best_clue_for_two_words(word1, word2, game_state, good_calc_3)
        best_clues.append(best_clue)

    count = float("-inf")
    best_clue = None
    for bc in best_clues:
        if bc[3] > count:
            best_clue = bc
            count = bc[3]

    game_state.current_clue = best_clue[2]
    game_state.current_num_guesses = 2

    with open("secret_clue/secret_clue.txt", "a", buffering=1) as file:
        file.write(str(best_clue) + "\n")
        file.flush()
        os.fsync(file.fileno())


@lru_cache(maxsize=None)
def similarity(word1, word2):
    return cosine_similarity(model[word1], model[word2])

def cosine_similarity(vec1, vec2):
    return np.dot(vec1, vec2) / (
            np.linalg.norm(vec1) * np.linalg.norm(vec2)
    )

def launch_operative(game_state):
    print(f"Launching for {game_state.turn_player} Operative(s)")
    print()
    print(f"##### CURENT CLUE: {game_state.current_clue} #######")
    print(f"##### NUM GUESSES: {game_state.current_num_guesses} #######")
    print()
    output_public_board_state(game_state.board)

    num_guess_made = 0
    words = []
    for word_tile in game_state.board:
        words.append(word_tile.word)
    while num_guess_made < game_state.current_num_guesses:
        guess = input(f"Enter guess {num_guess_made + 1}: ").upper().strip()
        if words.__contains__(guess) and guess != Constants.RED_AGENT and guess != Constants.BLUE_AGENT and guess != Constants.INNOCENT_BYSTANDER:
            # remove word from board, replace with its tile
            # keep color
            # perform appropriate outcome

            skip_turn = False
            word_tile = game_state.get_word_tile(guess)
            if word_tile.tile == Constants.BLUE_AGENT:
                game_state.blue_words.remove(word_tile.word)
            elif word_tile.tile == Constants.RED_AGENT:
                game_state.red_words.remove(word_tile.word)
            elif word_tile.tile == Constants.INNOCENT_BYSTANDER:
                game_state.innocent_words.remove(word_tile.word)
            if game_state.turn_player == Constants.BLUE_TURN:
                if word_tile.tile != Constants.BLUE_AGENT:
                    skip_turn = True
            else :
                if word_tile.tile != Constants.RED_AGENT:
                    skip_turn = True
            game_state.update_board(guess)
            output_public_board_state(game_state.board)
            if check_game_over(game_state):
                return True
            if skip_turn:
                break
            num_guess_made += 1
        else:
            print("Guess not in Grid guess again")
    return False

# This function checks whether the game is over, first by seeing whether the assassin has been selected
# And then by seeing if all blue or all red have been found.
def check_game_over(game_state):
    red_wins = True
    blue_wins = True
    for word_tile in game_state.board:
        if word_tile.tile == Constants.ASSASSIN and word_tile.status:
            print(f"{game_state.turn_player} loses!")
            return True
        if word_tile.tile == Constants.RED_AGENT and not word_tile.status:
            red_wins = False
        if word_tile.tile == Constants.BLUE_AGENT and not word_tile.status:
            blue_wins = False

    if red_wins:
        print(f"RED Wins!")
        return True
    if blue_wins:
        print(f"BLUE Wins!")
        return True
    return False

def filter_out_invalid_clues(results, game_state):
    return [
        (word, score)
        for word, score in results
        if word not in game_state.get_all_board_words()
    ]

def check_is_invalid(word, game_state):
    if word in game_state.get_all_board_words():
        return True
    for w in game_state.get_all_board_words():
        if w in word:
            return True
    return False

def main():
    with open("secret_clue/secret_clue.txt", "w") as _:
        pass
    just_fix_windows_console() #Enables ANSI escapes nodes needed for clearing terminal

    # Setup the Game #
    if not Constants.TESTING:
        turn_player = random.choice([Constants.RED_TURN, Constants.BLUE_TURN])
        game_state = Game(turn_player)
        setup_game(game_state)
        game_state.clue_set = fetch_clue_words()

    spymaster_fun = launch_human_spymaster if Constants.SPYMASTER == Constants.HUMAN else launch_machine_1_spymaster
    if Constants.TESTING:
        turn_player = Constants.BLUE_TURN
        game_state = Game(turn_player)

        words = get_all_codenames_words()
        original_clue_set = fetch_clue_words()
        words_not_in_clue_set = []
        for w in words:
            if w not in original_clue_set:
                words_not_in_clue_set.append(w)

        game_state.clue_set = original_clue_set + words_not_in_clue_set

        board = []
        # RED TILES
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
        game_state.board = board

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
    output_spymaster_card(game_state.board)
    run = True
    while run:
        spymaster_fun(game_state)
        print("Hiding Spymaster Board")
        clear_terminal()
        if launch_operative(game_state):
            run = False
        game_state.turn_player = Constants.RED_TURN if game_state.turn_player == Constants.BLUE_TURN else Constants.BLUE_TURN
    print("Game Over!")



if __name__ == "__main__":
    main()
