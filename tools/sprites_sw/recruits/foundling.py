"""FOUNDLING (Tatooine, stage 1): a Rodian foundling in a desert wrap, a little blaster.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='S', head='RODIAN', outfit='wrap', weapon='pistol',
    gear=[],
    colors=dict(
        s='#6aa860',
        S='#46784a',
        z='#2a4a2a',
        t='#d8c098',
        T='#b09870',
        c='#8a5a3a',
        C='#6a4028',
        p='#a08a68',
        P='#7a684c',
        b='#5a4232',
        n='#6a4c34'),
    rare=dict(
        t='#3a3a44',
        T='#26262e',
        c='#e0b840',
        C='#a88420',
        p='#2a2a30',
        P='#1a1a20'),
    name='FOUNDLING')
