from abc import ABC, abstractmethod
from random import choice, random

class Animal(ABC):
    max_energy = 100
    min_energy = 0

    def __init__(self, name: str, age, energy_level):
        self.name = name.capitalize()
        self.age = age
        self.energy_level = energy_level
        self.is_injured = False
        self.attack_cooldown = 0

    def new_day(self):
        self.attack_cooldown = max(0, self.attack_cooldown - 1)

    def _update_energy(self):
        if self.energy_level > self.max_energy:
            self.energy_level = self.max_energy

        if self.energy_level < self.min_energy:
            self.energy_level = self.min_energy

    def change_energy(self, n):
        self.energy_level += n
        self._update_energy()

    def get_animal_energy(self, n):
        return self.energy_level <= n

    def eat(self):
        if self.get_animal_energy(70):
            self.change_energy(5)
            return f'Mmmmmm! Yummy yummy! {self.name} is happy'

        return f'{self.name} is full. Try to interact with {self.name} more so it loses some energy!'

    def sleep(self):
        if self.energy_level >= 70 and not self.is_injured:
            return f'{self.name} has a lot of energy! It does not want to sleep!'

        self.change_energy(30)
        self.is_injured = False
        return f'{self.name} went to sleep. zzzzzzzzzz\n'

    @staticmethod
    def get_filtered_obj(lst, condition):
        return next((item for item in lst if condition(item)), None)

    @abstractmethod
    def animal_desc(self):
        pass

    @abstractmethod
    def daily_action(self, animals):
        pass

    def move(self):
        if self.get_animal_energy(20) or self.is_injured:
            return f'{self.name} is tired! It can not move anymore. It needs to rest!'
        self.change_energy(-10)
        return f'{self.name} moved a little bit. How nice!'

    def get_animal_info(self):
        return f'{self.name} is {self.age} years old and has {self.energy_level}% energy'


class Herbivores(Animal):
    def __init__(self, name, age, energy_level, fav_food):
        super().__init__(name, age, energy_level)
        self.fav_food = fav_food

    def animal_desc(self):
        return f'This is {self.name}! {self.name} is Herbivores type.'

    def give_fav_food(self):
        if self.get_animal_energy(70):
            self.change_energy(10)
            return f'You gave {self.name} its favorite food - {self.fav_food}! It is extremely happy!'
        return f'{self.name} is full. Try again later !'

    def play(self, animal):
        tired_animal = self.get_filtered_obj([self, animal], lambda item: item.energy_level <= 20)
        injured_animal = self.get_filtered_obj([self, animal], lambda item: item.is_injured)

        if injured_animal:
            return f'{injured_animal.name} is injured. {injured_animal.name} needs to rest!'
        if tired_animal:
            return f'{tired_animal.name} is tired and needs some rest! {tired_animal.name} can not play'

        self.change_energy(-20)
        animal.change_energy(-20)
        return f'Great idea! Look {self.name} and {animal.name} are playing together!'

    def run_away(self):
        if self.get_animal_energy(40) or self.is_injured:
            return f'{self.name} is too tired to run away!. It needs some rest or food'
        self.change_energy(-40)
        return f'Wow! We can barely see it. {self.name} is so quick'

    def daily_action(self, animals):
        herbivores = [a for a in animals if isinstance(a, Herbivores) and a is not self and not a.is_injured]
        actions = [self.move, self.sleep, self.eat, self.give_fav_food]
        if herbivores:
            actions.append(lambda: self.play(choice(herbivores)))
        return choice(actions)()


class Carnivores(Animal):
    def __init__(self, name, age, energy_level):
        super().__init__(name, age, energy_level)

    def animal_desc(self):
        return f'This is {self.name}! {self.name} is Carnivores type.'

    def attack(self, animal):
        injured_animal = self.get_filtered_obj([self, animal], lambda item: item.is_injured)

        if self.attack_cooldown > 0:
            return f'{self.name} is not hunting today.'
        if self.get_animal_energy(20):
            return f'{self.name} does not have enough energy to attack {animal.name}! It needs some rest'
        if injured_animal:
            return f'{injured_animal.name} is injured! It needs some rest'

        self.change_energy(-10)
        animal.is_injured = True
        self.attack_cooldown = 1
        return f'Look! {self.name} attacks {animal.name}! Poor thing!'

    def fight_for_food(self, animal, food):
        tired_animal = self.get_filtered_obj([self, animal], lambda item: item.energy_level <= 30)
        if tired_animal:
            return f'{tired_animal.name} is tired and needs some rest! {tired_animal.name} can not fight'
        if self.is_injured:
            return f'{self.name} is injured! It needs some rest'

        self.change_energy(-30)
        animal.change_energy(-30)

        participants = [self, animal]
        winner = choice(participants)

        for participant in participants:
            if participant is winner:
                if participant.get_animal_energy(90):
                    participant.change_energy(10)
            else:
                participant.is_injured = True

        return f'{winner.name} wins his opponent and get {food}'

    def daily_action(self, animals):
        herbivores = [a for a in animals if isinstance(a, Herbivores) and not a.is_injured]
        carnivores = [a for a in animals if isinstance(a, Carnivores) and a is not self and not a.is_injured]

        actions = [self.move, self.sleep, self.eat]

        if herbivores:
            actions.append(lambda: self.attack(choice(herbivores)))

        if carnivores:
            actions.append(lambda: self.fight_for_food(choice(carnivores), choice(["meat", "fish", "chicken"])))

        return choice(actions)()


