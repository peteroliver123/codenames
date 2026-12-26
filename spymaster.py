import Constants
import numpy as np
import os
from gensim.models import KeyedVectors
from itertools import combinations
from functools import lru_cache

model = KeyedVectors.load(
    "clue-words/GoogleNews-CLUE-SET.kv",
    mmap='r'
)

def check_is_invalid(word, game_state):
    if word in game_state.get_all_board_words():
        return True
    for w in game_state.get_all_board_words():
        if w in word:
            return True
    return False

def calculate_penalty(good_score, word, game_state):
    opposing_words = game_state.red_words if game_state.turn_player == Constants.BLUE_TURN else game_state.blue_words

    assassin_score = similarity(game_state.assassin, word)
    opposing_score = max(similarity(opp, word) for opp in opposing_words)
    #innocent_score = max(similarity(inn, word) for inn in game_state.innocent_words)

    penalty = 0.0
    if (good_score - assassin_score) < 0:
        penalty = float("inf")# must be positive
    if (good_score - opposing_score) < 0:
        penalty = float("inf")
    return penalty

def good_calc_1(score1, score2):
    return min(score1, score2)

def good_calc_2(score1, score2):
    return (score1 + score2) / 2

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

        good_score = good_calc(score1, score2)
        penalty = calculate_penalty(good_score, word, game_state)
        final_score = good_score - penalty

        if final_score > best_score:
            best_score = final_score
            best_clue = [word1, word2, word, best_score]
    return best_clue

def best_clues_for_all_good_words(game_state, good_words, number_of_guesses):
    best_clues = []
    pairs = list(combinations(good_words, number_of_guesses))
    for (word1, word2) in pairs: # for all pairs find there best clues and stores in a list alongside the words and their scores.
        best_clue = best_clue_for_two_words(word1, word2, game_state, good_calc_2)
        best_clues.append(best_clue)
    return best_clues

def launch_machine_spymaster(game_state):
    if game_state.turn_player == Constants.BLUE_TURN:
        good_words = game_state.blue_words
    else:
        good_words = game_state.red_words

    number_of_guesses = 2 # TEMP HARDCODE
    best_clues = best_clues_for_all_good_words(game_state, good_words, number_of_guesses)

    count = float("-inf")
    best_clue = None
    for bc in best_clues:
        if bc[3] > count: # if score > best score to date make it best clue
            best_clue = bc
            count = bc[3]

    # Final Clue Word
    game_state.current_clue = best_clue[2]
    # Final Number of Guesses
    game_state.current_num_guesses = 2

    # Output answer to used clue to secret file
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