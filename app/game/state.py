from dataclasses import dataclass
from .models import Snake, Food, Board

@dataclass
class GameState:
    board: Board
    snake: Snake
    food: Food
    is_game_over: bool = False
    score: int = 0

    def to_dict(self):
        return {
            "board": {"width": self.board.width, "height": self.board.height},
            "snake": {"body": [{"x": p.x, "y": p.y} for p in self.snake.body], "direction": self.snake.direction},
            "food": {"position": {"x": self.food.position.x, "y": self.food.position.y}},
            "is_game_over": self.is_game_over,
            "score": self.score,
        }
