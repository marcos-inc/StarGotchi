"""JEDI KNIGHT (Coruscant, stage 3): a Knight in a brown travelling robe.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='HUMAN_LONG', outfit='robe', weapon='saber',
    gear=['tabard'],
    colors=dict(
        s='#b07850',
        S='#86583a',
        z='#5a3020',
        h='#2a1e1a',
        H='#140e0c',
        t='#d8c8a0',
        T='#b09c74',
        r='#7a5434',
        R='#58391f',
        b='#3a2a22',
        L='#40a0ff'),
    rare=dict(
        t='#f6f2ea',
        T='#d4ccb4',
        r='#e8e2d4',
        R='#b4ab98',
        n='#c8a040',
        p='#e0d8c4',
        P='#b8ae98',
        L='#ffcc20'),
    name='JEDI KNIGHT')