class Lion(Carnivores):
    def animal_desc(self):
        return f'{Carnivores.animal_desc(self)} It is a lion and it says "Roooooooooar".\nYou need to be careful round it!\n'

class Giraffe(Herbivores):
    def animal_desc(self):
        return f'{Herbivores.animal_desc(self)} Giraffe has the longest neck in the world that can be longer than its body\n'

class Shark(Carnivores):
    def animal_desc(self):
        return f'{Carnivores.animal_desc(self)} Shark lives under water and can be dangerous to people!\n'

class Sloth(Herbivores):
    def animal_desc(self):
        return f'{Herbivores.animal_desc(self)} Sloth keeps calm and eats berries\n'

class Zebra(Herbivores):
    def animal_desc(self):
        return f'{Herbivores.animal_desc(self)} Each zebra has its own unique pattern. Can you imagine?\n'

class Bear(Carnivores):
    def animal_desc(self):
        return f'{Carnivores.animal_desc(self)} Bears have an incredible sense of smell, can run surprisingly fast despite their size and are highly intelligent\n'


class Zoo:
    def __init__(self, animals):
        self.animals = animals
        self.stats = []

    def _random_event(self):
        if random() < 0.35:
            return None

        events = [
            self._event_heatwave,
            self._event_vet,
            self._event_food_delivery,
            self._event_storm,
        ]
        return choice(events)()

    def _event_heatwave(self):
        for a in self.animals:
            a.change_energy(-15)
        return "Heatwave! All animals lose 15 energy"

    def _event_vet(self):
        injured = [a for a in self.animals if a.is_injured]
        if not injured:
            return "Vet visit: no injured animals today"
        animal = choice(injured)
        animal.is_injured = False
        animal.change_energy(10)
        return f"Vet visit! {animal.name} healed"

    def _event_food_delivery(self):
        for a in self.animals:
            a.change_energy(8)
        return "Food delivery! All animals got 8 energy"

    def _event_storm(self):
        for a in self.animals:
            a.change_energy(-5)
            if isinstance(a, Carnivores):
                a.attack_cooldown = max(a.attack_cooldown, 1)
        return "Storm! all animals lose 5 energy, carnivores can not hunt"

    def _save_stats(self, day):
        average_en = sum(a.energy_level for a in self.animals) / len(self.animals)
        injured_n = sum(1 for a in self.animals if a.is_injured)
        self.stats.append((day, round(average_en, 1), injured_n))

    def print_stats(self):
        for day, average_en, injured in self.stats:
            print(f"\nDay {day}: avg_energy={average_en}, injured={injured}")

    def simulate(self, days=5):
        for day in range(1, days + 1):
            print(f"\n========== DAY {day} ==========\n")

            for a in self.animals:
                a.new_day()

            event_text = self._random_event()
            if event_text:
                print(event_text)
                print()

            for a in self.animals:
                print(f"{a.name}")
                print(a.animal_desc())
                print(a.get_animal_info())
                print(a.daily_action(self.animals))
                print(a.get_animal_info())
                print()

            self._save_stats(day)
            print("\n========== END OF DAY ==========\n")


lion = Lion('Athena', 5, 60)
giraffe = Giraffe('Gina', 7, 50, 'leaves')
shark = Shark('Bruce', 12, 80)
sloth = Sloth('Oskar', 9, 40, 'berries')
zebra = Zebra('Inna', 4, 30, 'grass')
bear = Bear('Momo', 15, 70)

zoo = Zoo([lion, giraffe, shark, sloth, zebra, bear])
zoo.simulate(days=6)
zoo.print_stats()