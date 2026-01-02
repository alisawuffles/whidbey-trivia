import csv
import random
from string import ascii_uppercase
from collections import deque
from rich import print
from collections import Counter
from rich.panel import Panel
from rich.console import Console

random.seed(42)

console = Console()


COLORS = {
    "category": "#7C85C4",
    "risk": "#A86671",
    "team": "#EDB8AC",
}

NUM_TEAMS = 3

NUMBERS = {
    0: "zero",
    1: "one",
    2: "two",
    3: "three",
    4: "four",
    5: "five",
    6: "six",
    7: "seven",
    8: "eight",
    9: "nine",
}

NUM_QUESTIONS_PER_PERSON = 5


class Question:
    def __init__(
        self,
        idx: int,
        question: str,
        answer: str,
        distractors: list[str],
        person: str,
        difficulty: int,
        category: str,
    ):
        difficulty_to_cost = {1: 100, 2: 200, 3: 300, 4: 400, 5: 500}
        self.idx = idx
        self.question = question
        self.answer = answer
        self.distractors = distractors
        self.person = person
        self.value = difficulty_to_cost[difficulty]
        self.asked = False
        self.category = category

        self.choices = [answer] + distractors
        random.shuffle(self.choices)
        self.answer_idx = self.choices.index(answer)


class Team:
    def __init__(self, idx: int, members: list[str]):
        self.idx = idx
        self.members = members
        self.score = 0
        self.name = None

    def print_name(self, fixed_length: int = None):
        team_name = (
            self.name
            if not fixed_length
            else self.name + " " * (fixed_length - len(self.name))
        )
        return (
            f"[bold italic {COLORS['team']}]{team_name}[/bold italic {COLORS['team']}]"
        )


