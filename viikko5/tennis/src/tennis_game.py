POINT_NAMES = {
    0: "Love",
    1: "Fifteen",
    2: "Thirty",
    3: "Forty"
}


class TennisGame:
    def __init__(self, player1_name, player2_name):
        self.player1_name = player1_name
        self.player2_name = player2_name
        self.score_1 = 0
        self.score_2 = 0

    def won_point(self, player_name):
        if player_name == self.player1_name:
            self.score_1 += 1
        else:
            self.score_2 += 1

    def get_score(self):
        if self.score_1 == self.score_2:
            if self.score_1 > 2:
                return "Deuce"
            else:
                return f"{POINT_NAMES[self.score_1]}-All"

        elif self.score_1 >= 4 or self.score_2 >= 4:
            difference = self.score_1 - self.score_2
            advantaged_player = self.player1_name if difference > 0 else self.player2_name

            if abs(difference) == 1:
                return f"Advantage {advantaged_player}"
            elif abs(difference) >= 2:
                return f"Win for {advantaged_player}"
        else:
            return POINT_NAMES[self.score_1] + "-" + POINT_NAMES[self.score_2]
