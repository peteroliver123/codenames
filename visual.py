import os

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