import Constants
import numpy as np
import os
from gensim.models import KeyedVectors
from itertools import combinations
from functools import lru_cache

model = KeyedVectors.load(
    "cluewords/GoogleNews-CLUESET.kv",
    mmap='r'
)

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