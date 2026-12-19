"""WANDERER (Mustafar, stage 4): a hooded wanderer, horn tips through the cowl.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='XL', head='ZABRAK_HOOD', outfit='cloak', weapon='saber',
    gear=[],
    colors=dict(
        s='#d89a68',
        S='#a86e44',
        z='#6a3a20',
        t='#cfc0a0',
        T='#a8987a',
        r='#8a7058',
        R='#64503e',
        L='#40e0b0'),
    rare=dict(
        r='#3a6a8a',
        R='#28506a',
        t='#f0e8d8',
        T='#c8bca4',
        L='#40e0e0'),
    name='WANDERER')
