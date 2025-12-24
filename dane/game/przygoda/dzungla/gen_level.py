import argparse
import csv


WIDTH_LIMIT = 40
HEIGHT_LIMIT = 50


parser = argparse.ArgumentParser(description='Save CSV level as ARR files.')
parser.add_argument('input', nargs='?', type=argparse.FileType('r'), help='CSV level file', default='zielony.csv')
parser.add_argument('output', nargs='?', type=str, help='Saved ARR files prefix', default='ch1_normal')
parser.add_argument('--player-pos-x', nargs='?', type=int, help='Player position (X)', default=13)
parser.add_argument('--player-pos-y', nargs='?', type=int, help='Player position (Y)', default=5)


args = parser.parse_args()

raw_data = list(csv.reader(args.input))
[width, height] = [len(raw_data[0]) + 2, len(raw_data) + 2]
if width > WIDTH_LIMIT:
    raise ValueError("Map width too great", width, WIDTH_LIMIT)
if height > HEIGHT_LIMIT:
    raise ValueError("Map height too great", height, HEIGHT_LIMIT)
for row in raw_data:
    row.insert(0, 'w')
    row.append('w')
raw_data.insert(0, ['w'] * width)
raw_data.append(['w'] * width)


def translate_bg(cell):
    cell = cell.strip()
    if cell == 'w': # border
        return 'MUR'
    elif cell == '.': # nothing
        return 'MUR'
    elif cell == 'z': # grass
        return 'TRAWA'
    elif cell == 'zr': # grass (robot)
        return 'TRAWA_ROBOT'
    elif cell[0] == 'e': # emitter 
        return 'BRUK'
    elif cell == 'n': # recording
        return 'TRAWA'
    elif cell == 'r': # robot
        return 'TRAWA_ROBOT'
    elif cell[0] == 'b': # gate or button
        return 'TRAWA'
    elif cell[:2] == '*b': # timer gate or button
        return 'TRAWA'
    elif cell[0] == 'g': # generator
        return 'TRAWA'
    elif cell == 'i': # incubator
        return 'TRAWA'
    else:
        raise ValueError("Value out of range", cell)

def translate_fg(cell):
    cell = cell.strip()
    if cell == 'w': # border
        return ''
    elif cell == '.': # nothing
        return ''
    elif cell == 'z': # grass
        return ''
    elif cell == 'zr': # grass (robot)
        return ''
    elif cell == 'bh1': # gate (horizontal)
        return 'BRAMKA_POZ1'
    elif cell == 'bh2': # gate (horizontal)
        return 'BRAMKA_POZ2'
    elif cell == 'bh3': # gate (horizontal)
        return 'BRAMKA_POZ3'
    elif cell == 'bv1': # gate (vertical)
        return 'BRAMKA_PION1'
    elif cell == 'bv2': # gate (vertical)
        return 'BRAMKA_PION2'
    elif cell == 'bv3': # gate (vertical)
        return 'BRAMKA_PION3'
    elif cell == 'bh1p': # button (for gate bh1)
        return 'BRAMKA_POZ1_PRZYCISK'
    elif cell == 'bh2p': # button (for gate bh2)
        return 'BRAMKA_POZ2_PRZYCISK'
    elif cell == 'bh3p': # button (for gate bh3)
        return 'BRAMKA_POZ3_PRZYCISK'
    elif cell == 'bv1p': # button (for gate bv1)
        return 'BRAMKA_PION1_PRZYCISK'
    elif cell == 'bv2p': # button (for gate bv2)
        return 'BRAMKA_PION2_PRZYCISK'
    elif cell == 'bv3p': # button (for gate bv3)
        return 'BRAMKA_PION3_PRZYCISK'
    elif cell == '*bh1': # gate (horizontal, timer)
        return 'NIEKTORE_BRAMKA_POZ1'
    elif cell == '*bh1p': # timer button (for *bh1)
        return 'NIEKTORE_BRAMKA_POZ1_PRZYCISK'
    elif cell == '*bv1': # gate (vertical, timer)
        return 'NIEKTORE_BRAMKA_PION1'
    elif cell == '*bv1p': # timer button (for *bv1)
        return 'NIEKTORE_BRAMKA_PION1_PRZYCISK'
    elif cell == 'el': # emitter 
        return 'EMITER_L'
    elif cell == 'er': # emitter 
        return 'EMITER_R'
    elif cell == 'eu': # emitter 
        return 'EMITER_U'
    elif cell == 'ed': # emitter 
        return 'EMITER_D'
    elif cell == 'n': # recording
        return 'HELP'
    elif cell == 'r': # robot
        return 'ROBOT'
    elif cell == 'gh1': # generator gate (horizontal)
        return 'GENERATOR_POZ1'
    elif cell == 'gh2': # generator gate (horizontal)
        return 'GENERATOR_POZ2'
    elif cell == 'gh3': # generator gate (horizontal)
        return 'GENERATOR_POZ3'
    elif cell == 'gv1': # generator gate (vertical)
        return 'GENERATOR_PION1'
    elif cell == 'gv2': # generator gate (vertical)
        return 'GENERATOR_PION2'
    elif cell == 'gv3': # generator gate (vertical)
        return 'GENERATOR_PION3'
    elif cell == 'gh1p': # generator (for gate bh1)
        return 'GENERATOR_POZ1_PRZYCISK'
    elif cell == 'gh2p': # generator (for gate bh2)
        return 'GENERATOR_POZ2_PRZYCISK'
    elif cell == 'gh3p': # generator (for gate bh3)
        return 'GENERATOR_POZ3_PRZYCISK'
    elif cell == 'gv1p': # generator (for gate bv1)
        return 'GENERATOR_PION1_PRZYCISK'
    elif cell == 'gv2p': # generator (for gate bv2)
        return 'GENERATOR_PION2_PRZYCISK'
    elif cell == 'gv3p': # generator (for gate bv3)
        return 'GENERATOR_PION3_PRZYCISK'
    elif cell == 'i': # incubator
        return 'INKUBATOR'
    else:
        raise ValueError("Value out of range", cell)


data_bg = [
    translate_bg(cell)
    for row in raw_data
    for cell in row
]
data_bg += [width, height, args.player_pos_x, args.player_pos_y]

data_fg = [
    translate_fg(cell)
    for row in raw_data
    for cell in row
]


def write_arr(f, data):
    type_bytes = {int: b'\x01\0\0\0', str: b'\x02\0\0\0', bool: b'\x03\0\0\0', float: b'\x04\0\0\0'}

    f.write(len(data).to_bytes(4, 'little'))
    for i in range(len(data)):
        element = data[i]
        if type(element) not in type_bytes:
            raise Exception(f'Unsupported data type {type(element)} at index {i}')
        f.write(type_bytes[type(element)])
        if type(element) is int:
            f.write(element.to_bytes(4, 'little', signed=True))
        elif type(element) is str:
            f.write(len(element).to_bytes(4, 'little'))
            f.write(element.encode('cp1250'))
        elif type(element) is bool:
            f.write((1 if element else 0).to_bytes(4, 'little'))
        elif type(element) is float:
            f.write((round(element * 10000)).to_bytes(4, 'little', signed=True))
        else:
            raise Exception(f'Unsupported data type {type(element)} at index {i}')


with open(f'{args.output}_bkg.arr', 'wb') as f_bg:
    write_arr(f_bg, data_bg)

with open(f'{args.output}_pola.arr', 'wb') as f_fg:
    write_arr(f_fg, data_fg)
