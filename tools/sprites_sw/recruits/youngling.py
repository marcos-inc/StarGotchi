"""YOUNGLING (Coruscant, stage 1): a Temple youngling: cropped hair, one tuft, a training saber.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='S', head='HUMAN_CROP', outfit='tunic', weapon='saber',
    gear=[],
    colors=dict(
        s='#b07850',
        S='#86583a',
        z='#5a3020',
        h='#2a1e1a',
        H='#140e0c',
        t='#e8dcc0',
        T='#c0b090',
        p='#d0c0a0',
        P='#a89878',
        b='#6a4a30',
        n='#7a5434',
        L='#50e070'),
    rare=dict(
        t='#f6f2ea',
        T='#d4ccb4',
        r='#e8e2d4',
        R='#b4ab98',
        n='#c8a040',
        p='#e0d8c4',
        P='#b8ae98',
        L='#ffcc20'),
    name='YOUNGLING')
