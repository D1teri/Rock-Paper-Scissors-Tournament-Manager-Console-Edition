"""Console Rock-Paper-Scissors Tournament Manager.
Author Dima K."""


from collections import deque
import heapq
import json


class Player:
    def __init__(self, name):
        self.name = name
        self.score = 0
        self.games_won = 0
        self.games_played = 0


def round_winner(move1, move2):
    """Return 1 or 2 for the winner, or 0 for a tie."""
    move1 = move1.strip().upper()
    move2 = move2.strip().upper()
    if move1 not in ("R", "P", "S") or move2 not in ("R", "P", "S"):
        raise ValueError("Enter R, P, S, or U.")
    if move1 == move2:
        return 0
    if (move1, move2) in (("R", "S"), ("S", "P"), ("P", "R")):
        return 1
    return 2


def merge_sort(items, key):
    """Return a new list ordered by key, using mergesort."""
    if len(items) <= 1:
        return items[:]
    middle = len(items) // 2
    left = merge_sort(items[:middle], key)
    right = merge_sort(items[middle:], key)
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    return result + left[i:] + right[j:]


def binary_search(players, name):
    """Search an alphabetically sorted list of Player objects."""
    target = name.strip().lower()
    low, high = 0, len(players) - 1
    while low <= high:
        middle = (low + high) // 2
        current = players[middle].name.lower()
        if current == target:
            return players[middle]
        if current < target:
            low = middle + 1
        else:
            high = middle - 1
    return None


def name_key(p):
    return p.name.lower()


def score_key(p):
    return (-p.score, p.name.lower())


class Tournament:
    ROUNDS = 10

    def __init__(self):
        self.leaderboard = {}
        self.queue = deque()
        self.registered_names = set()
        self.player1 = None
        self.player2 = None
        self.round_stack = []
        self.points1 = 0
        self.points2 = 0
        self.active = False

    def require_idle(self):
        if self.active:
            raise ValueError("Finish the current game first.")

    def add_player(self, name):
        self.require_idle()
        name = name.strip()
        if not name:
            raise ValueError("Player name cannot be empty.")
        if name.lower() in self.registered_names:
            raise ValueError("That player is already registered.")
        self.leaderboard[name] = Player(name)
        self.registered_names.add(name.lower())
        self.queue.append(name)

    def start_game(self):
        self.require_idle()
        needed = 2 if self.player1 is None else 1
        if len(self.queue) < needed:
            raise ValueError("Not enough players to start a game.")
        if self.player1 is None:
            self.player1 = self.queue.popleft()
        self.player2 = self.queue.popleft()
        self.round_stack = []
        self.points1 = self.points2 = 0
        self.active = True
        return self.player1, self.player2

    def play_round(self, move1, move2):
        if not self.active:
            raise ValueError("There is no game in progress.")
        result = round_winner(move1, move2)
        winner = None
        if result == 1:
            winner = self.player1
            self.points1 += 1
        elif result == 2:
            winner = self.player2
            self.points2 += 1
        if winner is not None:
            self.leaderboard[winner].score += 1
        self.round_stack.append(winner)
        if len(self.round_stack) == self.ROUNDS:
            self.finish_game()
        return winner

    def undo_last_round(self):
        if not self.active:
            raise ValueError("There is no unfinished game to undo.")
        if not self.round_stack:
            raise ValueError("There are no rounds to undo.")
        winner = self.round_stack.pop()
        if winner is not None:
            self.leaderboard[winner].score -= 1
            if winner == self.player1:
                self.points1 -= 1
            else:
                self.points2 -= 1
        return winner

    def finish_game(self):
        if not self.active or len(self.round_stack) != self.ROUNDS:
            raise ValueError("A game must have exactly 10 rounds.")
        p1, p2 = self.player1, self.player2
        self.leaderboard[p1].games_played += 1
        self.leaderboard[p2].games_played += 1
        if self.points2 > self.points1:
            self.leaderboard[p2].games_won += 1
            self.player1 = p2
            self.queue.append(p1)
        else:
            if self.points1 > self.points2:
                self.leaderboard[p1].games_won += 1
            self.queue.append(p2)
        self.player2 = None
        self.active = False

    def by_name(self):
        return sorted(list(self.leaderboard.values()),
                      key=name_key)

    def by_score(self):
        players = list(self.leaderboard.values())
        result = merge_sort(players, score_key)
        assert result == sorted(players, key=score_key)
        return result

    def top_k(self, k):
        if type(k) is not int or k <= 0:
            raise ValueError("k must be a positive whole number.")
        heap = []
        for p in self.leaderboard.values():
            heap.append((-p.score, p.name.lower(), p.name))
        heapq.heapify(heap)
        result = []
        for _ in range(min(k, len(heap))):
            _, _, name = heapq.heappop(heap)
            result.append(self.leaderboard[name])
        return result

    def find_player(self, name):
        return binary_search(self.by_name(), name)


    #The following function was created with the assistance of ChatGPT, I needed help of AI with saving json files and loading them. Therefore, functions save and load are not my work.
    def save(self, filename): 
        self.require_idle()
        data = {
            "players": [
                {"name": p.name, "score": p.score,
                 "games_won": p.games_won, "games_played": p.games_played}
                for p in self.leaderboard.values()
            ],
            "queue": list(self.queue),
            "player1": self.player1
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)


    #The following function was created with the assistance of ChatGPT.
    def load(self, filename):
        self.require_idle()
        with open(filename, encoding="utf-8") as f:
            data = json.load(f)

        # Rebuild separately so a bad file does not erase the current game.
        restored = Tournament()
        try:
            if not isinstance(data["players"], list):
                raise ValueError("Invalid player list.")
            for item in data["players"]:
                name = item["name"]
                if not isinstance(name, str) or name != name.strip():
                    raise ValueError("Invalid saved name.")
                restored.add_player(name)
                p = restored.leaderboard[name]
                for stat in ("score", "games_won", "games_played"):
                    value = item[stat]
                    if type(value) is not int or value < 0:
                        raise ValueError("Invalid saved statistics.")
                    setattr(p, stat, value)
                if p.games_won > p.games_played or p.score > 10 * p.games_played:
                    raise ValueError("Invalid saved statistics.")

            waiting = data["queue"]
            holding = data["player1"]
            if not isinstance(waiting, list):
                raise ValueError("Invalid challenger queue.")
            names = waiting + ([holding] if holding is not None else [])
            if (len(names) != len(restored.leaderboard)
                    or set(names) != set(restored.leaderboard)):
                raise ValueError("Invalid saved queue or Player 1.")
            restored.queue = deque(waiting)
            restored.player1 = holding
        except (KeyError, TypeError, AttributeError, ValueError) as error:
            raise ValueError("Invalid tournament file.") from error

        self.leaderboard = restored.leaderboard
        self.registered_names = restored.registered_names
        self.queue = restored.queue
        self.player1 = restored.player1
        self.player2 = None
        self.round_stack = []
        self.points1 = self.points2 = 0
        self.active = False


