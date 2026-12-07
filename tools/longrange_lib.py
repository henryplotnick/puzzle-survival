"""Distance travelled by the solver's bishop/rook/queen moves in a Lichess puzzle."""
F = 'abcdefgh'
def board_from_fen(fen):
    b = {}
    for r, row in enumerate(fen.split(' ')[0].split('/')):
        f = 0
        for ch in row:
            if ch.isdigit(): f += int(ch)
            else: b[(f, 7 - r)] = ch; f += 1
    return b
def sq(s): return (F.index(s[0]), int(s[1]) - 1)
def play(b, u):
    a, z = sq(u[:2]), sq(u[2:4]); p = b.pop(a, None)
    if p is None: return None
    if p in 'Kk' and abs(z[0] - a[0]) == 2:                       # castling: move the rook too
        rf, rt = ((7, 5) if z[0] > a[0] else (0, 3))
        r = b.pop((rf, a[1]), None)
        if r: b[(rt, a[1])] = r
    if p in 'Pp' and a[0] != z[0] and z not in b: b.pop((z[0], a[1]), None)   # en passant
    if len(u) == 5: p = u[4].upper() if p.isupper() else u[4]
    b[z] = p; return p
def solver_slides(fen, moves):
    """[(move index in solution, piece letter, squares travelled, capture?)] for the solver's B/R/Q moves."""
    b = board_from_fen(fen); out = []
    for k, u in enumerate(moves):
        a, z = sq(u[:2]), sq(u[2:4]); piece = b.get(a); cap = z in b
        if piece is None: return None
        if k % 2 == 1 and piece.upper() in 'BRQ':
            out.append(((k - 1) // 2, piece.upper(), max(abs(z[0] - a[0]), abs(z[1] - a[1])), cap))
        play(b, u)
    return out
