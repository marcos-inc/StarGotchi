"""DARK JEDI (Coruscant, stage 4): hood up, eyes gone yellow, a red blade.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='XL', head='HUMAN_HOOD', outfit='cloak', weapon='saber',
    gear=[],
    colors=dict(
        s='#a07860',
        S='#6e5040',
        z='#5a3020',
        h='#2a1e1a',
        H='#140e0c',
        E='#ffd040',
        t='#4a2a30',
        T='#30181c',
        r='#2a2228',
        R='#18141a',
        L='#ff3040'),
    rare=dict(
        t='#2a2a5a',
        T='#1a1a3a',
        r='#3a3a6a',
        R='#24244a',
        L='#c060ff'),
    name='DARK JEDI')
