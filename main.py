from enum import Enum

from gpiozero import LED


class Cell(Enum):
    CROSS = 1
    CIRCLE = 2
    NONE = 3

class GameState:
    def __init__(self):
        self.cells = [
            Cell.NONE,
            Cell.NONE,
            Cell.NONE,
            Cell.NONE,
            Cell.NONE,
            Cell.NONE,
            Cell.NONE,
            Cell.NONE,
            Cell.NONE,
        ]
        self.turn = Cell.NONE
        self.turnCount = 0

    def occupyCell(self, position: int) -> None:
        self.cells[position] = self.turn
        self.turnCount += 1

    def changeTurn(self) -> None:
        if self.turn == Cell.CROSS:
            self.turn = Cell.CIRCLE
        else:
            self.turn = Cell.CROSS

    def isCellOccupiedBy(self, position: int, player: Cell) -> bool:
        return self.cells[position] == player

class Driver:
    def displayRestart(self, state: GameState) -> None:
        raise NotImplementedError

    def displayBoard(self, state: GameState) -> None:
        raise NotImplementedError

    def displayDraw(self, state: GameState) -> None:
        raise NotImplementedError

    def displayVictory(self, state: GameState) -> None:
        raise NotImplementedError

    def displayError(self, state: GameState, errorMessage: str|None) -> None:
        raise NotImplementedError

class LedDriver(Driver):
    def __init__(self):
        self.cellToLedMap = {
            '1': LED(17),
            '2': LED(27),
            '3': LED(22),
            '4': LED(23),
            '5': LED(24),
            '6': LED(25),
            '7': LED(5),
            '8': LED(6),
            '9': LED(16),
        }

        self.turnLed = LED(26)

    def displayRestart(self, state: GameState) -> None:
        for led in self.cellToLedMap.values():
            led.off()

    def displayBoard(self, state: GameState) -> None:
        if state.turn == Cell.CROSS:
            self.turnLed.blink(0.3, 0.3)

        if state.turn == Cell.CIRCLE:
            self.turnLed.on()

        for position, cell in enumerate(state.cells):
            if cell == Cell.CROSS:
                self.cellToLedMap[str(position + 1)].blink(0.3, 0.3)

            if cell == Cell.CIRCLE:
                self.cellToLedMap[str(position + 1)].on()

    def displayDraw(self, state: GameState) -> None:
        self.turnLed.blink(2, 2)

        for led in self.cellToLedMap.values():
            led.blink(2, 2)

    def displayVictory(self, state: GameState) -> None:
        for led in self.cellToLedMap.values():
            if state.turn == Cell.CROSS:
                led.blink(0.3, 0.3)

            if state.turn == Cell.CIRCLE:
                led.on()

    def displayError(self, state: GameState, errorMessage: str|None) -> None:
        return

class ConsoleDriver(Driver):
    def cell_to_character(self, player: Cell) -> str:
        match player.value:
            case Cell.CROSS.value:
                return "X"
            case Cell.CIRCLE.value:
                return "O"
            case Cell.NONE.value:
                return " "

    def displayRestart(self, state: GameState) -> None:
        self.displayBoard(state)

    def displayBoard(self, state: GameState) -> None:
        self.displayWithMessage(state, f"{self.cell_to_character(state.turn)} turn")

    def displayDraw(self, state: GameState) -> None:
        self.displayWithMessage(state, "Draw")

    def displayVictory(self, state: GameState) -> None:
        self.displayWithMessage(state, f"{self.cell_to_character(state.turn)} won")

    def displayError(self, state: GameState, errorMessage: str|None) -> None:
        self.displayWithMessage(state, f"{self.cell_to_character(state.turn)} turn")

        if errorMessage:
            print(errorMessage)
            print("                                                                 \033[F", end="")

    def displayWithMessage(self, state: GameState, message: str):
        # "\033[2J" clears the terminal
        # "\033[H" moves the cursor to the top-left position in terminal
        print("\033[2J\033[H", end="")

        print("TicTacToe")
        print()
        print("┌───┬───┬───┐")
        print(
            f"│ {self.cell_to_character(state.cells[0])} │ {self.cell_to_character(state.cells[1])} │ {self.cell_to_character(state.cells[2])} │"
        )
        print("├───┼───┼───┤")
        print(
            f"│ {self.cell_to_character(state.cells[3])} │ {self.cell_to_character(state.cells[4])} │ {self.cell_to_character(state.cells[5])} │    {message}"
        )
        print("├───┼───┼───┤")
        print(
            f"│ {self.cell_to_character(state.cells[6])} │ {self.cell_to_character(state.cells[7])} │ {self.cell_to_character(state.cells[8])} │"
        )
        print("└───┴───┴───┘")

class Game:
    def __init__(self, state: GameState, drivers: list[Driver]):
        self.state = state
        self.drivers = drivers

    def initialize(self) -> None:
        self.state.turn = Cell.CROSS
        for driver in self.drivers:
            driver.displayRestart(self.state)
            driver.displayBoard(self.state)

    def step(self) -> None:
        if self.isDraw(self.state) or self.tryFindWinner(self.state) != Cell.NONE:
            input("\nPress enter to restart")
            self.state = GameState()
            self.initialize()

            return

        key = input("\nEnter position: ")

        if False == key.isdigit():
            for driver in self.drivers:
                driver.displayError(self.state, "Position must be a number. Try again...")
            return;

        cellPosition = int(key)

        if cellPosition < 1 or cellPosition > 9:
            for driver in self.drivers:
                driver.displayError(self.state, "Position must be from 1 to 9 (inclusive). Try again...")
            return;

        cellPosition -= 1

        if self.state.cells[cellPosition] != Cell.NONE:
            for driver in self.drivers:
                driver.displayError(self.state, "Position is occupied. Try again...")
            return;

        self.state.occupyCell(cellPosition)

        if self.isDraw(self.state):
            for driver in self.drivers:
                driver.displayDraw(self.state)
            return

        winner = self.tryFindWinner(self.state)
        if winner != Cell.NONE:
            for driver in self.drivers:
                driver.displayVictory(self.state)
            return

        self.state.changeTurn()

        for driver in self.drivers:
            driver.displayBoard(self.state)

    def isDraw(self, state: GameState) -> bool:
        return state.turnCount >= 9

    def tryFindWinner(self, state: GameState) -> Cell:
        for player in [Cell.CROSS, Cell.CIRCLE]:
            # Horizontal check
            for offset in range(0, 9, 3):
                if (
                    state.isCellOccupiedBy(0 + offset, player)
                    and state.isCellOccupiedBy(1 + offset, player)
                    and state.isCellOccupiedBy(2 + offset, player)
                ):
                    return player

            # Vertical check
            for offset in range(3):
                if (
                    state.isCellOccupiedBy(0 + offset, player)
                    and state.isCellOccupiedBy(3 + offset, player)
                    and state.isCellOccupiedBy(6 + offset, player)
                ):
                    return player

            # Main diagonal
            if (
                state.isCellOccupiedBy(0, player)
                and state.isCellOccupiedBy(4, player)
                and state.isCellOccupiedBy(8, player)
            ):
                return player

            # Antidiagonal
            if (
                state.isCellOccupiedBy(2, player)
                and state.isCellOccupiedBy(4, player)
                and state.isCellOccupiedBy(6, player)
            ):
                return player

        return Cell.NONE

state = GameState()

game = Game(state, [ConsoleDriver(), LedDriver()])

game.initialize()
while True:
    game.step()
