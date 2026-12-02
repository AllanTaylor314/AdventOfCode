from pathlib import Path

this_file = Path(__file__)
the_repo_root = this_file.parent.parent
the_inputs_directory = the_repo_root / "inputs"
current_year = 2026
current_day = 2
input_filename = f"{current_year}/{current_day:02d}.txt"
input_filepath = the_inputs_directory / input_filename

with open(input_filepath, mode="r", encoding="utf8", newline="\n") as file_object:
    raw_puzzle_input = file_object.read()
clean_puzzle_input = raw_puzzle_input.strip()

valid_characters = "roygbv"

# Ensure all chars are valid
for character in clean_puzzle_input:
    if character not in valid_characters:
        *most_of_the_characters, the_last_character = (repr(valid_character) for valid_character in valid_characters)
        valid_characters_for_print = ", ".join(most_of_the_characters) + "gotta have an oxford comma :), and "[-6:] + the_last_character
        raise ValueError(f"How dare the puzzle input include a {character!r}! That's completely unacceptable. It has to be one of {valid_characters_for_print}")

# or a simple assert would do
assert all(character in valid_characters for character in clean_puzzle_input)

class Waypoint:
    def __init__(self, color, next_waypoint=None):
        self.color = color
        self.next_waypoint = next_waypoint

    def __repr__(self, _quit=None):
        if _quit is None:
            _quit = self
        if self.next_waypoint is _quit:
            return f"{self.color} -> ..."
        return f"{self.color} -> {self.next_waypoint.__repr__(_quit)}"

waypoints = red_waypoint = Waypoint("r", Waypoint("o", Waypoint("y", Waypoint("g", Waypoint("b", violet_waypoint := Waypoint("v"))))))
violet_waypoint.next_waypoint = red_waypoint

class RobotTrain:
    def __init__(self, starting_node: Waypoint):
        self.node: Waypoint = starting_node
        self.steps: int = 0
    def count_number_of_steps_for_a_sequence(self, sequence_of_instructions: str):
        for instruction in sequence_of_instructions:
            self.node = self.node.next_waypoint
            self.steps += 1
            while self.node.color != instruction:
                self.node = self.node.next_waypoint
                self.steps += 1
    def __repr__(self):
        return f"""   o     @ *
     O o     0
  =======    \\* /
    |   |     ||
    #####========\\
    ##{self.node.color}##={self.steps: ^6}=|
    #####========/
    ( )-( )    o-o
... -> {self.node!r}
"""

class HyperRobotTrain(RobotTrain):
    def count_number_of_steps_for_a_sequence(self, sequence_of_instructions: str):
        while sequence_of_instructions:
            best_possible_character = None
            maximum_number_of_steps = 0
            for possible_character in sequence_of_instructions:
                copy_of_node = self.node
                new_train = RobotTrain(copy_of_node)
                new_train.count_number_of_steps_for_a_sequence(possible_character)
                if new_train.steps > maximum_number_of_steps:
                    best_possible_character = possible_character
                    maximum_number_of_steps = new_train.steps
            self.node = self.node.next_waypoint
            self.steps += 1
            while self.node.color != best_possible_character:
                self.node = self.node.next_waypoint
                self.steps += 1
            sequence_of_instructions = sequence_of_instructions.replace(best_possible_character, "", count=1)

    def __repr__(self):
        return super().__repr__().replace("=", ">")

# Let's run some tests for part 1
thomas = RobotTrain(waypoints)
thomas.count_number_of_steps_for_a_sequence("obbvb")
assert thomas.steps == 16

percy = RobotTrain(waypoints)
percy.count_number_of_steps_for_a_sequence("roygbv")
assert percy.steps == 11

emily = RobotTrain(waypoints)
emily.count_number_of_steps_for_a_sequence("vbgyor")
assert emily.steps == 30

edward = RobotTrain(waypoints)
edward.count_number_of_steps_for_a_sequence("vvvvvv")
assert edward.steps == 35

# and for part 2
gordon = HyperRobotTrain(waypoints)
gordon.count_number_of_steps_for_a_sequence("rybryb")
assert gordon.steps == 32

james = HyperRobotTrain(waypoints)
james.count_number_of_steps_for_a_sequence("vrvbvg")
assert james.steps == 33

toby = HyperRobotTrain(waypoints)
toby.count_number_of_steps_for_a_sequence("groovyyoyo")
assert toby.steps == 55

douglas = HyperRobotTrain(waypoints)
douglas.count_number_of_steps_for_a_sequence("roygbvroygbvroygbv")
assert douglas.steps == 103

# phew, time for the real deal!
first_train = RobotTrain(waypoints)
first_train.count_number_of_steps_for_a_sequence(clean_puzzle_input)
print(first_train)

second_train = HyperRobotTrain(waypoints)
second_train.count_number_of_steps_for_a_sequence(clean_puzzle_input)
print(second_train)
