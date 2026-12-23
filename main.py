import json
from pathlib import Path

class Plug_Board:

    def __init__(self, mapping):
        self.mapping = mapping

    def change_letter(self, letter: str = 'A'):
        if letter not in self.mapping:
            return letter
        
        new_letter =  self.mapping[letter]

        return new_letter

class Rotor:

    def __init__(self, transform: list, idx: int = 0, position: int = 0, notch_position: int = 0):
        self.idx = idx
        self.position = position
        self.notch_position = notch_position
        self.transform = transform # {letter: letter}
        self.letters_position = list(range(26)) # {position: letter}

    def current_position(self) -> int:
        return self.position

    def set_position(self, position: int) -> None:
        self.position = position

    def forward_change(self, position: int = 0) -> int:
        input = self.letters_position[position]
        transformed_letter = self.transform[input]
        output = self.letters_position.index(transformed_letter)
        return output

    def backward_change(self, position: int = 0) -> int:
        input = self.letters_position[position]
        transformed_letter = self.transform.index(input)
        output = self.letters_position.index(transformed_letter)
        
        return output
    
    def shift(self) -> None:
        self.change_position(1)

    def change_position(self, shift: int = 0) -> None:
        shift = shift % 26
        self.position += shift
        self.position %= 26
        for i in range(len(self.letters_position)):
            old_letter_position = self.letters_position[i]
            new_letter_position = (old_letter_position + shift) % 26
            self.letters_position[i] = new_letter_position

class Reflector:

    def __init__(self, mapping: dict = {}):
        self.mapping = mapping

    def change_letter(self, position: int = 0) -> int:
        new_position = self.mapping[position]

        return new_position

class Enigma:

    def __init__(self, debug_mode: bool = False):
        self.initial_rotor_settings = None
        self.debug_mode = debug_mode
        self.notch_aline_position =  20
        self.rotors = []
        self.reflector = None
        self.plug_board = None

    def create_reflector(self, reflector_settings: dict) -> Reflector:
        mapping = {}
        reflector_settings = reflector_settings['settings']
        for input, output in zip(reflector_settings['input'], reflector_settings['output']):
            input_pos = self.letter_to_position(input)
            ouptut_pos = self.letter_to_position(output)

            mapping[input_pos] = ouptut_pos

        reflector = Reflector(mapping)

        return reflector

    def create_rotor(self, rotor_settings: dict) -> Rotor:
        rotor_idx = rotor_settings['idx'] - 1

        rotor_settings = rotor_settings['settings']

        transform = [0] * 26
        for input, output in zip(rotor_settings['input'], rotor_settings['output']):
            input_pos = self.letter_to_position(input)
            output_pos = self.letter_to_position(output)

            transform[input_pos] = output_pos

        notch_position = self.letter_to_position(rotor_settings['notch_position'])

        rotor = Rotor(
            transform=transform, 
            idx=rotor_idx,
            notch_position=notch_position 
            )

        return rotor

    def create_plug_board(self, plug_board_settings: dict) -> Plug_Board:
        initial_mapping = plug_board_settings['plug_board']
        new_mapping = initial_mapping.copy()
        for key, item in initial_mapping.items():
            new_mapping[item] = key

        plug_board = Plug_Board(new_mapping)

        return plug_board

    def setup_enigma(self, path_to_enigma_settings: Path | str):
        path_to_enigma_settings = Path(path_to_enigma_settings)
        with path_to_enigma_settings.open('r', encoding='utf-8') as f:
            enigma_data = json.load(f)
            enigma_data = enigma_data['enigma']
            for item in enigma_data:
                if 'plug_board' in item:
                    self.plug_board = self.create_plug_board(item)
                    continue

                if item['idx'] == 0:
                    self.reflector = self.create_reflector(item)
                else:
                    rotor = self.create_rotor(item)
                    self.rotors.append(rotor)

            self.rotors.sort(key=lambda x: x.idx)
    
    def letter_to_position(self, letter: str = 'A') -> int:
        return ord(letter) - ord('A')

    def position_to_letter(self, position: int = 0) -> str:
        return chr(position + ord('A'))

    def plugboard_change(self, letter: str = 'A') -> str:
        return self.plug_board.change_letter(letter)

    def setup_rotors(self, initial_rotor_settings: list[int]):
        self.initial_rotor_settings = initial_rotor_settings
        for position, rotor in zip(initial_rotor_settings, self.rotors):
            rotor.set_position(position)

    def shift_rotors(self) -> None:
        for rotor in self.rotors[::-1]:
            idx = rotor.idx
            if idx == len(self.rotors) - 1:
                rotor.shift()
            else:
                next_rotor = self.rotors[idx + 1]
                next_rotor_notch_position = (next_rotor.notch_position + next_rotor.position) % 26
                if next_rotor_notch_position == self.notch_aline_position:
                    rotor.shift()

    def forward_pass(self, position: int = 0):
        self.shift_rotors()

        new_position = position
        for rotor in self.rotors[::-1]:
            if self.debug_mode:
                print(f'{self.position_to_letter(new_position)} -> {self.position_to_letter(rotor.letters_position[new_position])} => ', end='')
            new_position = rotor.forward_change(new_position)
            if self.debug_mode:
                print(f'{self.position_to_letter(rotor.letters_position[new_position])} -> {self.position_to_letter(new_position)}')
        return new_position

    def reflector_change(self, position: int = 0) -> int:
        new_position = self.reflector.change_letter(position)
        if self.debug_mode:
            print(f'{self.position_to_letter(position)} -> {self.position_to_letter(new_position)}')
        return new_position

    def backward_pass(self, position: int = 0):
        new_position = position
        for rotor in self.rotors:
            if self.debug_mode:
                print(f'{self.position_to_letter(new_position)} -> {self.position_to_letter(rotor.letters_position[new_position])} => ', end='')
            new_position = rotor.backward_change(new_position)
            if self.debug_mode:
                print(f'{self.position_to_letter(rotor.letters_position[new_position])} -> {self.position_to_letter(new_position)}')
        if self.debug_mode:
            print()
        return new_position

    def encode_letter(self, letter: str = 'A'):
        plug_board_letter = self.plugboard_change(letter)

        letter_position = self.letter_to_position(plug_board_letter)

        forward_pass_position = self.forward_pass(letter_position)

        reflector_position = self.reflector_change(forward_pass_position)

        backward_pass_position = self.backward_pass(reflector_position)

        new_letter_position = self.plugboard_change(backward_pass_position)

        new_letter = self.position_to_letter(new_letter_position)

        return new_letter

    def encode_message(self, message: str = ''):
        new_message = ''
        for letter in message:
            new_letter = self.encode_letter(letter)
            new_message += new_letter

        return new_message

def run():
    enigma = Enigma(debug_mode=False)

    enigma.setup_enigma('settings/rotor_settings_wikipedia.json')

    enigma.setup_rotors(initial_rotor_settings=[0, 0, 0])

    message = 'AAAAA'
    print(enigma.encode_message(message))


def main():
    run()

if __name__ == '__main__':
    main()