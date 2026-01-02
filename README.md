# Trivia game
This is a terminal-based trivia game that I coded up for my friend group because we wanted to play trivia using questions we wrote and with custom rules. The game proceeds in rounds by cycling through the teams. In each round, a question is sampled from one team, and the other teams have a chance to answer the question. First, the category and value of the question is presented. By default, an answering team wins `question.value` points for answering correctly, and loses nothing by answering incorrectly. However, they can choose to instead "risk it for the biscuit," in which case they double the number of points obtained for a correct answer (`2 * question.value`), at the risk of losing `question.value` if they do not. (Team scores can be negative.) After both teams have decided whether to risk it for the biscuit, the question (along with answer options) is presented and the answering teams are prompted to enter their answers after discussion.

I have shared the `trivia.csv` form from our group! Start the game with

```
from trivia_game import TriviaGame
game = TriviaGame("trivia.csv", questions_per_person=5)
```

This will randomly partition players into teams, and prompt each team to select their team name.

![start](pictures/start.png)

Then, start each round by entering
```
game.next_round()
```

![Round](pictures/round.png)

When the game is over, it will print the winner and final scoreboard.
