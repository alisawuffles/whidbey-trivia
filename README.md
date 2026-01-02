# Quizbey
Quizbey (quiz + [Whidbey](https://en.wikipedia.org/wiki/Whidbey_Island), pronounced quiz-bee), is a simple game I wrote for my group of friends who wanted to play trivia on questions written by the group. The program takes in a CSV files of questions, which can be collected by downloading the responses to a Google Form, and rolls out the game in a terminal interface. This way everyone can participate, and no one needs to be sacrificed as game master.

The game randomly partitions players into teams, then proceeds in rounds by cycling through the teams. In each round, a question is sampled from one team, and the other teams have a chance to answer the question. First, the category and value of the question is presented. By default, an answering team wins the value of the question for answering correctly, and loses nothing from answering incorrectly. However, they can choose to "risk it for the biscuit," in which case the number of points obtained for a correct answer is *doubled*, at the risk of losing the value of the question if not. (Team scores can be negative.) After both teams have decided whether to risk it for the biscuit, the question (along with answer options) is presented and the answering teams are prompted to enter their answers after discussion.

I have shared the `trivia.csv` form from our group! Start the game with

```
from trivia_game import TriviaGame
game = TriviaGame("trivia.csv", questions_per_person=5)
```

This constructs the teams and prompts each one to select their team name.

![start](pictures/start.png)

Then, start each round by entering
```
game.next_round()
```

![Round](pictures/round.png)

When the game ends, the winner and final scoreboard is printed.
