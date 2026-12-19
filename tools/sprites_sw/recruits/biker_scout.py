"""BIKER SCOUT (Endor, stage 3): a Wookiee in olive scout armour: a brimmed ranger helm with one amber goggle band.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='SCOUT', outfit='armor', weapon='pistol',
    gear=['gloves'],
    colors=dict(
        f='#7a4e2c',
        F='#52341c',
        a='#7a8460',
        A='#565e42',
        W='#a8b088',
        t='#3a3a30',
        T='#26261e',
        v='#2a2418',
        V='#ffb030',
        b='#2a2420',
        n='#3a3426',
        m='#9a9ea8',
        M='#5a5e6a'),
    rare=dict(
        a='#e8eaee',
        A='#a8acb8',
        W='#ffffff',
        t='#8a8e98',
        T='#6a6e78',
        V='#40c8ff'),
    name='BIKER SCOUT')
