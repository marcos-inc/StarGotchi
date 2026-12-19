"""FOREST SCOUT (Endor, stage 2): a Wookiee forest scout with a bandolier and a bowcaster.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='M', head='WOOKIEE', outfit='fur', weapon='bowcaster',
    gear=['bandolier'],
    colors=dict(
        f='#8a5a34',
        F='#5e3c22',
        s='#b88a5a',
        S='#8a6040',
        z='#4a2a18',
        n='#4a3020'),
    rare=dict(
        f='#ece4d4',
        F='#b8ac96',
        s='#f4ecdc',
        S='#c8bca4'),
    name='FOREST SCOUT')
