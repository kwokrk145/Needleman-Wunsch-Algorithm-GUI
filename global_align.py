import random
def initialize_chart(seqa: list, seqb: list, gap):
    first_row = []
    values = [[[[x, i]] for i in range(len(seqa)+1)] for x in range(len(seqa)+1)]
    first_row = values[0]
    for index, element in enumerate(first_row):
        element.insert(0, index * gap)
    for i in range(1, len(seqa)+1):
        item = values[i][0]
        item.insert(0, i * gap)
    return values

def correct_sequences(seqa, seqb, gap):
    length_difference = len(seqa) - len(seqb)
    adding, ref = seqa, seqb
    if len(seqa) < len(seqb):
        length_difference *= -1
        adding, ref = seqb, seqa
    for i in range(length_difference):
        ref.append(adding[-1])
    return initialize_chart(seqa, seqb, gap)

def fill_score(sequences, match_info):
    top_seq, bot_seq = sequences
    travel_values = {}
    LT, LB = len(top_seq), len(bot_seq)
    if LT > LB:
        longer = LT
    elif LB > LT:
        longer = LB
    else:
        longer = LT
    chart = correct_sequences(top_seq, bot_seq, match_info[2])
    for x in range(1, longer+1):
        for y in range(1, longer+1):
            diagonal_score = chart[x-1][y-1][0]
            top_score = chart[x][y-1][0]
            bot_score = chart[x-1][y][0]
            scores = (diagonal_score, top_score, bot_score)
            result, check = find_optimal_score(top_seq, bot_seq, (x,y), scores, match_info)
            if check == "diagonal":
                if (x-1,y-1) not in travel_values:
                    travel_values[(x-1,y-1)] = [(x,y)]
                else: 
                    travel_values[(x-1,y-1)].append((x,y))
            elif check == "top":
                if (x,y-1) not in travel_values:
                    travel_values[(x,y-1)] = [(x,y)]
                else: 
                    travel_values[(x,y-1)].append((x,y))
            elif check == "bot":
                if (x-1,y) not in travel_values:
                    travel_values[(x-1,y)] = [(x,y)]
                else: 
                    travel_values[(x-1,y)].append((x,y))
            chart[x][y].insert(0, result)
    temporary_chart = chart[:]
    if LT > LB:
        chart = chart[:LB+1]
    elif LB > LT:
        for index, row in enumerate(temporary_chart):
            row = row[:LT+1]
            chart[index] = row
    first_row = chart[0][:]
    for i in first_row:
        current = first_row.index(i)
        if current != len(first_row) - 1:
            next_value = first_row[current + 1]
            if tuple(i[1]) not in travel_values:
                travel_values[tuple(i[1])] = [tuple(next_value[1])]
            else:
                travel_values[tuple(i[1])].append(tuple(next_value[1])) 
    for i in chart:
        value = chart.index(i)
        if value != len(chart) - 1:
            current = i[0][1]
            next_value = chart[value+1][0][1]
            if tuple(current) not in travel_values:
                travel_values[tuple(current)] = tuple(next_value)
            else:
                travel_values[tuple(current)].append(tuple(next_value))
    return chart, travel_values

def find_optimal_score(top_seq, bot_seq, coordinates, scores, match_info):
    match, mismatch, gap =  match_info
    diagonal, top, bot = scores
    x,y = coordinates
    if top_seq[y-1] == bot_seq[x-1]:
        new_diagonal = diagonal + match
    else:
        new_diagonal = diagonal + mismatch
    new_bot = bot + gap
    new_top = top + gap
    result = max(new_diagonal, new_bot, new_top)
    if result == new_diagonal:
        value = "diagonal"
    elif result == new_bot:
        value = "bot"
    elif result == new_top:
        value = "top"
    return result, value

def analyze_paths(path, seqa, seqb):
    top_aligned = []
    bot_aligned = []
    for coord in path:
        position = path.index(coord)
        if position != len(path) - 1:
            next_coord = path[position + 1]
            x1, y1 = coord
            x2, y2 = next_coord
            result = (x2-x1, y2-y1)
            if x2 == 0:
                x2 += 1
            if y2 == 0:
                y2 += 1
            if result == (1,1):
                bot_aligned.append(seqa[y2-1])
                top_aligned.append(seqb[x2-1])
            elif result == (1,0):
                bot_aligned.append("-")
                top_aligned.append(seqb[x2-1])
            elif result == (0,1):
                bot_aligned.append(seqa[y2-1])
                top_aligned.append("-")
    return top_aligned, bot_aligned

def determine_length(seqa, seqb):
    if len(seqa) > len(seqb):
        return seqb, seqa
    else:
        return seqa, seqb

def find_path(graph, start, end):
    path = [start]
    current = start
    while True:
        if current == end:
            break
        elif current not in graph:
            path = [start]
            current = start
        else:
            values = graph[current]
            current = random.choice(values)
            path.append(current)
    return path

def run(seqa, seqb, match_info):
    seqa, seqb = determine_length(seqa, seqb)
    seqa_copy, seqb_copy = seqa[:], seqb[:]
    chart, travel_info = fill_score((seqa, seqb), match_info)
    last_row_index = len(chart) - 1
    end_coordinate = tuple(chart[last_row_index][-1][1])
    path = find_path(travel_info, (0,0), end_coordinate)
    results = analyze_paths(path, seqa_copy, seqb_copy)
    final_scores, scores = [], []
    for row in chart:
        for col in row:
            scores.append(col[0])
        final_scores.append(scores)
        scores = []
    return results, final_scores
