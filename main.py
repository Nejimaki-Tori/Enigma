# AAAAA -> BDZGO
import json
from pathlib import Path

class Plug_Board:

    def __init__(self, configuration: str = 'default'):
        self.configuration = {}

    def change_letter(self, letter: str = 'A'):
        return letter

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

class Deflector:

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
        self.deflector = None
        self.plug_board = Plug_Board()

    def create_deflector(self, deflector_settings: dict) -> Deflector:
        mapping = {}
        deflector_settings = deflector_settings['settings']
        for input, output in zip(deflector_settings['input'], deflector_settings['output']):
            input_pos = self.letter_to_position(input)
            ouptut_pos = self.letter_to_position(output)

            mapping[input_pos] = ouptut_pos

        deflector = Deflector(mapping)

        return deflector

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

    def setup_enigma(self, path_to_enigma_settings: Path | str):
        path_to_enigma_settings = Path(path_to_enigma_settings)
        with path_to_enigma_settings.open('r', encoding='utf-8') as f:
            enigma_data = json.load(f)
            enigma_data = enigma_data['enigma']
            for item in enigma_data:
                if item['idx'] == 0:
                    self.deflector = self.create_deflector(item)
                else:
                    rotor = self.create_rotor(item)
                    self.rotors.append(rotor)

            self.rotors.sort(key=lambda x: x.idx)


    def debug_output(myfunc):
            def debug_wrapper(*args, **kwargs):
                self = args[0]
                if not self.debug_mode:
                    return myfunc(*args, **kwargs)
                func_name = myfunc.__name__
                print(f'running function Enigma.{func_name}()')
                result = myfunc(*args, **kwargs)
                if func_name == 'forward_pass':
                    for rotor in self.rotors[::-1]:
                        idx = rotor.idx
                        print(f'rotor_{idx=}, {rotor.letters_position=}')
                    letter = self.position_to_letter(rotor.letters_position[result])
                    print(f'{func_name} {result=} for {letter=}')
                    print()
                elif func_name == 'shift_rotors':
                    print()
                    for rotor in self.rotors[::-1]:
                        idx = rotor.idx
                        print('-'*20)
                        print(f'Notch_position for rotor {idx}: {(rotor.notch_position + rotor.position) % 26}')
                        print(f'New letters position: {rotor.letters_position}')
                        print('-'*20)
                    print()
                elif func_name == 'setup_rotors':
                    for rotor in self.rotors:
                        idx = rotor.idx
                        print(f'{idx=} | {rotor.transform=}')
                elif func_name == 'backward_pass':
                    for rotor in self.rotors[::-1]:
                        idx = rotor.idx
                        print(f'rotor_{idx=}, {rotor.letters_position=}')
                    letter = self.position_to_letter(rotor.letters_position[result])
                    print(f'{func_name} {result=} for {letter=}')
                    print()
    
                return result
    
            return debug_wrapper
    
    def letter_to_position(self, letter: str = 'A') -> int:
        return ord(letter) - ord('A')

    def position_to_letter(self, position: int = 0) -> str:
        return chr(position + ord('A'))

    def plugboard_change(self, letter: str = 'A') -> str:
        return self.plug_board.change_letter(letter)

    @debug_output
    def setup_rotors(self, initial_rotor_settings: list[int]):
        self.initial_rotor_settings = initial_rotor_settings
        for position, rotor in zip(initial_rotor_settings, self.rotors):
            rotor.set_position(position)

    # @debug_output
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

    @debug_output
    def forward_pass(self, position: int = 0):
        self.shift_rotors()

        new_position = position
        for rotor in self.rotors[::-1]:
            print(f'{self.position_to_letter(new_position)} -> {self.position_to_letter(rotor.letters_position[new_position])} => ', end='')
            new_position = rotor.forward_change(new_position)
            print(f'{self.position_to_letter(rotor.letters_position[new_position])} -> {self.position_to_letter(new_position)}')
        return new_position

    def deflector_change(self, position: int = 0) -> int:
        new_position = self.deflector.change_letter(position)
        print(f'{self.position_to_letter(position)} -> {self.position_to_letter(new_position)}')
        return new_position

    @debug_output
    def backward_pass(self, position: int = 0):
        new_position = position
        for rotor in self.rotors:
            print(f'{self.position_to_letter(new_position)} -> {self.position_to_letter(rotor.letters_position[new_position])} => ', end='')
            new_position = rotor.backward_change(new_position)
            print(f'{self.position_to_letter(rotor.letters_position[new_position])} -> {self.position_to_letter(new_position)}')
        print()
        return new_position

    def encode_letter(self, letter: str = 'A'):
        plug_board_letter = self.plugboard_change(letter)

        letter_position = self.letter_to_position(plug_board_letter)

        forward_pass_position = self.forward_pass(letter_position)

        deflector_position = self.deflector_change(forward_pass_position)

        backward_pass_position = self.backward_pass(deflector_position)

        new_letter_position = self.plugboard_change(backward_pass_position)

        new_letter = self.position_to_letter(new_letter_position)

        return new_letter

    def encode_message(self, message: str = ''):
        new_message = ''
        for letter in message:
            new_letter = self.encode_letter(letter)
            new_message += new_letter

        return new_message

class UnitTest:

    def __init__(self, enigma: Enigma):
        self.enigma = enigma
        self.number_of_retries = 100

    def non_repeating_letter(self) -> bool:
        for letter_idx in range(26):

            self.enigma.setup_rotors()

            letter = chr(ord('A') + letter_idx)

            for iteration in range(self.number_of_retries):
                encoded_letter = self.enigma.encode_letter(letter)

                if letter == encoded_letter:
                    print(f'Letter {letter} was encoded as itself on iteration {iteration} with settings: {self.enigma.initial_rotor_settings}')
                    return False

            self.enigma.setup_rotors()

        return True

    def same_letter_in_sequence(self) -> bool:
        for letter_idx in range(26):

            self.enigma.setup_rotors()

            letter = chr(ord('A') + letter_idx)

            encoded_letter_prev = self.enigma.encode_letter(letter)
            for iteration in range(self.number_of_retries):
                encoded_letter_curr = self.enigma.encode_letter(letter)

                if encoded_letter_curr == encoded_letter_prev:
                    print(f'Letter {letter} was encoded the same way on iteration {iteration} with settings: {self.enigma.initial_rotor_settings}')
                    return False
                

    def run_tests(self):

        self.enigma.setup_rotors()

        flag = True

        flag = self.non_repeating_letter()

        flag = self.same_letter_in_sequence()

        if flag:
            print('OK!')


def run():
    enigma = Enigma(debug_mode=False)

    enigma.setup_enigma('settings/rotor_settings.json')

    enigma.setup_rotors(initial_rotor_settings=[0, 0, 0])

    message = 'AAAAA'
    print(enigma.encode_message(message))

    

def main():
    run()

if __name__ == '__main__':
    main()