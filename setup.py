from visual import output_public_board_state
import Constants
import random
from WordTile import WordTile

def init_full_clue_set(game_state):
    words = get_all_codenames_words()
    original_clue_set = fetch_clue_words()
    words_not_in_clue_set = []
    for w in words:
        if w not in original_clue_set:
            words_not_in_clue_set.append(w)

    game_state.clue_set = original_clue_set + words_not_in_clue_set

def get_all_codenames_words():
    # fetch random words
    with open(Constants.CODENAMES_WORDS_FILE, "r") as f:
        lines = [line.strip() for line in f]

    return lines

def fetch_clue_words():
    with open("clue-words/cluewords.csv") as file:
        words = [line.split(",")[0].strip().upper()
                 for line in file if float(line.split(",")[1]) == 1.00]
    return words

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