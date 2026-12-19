"""DEFECTOR (Mustafar, stage 3): walked away from the dark: earth robes, a green blade.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='ZABRAK', outfit='robe', weapon='saber',
    gear=[],
    colors=dict(
        s='#d89a68',
        S='#a86e44',
        z='#6a3a20',
        t='#cfc0a0',
        T='#a8987a',
        r='#7a6a5a',
        R='#5a4c40',
        L='#50e070'),
    rare=dict(
        t='#f0e8d8',
        T='#c8bca4',
        r='#3a6a8a',
        R='#28506a',
        L='#40e0e0'),
    name='DEFECTOR')
