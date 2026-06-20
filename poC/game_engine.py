class Card:
    def __init__(self, name: str, attack: int, hp: int):
        self.name = name
        self.attack = attack
        self.hp = hp

    def is_dead(self) -> bool:
        return self.hp <= 0


def duel(card_a: Card, card_b: Card) -> str:
    """简单的回合制卡牌对决，返回胜者名称或 'draw'"""
    # 互相交替攻击，A 先手
    a = Card(card_a.name, card_a.attack, card_a.hp)
    b = Card(card_b.name, card_b.attack, card_b.hp)
    for _ in range(100):
        b.hp -= a.attack
        if b.is_dead():
            return a.name
        a.hp -= b.attack
        if a.is_dead():
            return b.name
    return "draw"


if __name__ == "__main__":
    c1 = Card("Warrior", 3, 5)
    c2 = Card("Goblin", 2, 2)
    print(duel(c1, c2))
