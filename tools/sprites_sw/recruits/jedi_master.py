"""JEDI MASTER (Coruscant, stage 4): a Master: grey hair and beard, a green blade.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='XL', head='HUMAN_BEARD', outfit='robe', weapon='saber',
    gear=['tabard'],
    colors=dict(
        s='#b07850',
        S='#86583a',
        z='#5a3020',
        h='#d0d0d4',
        H='#9a9aa2',
        t='#e0d4b4',
        T='#b8a884',
        r='#5e4a3a',
        R='#40322a',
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
    name='JEDI MASTER')
