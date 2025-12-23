import argparse
import csv
import sys


parser = argparse.ArgumentParser(description='Save CSV level as ARR files.')
parser.add_argument('input', nargs='?', type=argparse.FileType('r'), help='CSV level file', default='zielony.csv')
parser.add_argument('output', nargs='?', type=str, help='Saved ARR files prefix', default='ch1_normal')
parser.add_argument('--player-pos-x', nargs='?', type=int, help='Player position (X)', default=13)
parser.add_argument('--player-pos-y', nargs='?', type=int, help='Player position (Y)', default=5)


args = parser.parse_args()

raw_data = list(csv.reader(args.input))
[width, height] = [len(raw_data[0]) + 2, len(raw_data) + 2]
for row in raw_data:
    row.insert(0, 'w')
    row.append('w')
raw_data.insert(0, ['w'] * width)
raw_data.append(['w'] * width)


def translate_bg(cell):
    if cell == 'w': # wall
        return 'MUR'
    elif cell == '.': # nothing
        return 'MUR'
    elif cell == 'z': # grass
        return 'TRAWA'
    elif cell == 'b': # gate
        return 'TRAWA'
    elif cell == 'e': # emitter 
        return 'BRUK'
    elif cell == 'n': # recording
        return 'TRAWA'
    elif cell == 'r': # robot
        return 'BRUK'
    elif cell == 'c': # hovered button
        return 'TRAWA'
    elif cell == 'p': # button
        return 'TRAWA'
    elif cell == 'g': # generator
        return 'TRAWA'

def translate_fg(cell):
    if cell == 'w': # wall
        return ''
    elif cell == '.': # nothing
        return ''
    elif cell == 'z': # grass
        return ''
    elif cell == 'b': # gate
        return 'DRZWI_RED_PION'
    elif cell == 'e': # emitter 
        return 'SERCE_KRZACZORA'
    elif cell == 'n': # recording
        return 'TRATWA'
    elif cell == 'r': # robot
        return 'MASKA'
    elif cell == 'c': # hovered button
        return 'POSADZKA_POPEKANA'
    elif cell == 'p': # button
        return 'KLUCZ_RED'
    elif cell == 'g': # generator
        return 'OSTRZALKA_DUZA'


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
