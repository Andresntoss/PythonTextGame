from __future__ import annotations

import random
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from enum import IntEnum

NOME_JOGO_FANTASIOSO = "Aposta do Corvo"

SUITS: tuple[str, ...] = ("clubs", "diamonds", "hearts", "spades")
RANKS: tuple[str, ...] = ("2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A")
RANK_VALUES: dict[str, int] = {rank: idx + 2 for idx, rank in enumerate(RANKS)}

PAYTABLE: dict[str, int] = {
    "royal_flush": 75,
    "straight_flush": 50,
    "four_of_a_kind": 25,
    "full_house": 7,
    "flush": 5,
    "straight": 4,
    "three_of_a_kind": 3,
    "two_pair": 2,
    "jacks_or_better": 1,
    "nothing": 0,
}

CATEGORY_LABELS: dict[str, str] = {
    "royal_flush": "Corte Suprema do Corvo (Royal Flush)",
    "straight_flush": "Sequência do mesmo naipe (Straight Flush)",
    "four_of_a_kind": "Quadra",
    "full_house": "Casa Cheia (Full House)",
    "flush": "Naipe Fechado (Flush)",
    "straight": "Sequência",
    "three_of_a_kind": "Trinca",
    "two_pair": "Dois Pares",
    "jacks_or_better": "Par de Valetes ou Melhor",
    "nothing": "Nenhuma combinação",
}


class HandRank(IntEnum):
    NOTHING = 0
    JACKS_OR_BETTER = 1
    TWO_PAIR = 2
    THREE_OF_A_KIND = 3
    STRAIGHT = 4
    FLUSH = 5
    FULL_HOUSE = 6
    FOUR_OF_A_KIND = 7
    STRAIGHT_FLUSH = 8
    ROYAL_FLUSH = 9


@dataclass(frozen=True)
class Card:
    rank: str
    suit: str

    @property
    def value(self) -> int:
        return RANK_VALUES[self.rank]

    def __str__(self) -> str:
        suit_symbols = {
            "clubs": "♣",
            "diamonds": "♦",
            "hearts": "♥",
            "spades": "♠",
        }
        return f"{self.rank}{suit_symbols.get(self.suit, self.suit)}"


@dataclass(frozen=True)
class HandEvaluation:
    category: str
    label: str
    rank: HandRank
    payout_multiplier: int


@dataclass
class ApostaDoCorvoGame:
    rng: random.Random
    deck: list[Card]
    hand: list[Card]
    held: list[bool]
    bet: int
    phase: str  # "betting", "holding", "finished"
    last_result: HandEvaluation | None

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng
        self.deck = []
        self.hand = []
        self.held = [False] * 5
        self.bet = 0
        self.phase = "betting"
        self.last_result = None

    @staticmethod
    def build_deck() -> list[Card]:
        return [Card(rank=rank, suit=suit) for suit in SUITS for rank in RANKS]

    def start_round(self, bet: int, player_gold: int | None = None) -> list[Card]:
        if self.phase == "holding":
            raise RuntimeError("Já existe uma rodada em andamento.")
        if type(bet) is not int or bet <= 0:
            raise ValueError("A aposta deve ser maior que zero.")
        if player_gold is not None and bet > player_gold:
            raise ValueError("Ouro insuficiente para realizar essa aposta.")
        self.bet = bet
        self.deck = self.build_deck()
        self.rng.shuffle(self.deck)
        self.hand = [self.deck.pop() for _ in range(5)]
        self.held = [False] * 5
        self.phase = "holding"
        self.last_result = None
        return list(self.hand)

    def set_holds(self, hold_indices: Iterable[int]) -> list[bool]:
        if self.phase != "holding":
            raise RuntimeError("Só é possível escolher cartas para manter na fase 'holding'.")
        selected = set(hold_indices)
        for idx in selected:
            if not 0 <= idx < 5:
                raise IndexError(f"Índice de carta inválido: {idx}")
        self.held = [i in selected for i in range(5)]
        return list(self.held)

    def toggle_hold(self, index: int) -> bool:
        if self.phase != "holding":
            raise RuntimeError("Só é possível alternar 'hold' na fase 'holding'.")
        if not 0 <= index < 5:
            raise IndexError(f"Índice de carta inválido: {index}")
        self.held[index] = not self.held[index]
        return self.held[index]

    def draw(self) -> tuple[list[Card], HandEvaluation]:
        if self.phase != "holding":
            raise RuntimeError("A troca de cartas só pode ocorrer na fase 'holding'.")
        for i in range(5):
            if not self.held[i]:
                if not self.deck:
                    raise RuntimeError("Baralho vazio durante a troca de cartas.")
                self.hand[i] = self.deck.pop()
        evaluation = evaluate_hand(self.hand)
        self.last_result = evaluation
        self.phase = "finished"
        return list(self.hand), evaluation

    def calculate_payout(self) -> int:
        if self.last_result is None:
            return 0
        return self.bet * self.last_result.payout_multiplier


def _is_straight(values: Sequence[int]) -> bool:
    unique_values = sorted(set(values))
    if len(unique_values) != 5:
        return False
    if unique_values[-1] - unique_values[0] == 4:
        return True
    return unique_values == [2, 3, 4, 5, 14]


def evaluate_hand(cards: Sequence[Card]) -> HandEvaluation:
    if len(cards) != 5:
        raise ValueError(f"Uma mão de {NOME_JOGO_FANTASIOSO} deve conter exatamente 5 cartas.")

    values = sorted(card.value for card in cards)
    suits = {card.suit for card in cards}
    rank_counts = Counter(card.rank for card in cards)
    count_distribution = sorted(rank_counts.values(), reverse=True)

    is_flush = len(suits) == 1
    is_straight = _is_straight(values)
    has_royal_values = values == [10, 11, 12, 13, 14]

    if is_flush and is_straight and has_royal_values:
        category = "royal_flush"
        rank = HandRank.ROYAL_FLUSH
    elif is_flush and is_straight:
        category = "straight_flush"
        rank = HandRank.STRAIGHT_FLUSH
    elif count_distribution == [4, 1]:
        category = "four_of_a_kind"
        rank = HandRank.FOUR_OF_A_KIND
    elif count_distribution == [3, 2]:
        category = "full_house"
        rank = HandRank.FULL_HOUSE
    elif is_flush:
        category = "flush"
        rank = HandRank.FLUSH
    elif is_straight:
        category = "straight"
        rank = HandRank.STRAIGHT
    elif count_distribution == [3, 1, 1]:
        category = "three_of_a_kind"
        rank = HandRank.THREE_OF_A_KIND
    elif count_distribution == [2, 2, 1]:
        category = "two_pair"
        rank = HandRank.TWO_PAIR
    elif count_distribution == [2, 1, 1, 1]:
        pair_rank = next(r for r, cnt in rank_counts.items() if cnt == 2)
        if RANK_VALUES[pair_rank] >= RANK_VALUES["J"]:
            category = "jacks_or_better"
            rank = HandRank.JACKS_OR_BETTER
        else:
            category = "nothing"
            rank = HandRank.NOTHING
    else:
        category = "nothing"
        rank = HandRank.NOTHING

    return HandEvaluation(
        category=category,
        label=CATEGORY_LABELS[category],
        rank=rank,
        payout_multiplier=PAYTABLE[category],
    )