# User interface:

class Menu:
    def __init__(self):
        self.tournament = Tournament()

    def show_players(self, players):
        print(f"{'Name':<16} {'Score':>5} {'Won':>5} {'Played':>7}")
        print("-" * 37)
        for p in players:
            print(f"{p.name:<16} {p.score:>5} {p.games_won:>5} {p.games_played:>7}")
        if not players:
            print("No players registered.")


    def get_move(self, name):
        while True:
            move = input(f"{name} (R/P/S/U): ").strip().upper()
            if move in ("R", "P", "S", "U"):
                return move
            print("Invalid move. Enter R, P, S, or U.")


    def play_game(self):
        tournament = self.tournament
        p1, p2 = tournament.start_game()
        print(f"Game: {p1} vs {p2}")
        while tournament.active:
            print(f"Round {len(tournament.round_stack) + 1}/10 "
                  f"| {p1}: {tournament.points1}  {p2}: {tournament.points2}")
            move1 = self.get_move(p1)
            move2 = None if move1 == "U" else self.get_move(p2)
            if move1 == "U" or move2 == "U":
                try:
                    tournament.undo_last_round()
                    print("Last round undone. Enter both moves again.")
                except ValueError as error:
                    print(error)
                continue
            winner = tournament.play_round(move1, move2)
            print(f"{winner} wins the round." if winner else "Tied round.")

        print(f"Final: {p1} {tournament.points1} - {tournament.points2} {p2}")
        if tournament.points1 == tournament.points2:
            print("Tied game. Player 1 stays.")
        else:
            print(f"Game winner: {tournament.player1}")
        print(f"Next Player 1: {tournament.player1}")
        print("Queue:", ", ".join(tournament.queue))


    def run(self):
        tournament = self.tournament
        while True:
            print("\nROCK-PAPER-SCISSORS TOURNAMENT")
            print("1. Add player")
            print("2. Play next game")
            print("3. Show leaderboard (both views)")
            print("4. Top k players")
            print("5. Find player")
            print("6. Save")
            print("7. Load")
            print("8. Quit")
            try:
                choice = input("Choice: ").strip()
                if choice == "1":
                    tournament.add_player(input("Player name: "))
                    print("Player added.")
                elif choice == "2":
                    self.play_game()
                elif choice == "3":
                    print("\nLeaderboard by name")
                    self.show_players(tournament.by_name())
                    print("\nLeaderboard by score")
                    self.show_players(tournament.by_score())
                elif choice == "4":
                    k = int(input("How many players? "))
                    print(f"Top {k} players")
                    self.show_players(tournament.top_k(k))
                elif choice == "5":
                    player = tournament.find_player(input("Find name: "))
                    if player is None:
                        print("Player not found.")
                    else:
                        self.show_players([player])
                elif choice == "6":
                    tournament.save(input("Save filename: ").strip())
                    print("Tournament saved.")
                elif choice == "7":
                    tournament.load(input("Load filename: ").strip())
                    print("Tournament loaded.")
                elif choice == "8":
                    print("Goodbye!")
                    break
                else:
                    print("Invalid menu choice.")
            except (ValueError, OSError) as error:
                print(f"Error: {error}")
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye!")
                break


def main():
    menu = Menu()
    menu.run()


if __name__ == "__main__":
    main()
