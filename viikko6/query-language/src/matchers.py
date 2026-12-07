from abc import ABC, abstractmethod
from collections.abc import Callable


class Matcher(ABC):
    pass

class And(Matcher):
    def __init__(self, *matchers):
        self._matchers = matchers

    def test(self, player):
        for matcher in self._matchers:
            if not matcher.test(player):
                return False

        return True


class Or(Matcher):
    def __init__(self, *matchers):
        self._matchers = matchers

    def test(self, player):
        for matcher in self._matchers:
            if matcher.test(player):
                return True

        return False


class PlaysIn(Matcher):
    def __init__(self, team):
        self._team = team

    def test(self, player):
        return player.team == self._team


class HasAtLeast(Matcher):
    def __init__(self, value, attr):
        self._value = value
        self._attr = attr

    def test(self, player):
        player_value = getattr(player, self._attr)

        return player_value >= self._value


class HasFewerThan(Matcher):
    def __init__(self, value, attr):
        self._value = value
        self._attr = attr

    def test(self, player):
        player_value = getattr(player, self._attr)

        return player_value < self._value


class All(Matcher):
    def __init__(self):
        pass

    def test(self, player):
        return True


class Not(Matcher):
    def __init__(self, matcher):
        self._matcher = matcher

    def test(self, player):
        return not self._matcher.test(player)


class QueryBuilder:
    def __init__(self, match_type: Callable[[], Matcher] = All):
        self._match_type = match_type

    def build(self):
        return self._match_type()

    def one_of(self, *args):
        return QueryBuilder(lambda: And(self._match_type(), Or(*map(lambda x: x.build(),args))))

    def plays_in(self, team):
        return QueryBuilder(lambda: And(self._match_type(), PlaysIn(team)))

    def has_at_least(self, value, attr):
        return QueryBuilder(lambda: And(self._match_type(), HasAtLeast(value, attr)))

    def has_fewer_than(self, value, attr):
        return QueryBuilder(lambda: And(self._match_type(), HasFewerThan(value, attr)))
    