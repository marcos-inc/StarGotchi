"""CADET (Hoth, stage 1): an academy cadet: grey cap, grey jacket, a training blaster.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='S', head='HUMAN_CAP', outfit='uniform', weapon='pistol',
    gear=[],
    colors=dict(
        s='#f0c8a0',
        S='#c89870',
        z='#9a5a40',
        h='#8a5a30',
        H='#5e3c20',
        c='#8a8c90',
        C='#6a6c70',
        t='#9a9ca0',
        T='#74767c',
        p='#5a5c62',
        P='#44464c',
        b='#2a2a30',
        n='#3a3a40'),
    rare=dict(
        t='#3a3e46',
        T='#262a30',
        c='#2a2e36',
        C='#1a1c22',
        p='#30343c',
        P='#202328',
        a='#4a4e58',
        A='#30343c',
        W='#8a90a0'),
    name='CADET')
