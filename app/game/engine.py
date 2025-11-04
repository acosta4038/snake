import random
from .models import Point, Direction, Snake, Food, Board
from .state import GameState

class GameEngine:
    def __init__(self, width: int, height: int):
        self.state = self._new_game(width, height)
        self.score = 0

    def _new_game(self, width, height):
        start = Point(x=width // 2, y=height // 2)
        snake = Snake(body=[start], direction=Direction.RIGHT)
        board = Board(width=width, height=height)
        food = Food(position=self._random_empty_cell(board, snake.body))
        return GameState(board=board, snake=snake, food=food)

    def _random_empty_cell(self, board, snake_cells):
        while True:
            p = Point(x=random.randint(0, board.width - 1), y=random.randint(0, board.height - 1))
            if all(p.x != s.x or p.y != s.y for s in snake_cells):
                return p

    def change_direction(self, new_dir: Direction):
        opposite = {Direction.UP: Direction.DOWN, Direction.DOWN: Direction.UP, Direction.LEFT: Direction.RIGHT, Direction.RIGHT: Direction.LEFT}
        if new_dir != opposite[self.state.snake.direction]:
            self.state.snake.direction = new_dir

    def tick(self):
        if self.state.is_game_over:
            return
        snake = self.state.snake
        head = snake.body[0]
        direction = snake.direction
        new_head = Point(x=head.x + (direction == Direction.RIGHT) - (direction == Direction.LEFT),
                         y=head.y + (direction == Direction.DOWN) - (direction == Direction.UP))
        if (new_head.x < 0 or new_head.x >= self.state.board.width or new_head.y < 0 or new_head.y >= self.state.board.height or
                any(p.x == new_head.x and p.y == new_head.y for p in snake.body)):
            self.state.is_game_over = True
            return
        snake.body.insert(0, new_head)
        if new_head.x == self.state.food.position.x and new_head.y == self.state.food.position.y:
            self.state.score += 1
            self.state.food.position = self._random_empty_cell(self.state.board, snake.body)
        else:
            snake.body.pop()
