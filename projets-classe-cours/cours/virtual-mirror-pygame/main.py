"""Point d'entrée : python main.py"""
from core.game import Game
from scenes.menu import MenuScene
from scenes.play import PlayScene


def main():
    game = Game()
    game.add_scene("menu", MenuScene())
    game.add_scene("play", PlayScene())
    game.run("menu")


if __name__ == "__main__":
    main()
