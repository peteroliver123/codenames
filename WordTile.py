import Constants
"""
This class defines an individual tile of the board which has an English word, a Tile type and a colour for styling
The status attribute simply tells us whether it has been selected already or not.
"""

class WordTile:
    def __init__(self, word, tile, color):
        self.word = word
        self.tile = tile
        self.color = color
        self.status = False

    def display_word(self, with_colors):
        display = self.word
        while len(display) < 10 and len(display) < 9:
            display = " " + display + " "
        if len(display) == 9:
            display = " " + display
        if with_colors:
            print(f"{self.color}{display}{Constants.RESET}", end="")
        elif self.status:
            print(f"{self.color}{display}{Constants.RESET}", end="")
        else:
            print(f"{display}{Constants.RESET}", end="")