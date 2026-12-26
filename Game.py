import Constants

class Game:
    def __init__(self, turn_player):
        self.turn_player = turn_player
        self.board = None
        self.current_clue = None
        self.current_num_guesses = None
        self.clue_set = []
        self.blue_words = []
        self.red_words = []
        self.innocent_words = []
        self.assassin = None

    def update_board(self, word):
        for w in self.board:
            if w.word == word:
                w.word = w.tile
                w.status = True

    def get_word_tile(self, word):
        for w in self.board:
            if w.word == word:
                return w
        return None

    def get_all_board_words(self):
        return [
            x.word for x in self.board
        ]

    def get_all_innocent_bystanders(self):
        return [
            x.word for x in self.board
            if x.tile == Constants.INNOCENT_BYSTANDER
        ]

    def get_assassin(self):
        return [
            x.word for x in self.board
            if x.tile == Constants.ASSASSIN
        ]

    def get_player_words(self, current_turn_player):
        return [
            x.word for x in self.board
            if x.tile == current_turn_player
        ]