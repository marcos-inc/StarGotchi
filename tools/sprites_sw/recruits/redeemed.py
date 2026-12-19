"""REDEEMED (Korriban, stage 3): turned from the Sith: pale robes, a blue blade.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='PUREBLOOD', outfit='robe', weapon='saber',
    gear=['tabard'],
    colors=dict(
        s='#c8504a',
        S='#8e3030',
        z='#5a1a1a',
        E='#a8e0ff',
        t='#d8d4cc',
        T='#aca69a',
        r='#8a8a92',
        R='#626270',
        b='#3a3440',
        L='#40a0ff'),
    rare=dict(
        t='#f0e8d0',
        T='#c8b890',
        r='#e8e0c8',
        R='#b8a880',
        n='#c8a040',
        L='#ffcc20'),
    name='REDEEMED')
