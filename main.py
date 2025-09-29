import random

matrix = []
bomb = -1

for i in range(8):
    row = []
    for j in range(8):
        row += [0]
    matrix += [row]

for i in range(10):
    row = random.randint(0,7)
    column = random.randint(0,7)
    matrix[row][column] = bomb

for row in range(8):
    for column in range (8):
        if matrix[row][column] == bomb:
            continue
        bombsCounter = 0
        offsets = [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]
        for offset_row, offset_col in offsets:
            neighbor_row = row + offset_row
            neighbor_col = column + offset_col
            if (neighbor_row >= 0 and neighbor_row <= 7) and (neighbor_col >= 0 and neighbor_col <= 7):
                if matrix[neighbor_row][neighbor_col] == bomb:
                    bombsCounter += 1
        matrix[row][column] = bombsCounter

print(matrix)
    