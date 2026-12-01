"""English draughts. The playable squares occupy an 8x8, 64-bit board."""
import json
import os
from functools import lru_cache
from http.client import HTTPConnection, HTTPSConnection
from urllib.parse import urlsplit

SQUARES = [i for i in range(64) if (i // 8 + i % 8) % 2 == 0]
PLAY = sum(1 << i for i in SQUARES)
FILES = [0x0101010101010101 << i for i in range(8)]
RANKS = [255 << (8*i) for i in range(8)]
CROWN = RANKS[7], RANKS[0]
CENTER = sum(1 << i for i in SQUARES if 2 <= i//8 <= 5 and 2 <= i%8 <= 5)
CORE = (1<<27) | (1<<36)
EDGE = FILES[0] | FILES[7]
DIAG = 0x8040201008040201
LABEL = [chr(97+i%8)+str(1+i//8) for i in range(64)]
MATE = 20000
LIMIT = 20000
GAME_NODES = 700000


def shift(bits, direction):
    if direction == 0:
        return (bits & ~FILES[0]) << 7
    if direction == 1:
        return (bits & ~FILES[7]) << 9
    if direction == 2:
        return (bits & ~FILES[7]) >> 7
    return (bits & ~FILES[0]) >> 9


LEFT = PLAY & ~FILES[0]
RIGHT = PLAY & ~FILES[7]


def steps(own, other, kings, side, capture):
    empty = PLAY ^ (own | other)
    up, down = (own & kings, own) if side else (own, own & kings)
    a, b = (up & LEFT) << 7, (up & RIGHT) << 9
    c, d = (down & RIGHT) >> 7, (down & LEFT) >> 9
    if capture:
        a = (a & other & LEFT) << 7
        b = (b & other & RIGHT) << 9
        c = (c & other & RIGHT) >> 7
        d = (d & other & LEFT) >> 9
    return a & empty, b & empty, c & empty, d & empty


def jumps(start, path, own, other, kings, side):
    king = start & kings
    empty = PLAY ^ (own | other)
    extended = False
    directions = range(4) if king else range(2*side, 2*side+2)
    for direction in directions:
        mid = shift(start, direction) & other
        dest = shift(mid, direction) & empty
        if dest:
            extended = True
            route = path + (dest,)
            remaining = other ^ mid
            new_own = own ^ start ^ dest
            new_kings = kings & ~(start | mid)
            if not king and dest & CROWN[side]:
                yield route, (remaining, new_own, new_kings | dest, 1-side, 0)
            else:
                yield from jumps(dest, route, new_own, remaining,
                                 new_kings | (dest if king else 0), side)
    if not extended and len(path) > 1:
        yield path, (other, own, kings, 1-side, 0)


def children(position, masks, capture):
    own, other, kings, side, quiet = position
    seen = 0
    result = []
    for direction, dest in enumerate(masks):
        while dest:
            square = dest & -dest
            dest ^= square
            start = shift(square, direction ^ 2)
            if capture:
                start = shift(start, direction ^ 2)
                if not start & seen:
                    seen |= start
                    result.extend(jumps(start, (start,), own, other, kings, side))
            else:
                new_kings = kings
                if start & kings or square & CROWN[side]:
                    new_kings = (kings & ~start) | square
                result.append(((start, square), (other, own ^ start ^ square,
                                                 new_kings, 1-side, quiet+1)))
    return result


def legal(position):
    masks = steps(*position[:4], True)
    capture = any(masks)
    if not capture:
        masks = steps(*position[:4], False)
    return children(position, masks, capture)


def distance(a, b):
    a = a.bit_length()-1
    b = b.bit_length()-1
    return max(abs(a//8-b//8), abs(a%8-b%8))


@lru_cache(maxsize=32768)
def evaluate(own, other, kings, side, quiet, mobility):
    own_kings = own & kings
    other_kings = other & kings
    men = own ^ own_kings
    enemy_men = other ^ other_kings
    count = int.bit_count
    n, m = count(own), count(other)
    material = 100*(n-m) + 46*(count(own_kings)-count(other_kings))
    value = material + 12*material//(n+m)
    enemy = steps(other, own, kings, 1-side, False)
    value += 2*(mobility-count(enemy[0]|enemy[1]|enemy[2]|enemy[3]))
    value += 4*(count(own & CENTER)-count(other & CENTER))
    value += 5*(count(own_kings & CORE)-count(other_kings & CORE))
    value += 3*(count(own_kings & DIAG)-count(other_kings & DIAG))
    value -= 3*(count(men & EDGE)-count(enemy_men & EDGE))
    for rank, weight in enumerate((7, 4, 0, 2, 5, 11, 20)):
        row = rank if side == 0 else 7-rank
        value += weight*(count(men & RANKS[row])-count(enemy_men & RANKS[7-row]))
    if n+m <= 8 and material:
        hunters, targets = (own_kings, other) if material > 0 else (other_kings, own)
        if hunters and targets:
            # Pressure the last pieces instead of circling in the center.
            target = targets & -targets
            chase = 7-distance(hunters & -hunters, target)
            if hunters & (hunters-1):
                rest = hunters & (hunters-1)
                chase += 7-distance(rest & -rest, target)
            value += chase*4 if material > 0 else -chase*4
    if quiet > 20:
        value = value*(40-quiet)//20
    return value


class Budget(Exception):
    pass


def choose(position, limit=LIMIT, remaining=400, bank=None):
    root = legal(position)
    if len(root) <= 1:
        return root[0][0] if root else ()
    table = {}
    history = {}
    nodes = 0

    def search(pos, depth, alpha, beta, ply):
        nonlocal nodes
        nodes += 1
        if nodes > limit:
            raise Budget
        own, other, kings, side, quiet = pos
        if quiet >= 40:
            return 0
        if not own:
            return -MATE+ply
        if not other:
            return MATE-ply
        key = (pos, ply)
        item = table.get(key)
        if item:
            d, value, flag, best_path = item
            if ply and d >= depth and (not flag or flag == 1 and value >= beta
                                      or flag == -1 and value <= alpha):
                return value
        else:
            best_path = None
        masks = steps(own, other, kings, side, True)
        capture = any(masks)
        if not capture:
            masks = steps(own, other, kings, side, False)
            if not any(masks):
                return -MATE+ply
            if depth <= 0 and ply < remaining:
                return evaluate(*pos, (masks[0]|masks[1]|masks[2]|masks[3]).bit_count())
        if ply >= remaining:
            return 0
        moves = children(pos, masks, capture)
        if len(moves) > 1:
            moves.sort(key=lambda move: (
                move[0] == best_path,
                len(move[0]),
                bool(move[0][-1] & CROWN[side] & ~kings),
                history.get((side, move[0][0], move[0][-1]), 0),
                bool(move[0][-1] & CENTER),
            ), reverse=True)
        original_alpha = alpha
        best = -MATE-1
        for index, (path, child) in enumerate(moves):
            next_depth = depth-1
            if index:
                # Search late, quiet moves shallowly before reopening a promising line.
                reduction = int(depth >= 4 and index >= 3 and not capture
                                and not (path[-1] & CROWN[side] and not path[0] & kings)
                                and quiet < 30)
                score = -search(child, next_depth-reduction, -alpha-1, -alpha, ply+1)
                if score > alpha and (reduction or score < beta):
                    score = -search(child, next_depth, -beta, -alpha, ply+1)
            else:
                score = -search(child, next_depth, -beta, -alpha, ply+1)
            if score > best:
                best, best_path = score, path
            if score > alpha:
                alpha = score
            if score >= beta:
                if not capture:
                    h = side, path[0], path[-1]
                    history[h] = history.get(h, 0) + depth*depth
                break
        table[key] = depth, best, 1 if best >= beta else -1 if best <= original_alpha else 0, best_path
        return best

    answer = root[0][0]
    try:
        for depth in range(1, 41):
            score = search(position, depth, -MATE-1, MATE+1, 0)
            answer = table[position, 0][3]
            if abs(score) > MATE-100:
                break
    except Budget:
        pass
    if bank is not None:
        bank[0] -= min(nodes, limit)
    return answer


def parse(position):
    board, turn, quiet = position.split()
    black = white = kings = 0
    for square, piece in zip(SQUARES, board):
        bit = 1 << square
        if piece in 'bB':
            black |= bit
        if piece in 'wW':
            white |= bit
        if piece in 'BW':
            kings |= bit
    if turn == 'b':
        return black, white, kings, 0, int(quiet)
    return white, black, kings, 1, int(quiet)


def notation(path):
    return ''.join(LABEL[bit.bit_length()-1] for bit in path)


def play():
    url = urlsplit(os.environ['MAKEFUN_ENV_URL'])
    conn = (HTTPSConnection if url.scheme == 'https' else HTTPConnection)(
        url.netloc, timeout=120)
    prefix = url.path.rstrip('/')

    def post(endpoint, payload):
        conn.request('POST', prefix+endpoint, json.dumps(payload),
                     {'Content-Type': 'application/json'})
        response = conn.getresponse()
        data = json.loads(response.read())
        if response.status != 200:
            raise RuntimeError(data)
        return data

    game = post('/game', {})
    bank = [GAME_NODES]
    while game['status'] != 'done':
        if game['status'] == 'over':
            bank[0] = GAME_NODES
            game = post('/game', {})
            continue
        if game['status'] != 'your_move':
            raise RuntimeError(game['status'])
        pos = parse(game['position'])
        remaining = game['max_plies'] - game['plies']
        # Taper long games and reserve an equal share for every possible turn.
        turns_left = (remaining + 1) // 2
        share = bank[0] // max(1, min(16, turns_left))
        reserve = 800 * (turns_left - 1)
        limit = min(LIMIT if (pos[0] | pos[1]).bit_count() > 7 else 12000,
                    max(800, share), bank[0] - reserve)
        path = choose(pos, limit, remaining, bank)
        game = post('/move' if path else '/resign',
                    dict(game=game['game'], move=notation(path)) if path
                    else dict(game=game['game']))


if __name__ == '__main__':
    play()
