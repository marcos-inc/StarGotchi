"""SITH LORD (Korriban, stage 4): a Lord: black cowl, a metal half-mask, a red blade.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='XL', head='PUREBLOOD_MASK', outfit='cloak', weapon='saber',
    gear=[],
    colors=dict(
        s='#c8504a',
        S='#8e3030',
        z='#5a1a1a',
        E='#ff4030',
        r='#1e1a22',
        R='#100e14',
        t='#3a1a22',
        T='#24101a',
        m='#8a8c98',
        M='#4a4c58',
        L='#ff3040'),
    rare=dict(
        r='#3a0a14',
        R='#24060c',
        t='#1e1a22',
        T='#100e14',
        m='#e0b840',
        M='#9a7420',
        L='#b060ff'),
    name='SITH LORD')
