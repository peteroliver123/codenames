from visual import output_spymaster_card, output_public_board_state
import Constants

def launch_human_spymaster(game_state):
    print(f"{game_state.turn_player} Players Turn!")
    print()
    print(f"Launching for {game_state.turn_player} Spymaster")
    input("Press ENTER key to reveal hidden board: \n")
    output_spymaster_card(game_state.board)
    game_state.current_clue = input("Enter clue: ").upper()
    game_state.current_num_guesses = int(input("Enter num guesses: "))
    print("Hiding Spymaster Board")

def launch_operative(game_state):
    print(f"Launching for {game_state.turn_player} Operative(s)")
    print()
    print(f"##### CURRENT CLUE: {game_state.current_clue} #######")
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