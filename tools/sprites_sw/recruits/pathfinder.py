"""PATHFINDER (Endor, stage 3): a Wookiee pathfinder in a green camo poncho.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='WOOKIEE', outfit='fur', weapon='bowcaster',
    gear=['bandolier', 'cape'],
    colors=dict(
        f='#7a4e2c',
        F='#52341c',
        s='#b88a5a',
        S='#8a6040',
        z='#4a2a18',
        n='#3a2618',
        c='#4a6a3a',
        C='#344c28'),
    rare=dict(
        f='#ece4d4',
        F='#b8ac96',
        s='#f4ecdc',
        S='#c8bca4'),
    name='PATHFINDER')
