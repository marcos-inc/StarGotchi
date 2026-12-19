"""PALACE SPY (Naboo, stage 3): a hooded spy, lit eyes in the shadow, a hidden knife.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='TWILEK_HOOD', outfit='cloak', weapon='knife',
    gear=[],
    colors=dict(
        s='#78b8d8',
        S='#4e88aa',
        z='#2a4a6a',
        E='#ffd040',
        r='#2a2a38',
        R='#1a1a24',
        t='#3a3a4a',
        T='#262632',
        b='#16161c'),
    rare=dict(
        r='#4a1a4a',
        R='#300e30',
        t='#2a2a38',
        T='#1a1a24'),
    name='PALACE SPY')