class TriviaGame:
    def __init__(self, csv_path: str, questions_per_person: int):
        self.questions = {}

        person_counts = Counter()
        with open(csv_path) as fin:
            reader = csv.reader(fin)
            next(reader)
            reader = list(reader)
            random.shuffle(reader)
            for idx, row in enumerate(reader):
                question = Question(
                    idx,
                    row[3],
                    row[5],
                    [row[6], row[7], row[8]],
                    row[2],
                    int(row[9]),
                    row[4],
                )
                person_counts[question.person] += 1
                if person_counts[question.person] <= questions_per_person:
                    self.questions[question.idx] = question

        self.all_players = list(
            set([question.person for question in self.questions.values()])
        )
        self.create_teams()
        self.validate_questions(len(self.all_players))
        self.round_num = 1

        self.queue = deque(list(self.teams.keys()))

        for team_idx, team in self.teams.items():
            print("--------------------------------")
            print(f"Team {team_idx} [{', '.join(team.members)}] has joined the game!")
            print("What would you like to name your team?")
            name = input()
            self.name_team(team_idx, name)
        print("--------------------------------")
        print(
            f"We have teams {', '.join([team.print_name() for team in self.teams.values()])} in the game. There will be {len(self.questions)} rounds. Let's play!"
        )

        self.print_scoreboard()

    def validate_questions(self, num_players):
        assert len(self.all_players) == num_players, (
            f"There are {len(self.all_players)} players, but we're expecting {num_players}."
        )
        assert len(self.questions) % num_players == 0, (
            f"There are {len(self.num_questions)} questions, which is not divisible by {num_players}."
        )
        assert len(self.questions) == len(
            set(q.question for q in self.questions.values())
        ), "There are duplicate questions in the dataset."

        no_category_ct = 0
        for question in self.questions.values():
            if not question.category:
                no_category_ct += 1
        if no_category_ct > 0:
            print(f"There are {no_category_ct} questions with no category.")

        print("Data validation complete.")

    def create_teams(self):
        self.teams = {}
        random.shuffle(self.all_players)
        for i in range(NUM_TEAMS):
            self.teams[i] = Team(
                i, self.all_players[i * NUM_TEAMS : (i + 1) * NUM_TEAMS]
            )

        self.person_to_team = {}
        for team_idx, team in self.teams.items():
            for person in team.members:
                self.person_to_team[person] = team_idx

    def name_team(self, team_idx: int, name: str):
        self.teams[team_idx].name = name

    def print_round_header(self):
        console.rule(f"ROUND {self.round_num} / {len(self.questions)}")

    def next_round(self):
        if self.round_num == len(self.questions) + 1:
            self.game_over()
            return

        self.print_round_header()
        self.round_num += 1
        asking_team_idx = self.queue.popleft()
        print(
            f"This question will come from Team {self.teams[asking_team_idx].print_name()}."
        )
        self.queue.append(asking_team_idx)
        valid_question_idxs = [
            idx
            for idx, q in self.questions.items()
            if q.asked is False and self.person_to_team[q.person] == asking_team_idx
        ]
        question_idx = random.choice(valid_question_idxs)
        self.questions[question_idx].asked = True
        question_value = self.questions[question_idx].value
        print(
            f"[bold]Category[/bold]: [bold {COLORS['category']}]{self.questions[question_idx].category}[/bold {COLORS['category']}]"
        )
        print(f"[bold]Value[/bold]: ${question_value}")
        print()
        print(
            f"Answer for a chance to earn ${question_value}. Or, you can [bold {COLORS['risk']}]risk it for the biscuit[/bold {COLORS['risk']}] and earn ${question_value * 2} if you answer correctly — but if you get it wrong, you [italic]lose[/italic] ${question_value}."
        )
        print()

        answering_teams = {
            team_idx: {True: 0, False: 0}
            for team_idx in self.teams.keys()
            if team_idx != asking_team_idx
        }

        for team_idx in answering_teams:
            if team_idx != asking_team_idx:
                risk_it = self.solicit_risk_it_for_the_biscuit(team_idx)
                if risk_it:
                    answering_teams[team_idx][True] = 2 * question_value
                    answering_teams[team_idx][False] = -question_value
                else:
                    answering_teams[team_idx][True] = question_value
                    answering_teams[team_idx][False] = 0

        self.print_question(question_idx)

        team_guesses = {
            team_idx: ascii_uppercase.index(self.solicit_answer(team_idx))
            for team_idx in answering_teams
        }

        correct_answer = self.questions[question_idx].answer_idx
        print()
        print(
            f"The correct answer is {ascii_uppercase[correct_answer]}: {self.questions[question_idx].answer}."
        )
        for team_idx in answering_teams:
            guess_correct = team_guesses[team_idx] == correct_answer
            score_change = answering_teams[team_idx][guess_correct]
            if score_change > 0:
                print(
                    f"Team {self.teams[team_idx].print_name()} earned ${score_change} :blush:"
                )
            elif score_change == 0:
                print(
                    f"Team {self.teams[team_idx].print_name()} did not earn or lose any points. :neutral_face:"
                )
            else:
                print(
                    f"Team {self.teams[team_idx].print_name()} lost ${score_change} :cry:"
                )
            self.teams[team_idx].score += score_change

        self.print_scoreboard()

    def print_question(self, question_idx: int):
        question_text = f"{self.questions[question_idx].question}\n"
        for i, choice in enumerate(self.questions[question_idx].choices):
            question_text += f"{ascii_uppercase[i]}. {choice}\n"
        panel = Panel(
            question_text.rstrip(), title="Question", border_style="bold", expand=False
        )
        print(panel)

    def solicit_risk_it_for_the_biscuit(self, team_idx):
        print(
            f"Team {self.teams[team_idx].print_name()}, would you like to risk it for the biscuit? (y/n)"
        )
        answer = input().lower()
        while answer not in list("yn"):
            print("Invalid answer. Please enter y or n.")
            answer = input().lower()
        return True if answer == "y" else False

    def solicit_answer(self, team_idx: int):
        print(f"Team {self.teams[team_idx].print_name()}, enter your answer:")
        guess = input()
        while guess.upper() not in list("ABCD"):
            print("Invalid answer. Please enter A, B, C, or D.")
            guess = input()
        return guess.upper()

    def print_scoreboard(self):
        print()
        print("SCOREBOARD:")
        sorted_teams = sorted(self.teams.values(), key=lambda x: x.score, reverse=True)
        name_length = max(len(team.name) for team in sorted_teams)
        max_score = sorted_teams[0].score
        min_score = sorted_teams[-1].score

        print_trophy = True if sorted_teams[-1].score != max_score else False
        for i, team in enumerate(sorted_teams):
            if team.score < 0:
                bar = (
                    " " * ((team.score - min_score) // 100)
                    + "░" * ((-team.score) // 100)
                    + "|"
                )
            elif min_score < 0:
                bar = " " * (-min_score // 100) + "|"
            else:
                bar = ""
            bar += "█" * (team.score // 100)
            if team.score == max_score and print_trophy:
                bar += " :star:"
            print(
                f":{NUMBERS[i + 1]}: {team.print_name(fixed_length=name_length)} {team.score:>8} {bar}"
            )

    def game_over(self):
        sorted_teams = sorted(self.teams.values(), key=lambda x: x.score, reverse=True)
        print("Game over!")
        print("The winner is:")
        print(f"{sorted_teams[0].print_name()} :tada:")
        print()

        self.print_scoreboard()
