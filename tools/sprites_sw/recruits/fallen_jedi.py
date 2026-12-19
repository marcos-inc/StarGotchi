"""FALLEN JEDI (Coruscant, stage 3): the Knight who fell: dark robe, red blade.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='HUMAN_LONG', outfit='robe', weapon='saber',
    gear=[],
    colors=dict(
        s='#b07850',
        S='#86583a',
        z='#5a3020',
        h='#2a1e1a',
        H='#140e0c',
        t='#5a4a44',
        T='#3e322e',
        r='#3a2a2a',
        R='#241818',
        n='#1a1212',
        L='#ff3040'),
    rare=dict(
        t='#3a3a44',
        T='#26262e',
        r='#4a4a58',
        R='#30303c',
        L='#c060ff'),
    name='FALLEN JEDI')
