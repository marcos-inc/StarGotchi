"""SCOUT CADET (Endor, stage 1): a Wookiee youngster with a satchel strap and a sling.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='S', head='WOOKIEE_KID', outfit='fur', weapon='sling',
    gear=['bandolier'],
    colors=dict(
        f='#9a6a3c',
        F='#6a4424',
        s='#b88a5a',
        S='#8a6040',
        z='#4a2a18',
        n='#5a3a24',
        m='#c8ccd4'),
    rare=dict(
        f='#ece4d4',
        F='#b8ac96',
        s='#f4ecdc',
        S='#c8bca4'),
    name='SCOUT CADET')
