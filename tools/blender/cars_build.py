"""Moderne Pkw-Modelle (Stil europäischer Fahrzeuge ca. 2018 bis 2025, ohne Marken und Logos) als GLB.

  Blender -b -P tools/blender/cars_build.py -- [Namen …] [--schnell] [--ziel <Ordner>]

Ohne Namen werden alle Modelle gebaut. Ausgabe: godot/assets/models/cars/<name>.glb und Einträge in MANIFEST.json (nur
die eigenen Schlüssel). --schnell lässt das Einbacken der Verdeckung weg (zum Formen).

Aufbau: cars_skin.py (Flächen, Triangulierung, Verdeckung), cars_shape.py (Grundform), cars_parts.py (Fugen, Leuchten,
Scheiben, Anbauteile), cars_inner.py (Räder, Innenraum), cars_mesh.py (Export).

Knoten der GLBs (siehe godot/scripts/car_model.gd): Wurzel „Car“ mit
  Body, Glass, Interior, Lights          Nahmodell
  Wheel_FL/FR/RL/RR                      Leerknoten in Radmitte mit Rim_xx und Tire_xx (linke Räder 180° gedreht)
  Far                                    zusammengefasstes Fernmodell mit Rädern (parkende Autos, ferner Verkehr)
  Shade                                  Schattenkörper (cars_shade.py), unsichtbar, wirft den Schatten des Nahmodells
Fahrzeug schaut nach -Z, rechts = +X, Ursprung am Boden mittig zwischen den Achsen.
Materialien: CarPaint, CarDetail (Teilnummer in UV.x), Glass (Glasart in UV.x), LampEmit (Leuchtenart in UV.x);
UV2.x = eingebackene Verdeckung.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
import traceback

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cars_inner as I  # noqa: E402
import cars_mesh as M  # noqa: E402
import cars_shade  # noqa: E402
import cars_skin as K  # noqa: E402
from cars_lib import pchip, srgb  # noqa: E402
from cars_parts import Builder, clip_half, curve, lerp, resample, ribbon  # noqa: E402
from cars_shape import Shape  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CARS = os.path.abspath(os.path.join(HERE, "..", "..", "godot", "assets", "models", "cars"))


def fline(pts):
    """Höhenlinie z(d) durch Stützpunkte"""
    return K.table(pts, 0.0, 6.5, 0.10)


# --------------------------------------------------------------------------------------------------
# Entwürfe: Maße (m) über d = Abstand von der Fahrzeugspitze; Umfangsmaße an Bug/Heck für 1,88 m Breite
# --------------------------------------------------------------------------------------------------
def spec_limousine():
    L = 4.95
    return dict(
        klass="Obere Mittelklasse, Stufenheck", L=L, W=1.88, H=1.465, wb=2.96, fo=0.86, track=1.62,
        rw=0.345, tw=0.235, rim_r=0.255, gc=0.165, Rn=0.62, nn=2.5, Rt=0.44, nt=3.6,
        wheel="double", paint="#5C6368",
        belt=[(0, 0.735), (0.22, 0.80), (0.8, 0.90), (1.60, 0.985), (2.8, 0.985), (4.30, 1.03), (4.75, 1.02), (L, 0.985)],
        roof=[(2.25, 1.405), (2.80, 1.465), (3.30, 1.455), (3.75, 1.395)],
        low=[(0, 0.21), (0.45, 0.18), (1.3, 0.175), (3.4, 0.175), (4.3, 0.22), (L, 0.30)],
        taper=[(0, 0.94), (0.86, 0.985), (2.4, 1.0), (3.82, 0.995), (L, 0.93)],
        tumble=[(1.58, 0.11), (2.8, 0.14), (4.4, 0.20)],
        crown=[(0, 0.0), (0.25, 0.04), (1.58, 0.055), (4.42, 0.03), (4.8, 0.025), (L, 0.0)],
        d_cowl=1.58, d_head=2.28, d_rend=3.72, d_bl=4.42, rw_pow=1.45,
        sw=[(1.80, 2.80), (2.88, 3.70), (3.735, 4.06)], door_end=3.735, dlo_tilt=0.14,
        crease=[dict(f=fline([(0.6, 0.80), (1.6, 0.845), (3.0, 0.862), (4.9, 0.905)]), t=0.0075, h=0.055, d0=0.95, d1=4.80, fade=0.55),
                dict(f=fline([(1.3, 0.30), (2.5, 0.335), (3.6, 0.40)]), t=0.010, h=0.060, d0=1.25, d1=3.45, fade=0.30)],
        bump_f=[dict(z=0.60, t=0.012, h=0.018, rise=0.03)], bump_r=[dict(z=0.543, t=0.022, h=0.012, rise=0.024)],
        tbx=0.045, tbz=0.040, d_seat=2.62, d_rseat=3.50, chrome_trim=True, pano=(2.45, 3.45), cabin="ober", design=design_limousine,
    )


def design_limousine(D):
    ht = [(0.42, 0.700), (0.70, 0.722), (1.00, 0.775)]
    hb = [(0.47, 0.632), (0.72, 0.622), (0.985, 0.682)]
    D.lamp("front", ht, hb, [
        ("bar", "DaylightEmit", 0.03, 0.97, 0.05, 0.17, 0.010), ("bar", "DaylightEmit", 0.86, 0.95, 0.17, 0.86, 0.014),
        ("proj", 0.25, 0.60, 0.022), ("proj", 0.47, 0.60, 0.022),
        ("bar", "IndicatorEmit", 0.62, 0.84, 0.50, 0.66, 0.022), ("field", "Reflector", 0.60, 0.85, 0.70, 0.90, 0.030)])
    gt = [(-0.44, 0.545), (-0.36, 0.655), (0.36, 0.655), (0.44, 0.545)]
    gb = [(-0.44, 0.545), (-0.39, 0.425), (0.39, 0.425), (0.44, 0.545)]
    D.grille(gt, gb, bars=5, bar="BlackGloss", frame="Chrome", w=0.013)
    D.grille([(-0.52, 0.345), (0.52, 0.345)], [(-0.46, 0.245), (0.46, 0.245)], bars=2, r=0.02, w=0.010)
    D.grille([(0.64, 0.42), (0.95, 0.455)], [(0.66, 0.275), (0.90, 0.31)], bars=2, r=0.022, w=0.010, depth=0.06)
    D.trim("front", [(0.66, 0.262), (0.92, 0.300)], 0.010)
    D.plate("front", 0.36)
    D.hood()
    D.gap("side", [(0.30, 0.655), (0.40, 0.60), (0.47, 0.50)])
    # Heck
    tt = [(0.30, 0.888), (0.70, 0.900), (1.06, 0.905)]
    tb = [(0.30, 0.822), (0.70, 0.800), (1.03, 0.842)]
    D.lamp("rear", tt, tb, [
        ("bar", "TaillightEmit", 0.03, 0.97, 0.10, 0.28, 0.008), ("bar", "BrakeLightEmit", 0.05, 0.60, 0.38, 0.62, 0.014),
        ("bar", "TaillightEmit", 0.66, 0.94, 0.38, 0.62, 0.012), ("bar", "IndicatorEmit", 0.30, 0.94, 0.70, 0.84, 0.016),
        ("bar", "ReverseEmit", 0.05, 0.26, 0.70, 0.84, 0.016)], lens="LensRed", depth=0.035)
    D.trim("rear", [(-0.29, 0.852), (0.29, 0.852)], 0.018)
    D.region("rear", [(-0.31, 0.745), (0.31, 0.745), (0.29, 0.605), (-0.29, 0.605)], "CarPaint", 0.012, r=0.02, ring=0.003)
    D.plate("rear", 0.675)
    D.gap("rear", [(0.0, 0.568), (0.50, 0.570), (0.80, 0.585), (1.10, 0.60)])
    D.gap("rear", [(0.66, 0.965), (0.655, 0.90), (0.64, 0.80), (0.62, 0.68), (0.60, 0.572)], smooth=False)
    D.gap("top", [(0.70, 4.44), (0.695, 4.60), (0.685, 4.76), (0.67, 4.93)])
    D.region("rear", [(-0.70, 0.415), (0.70, 0.415), (0.62, 0.30), (-0.62, 0.30)], "PlasticBlack", 0.012, r=0.03, ring=0.003)
    D.trim("rear", [(-0.60, 0.325), (0.60, 0.325)], 0.010)
    D.exhaust(0.46, 0.345, 0.034, 1.7)
    D.region("rear", [(0.74, 0.485), (0.95, 0.495), (0.95, 0.468), (0.74, 0.458)], "ReflexRed", 0.003, r=0.006)
    D.doors()
    D.gap("side", K.rounded([(4.03, 0.90), (4.20, 0.905), (4.20, 0.76), (4.03, 0.755)], 0.03, 5), 0.004, closed=True)
    D.mirrors()
    D.wipers()
    D.fin()
    D.third_brake()


def spec_taxi():
    s = spec_limousine()
    s.update(klass="Taxi (obere Mittelklasse, Stufenheck)", paint="#E1CC9F", taxi=True, wheel="multi", pano=None, cabin="taxi")
    return s


def spec_kombi():
    L = 4.94
    return dict(
        klass="Großer Kombi nordischer Art", L=L, W=1.88, H=1.48, wb=2.94, fo=0.90, track=1.63,
        rw=0.345, tw=0.235, rim_r=0.255, gc=0.17, Rn=0.52, nn=3.1, Rt=0.36, nt=4.4,
        nose_lean=((0.0, 0.080), (0.16, 0.020), (0.36, 0.0), (0.62, 0.002), (0.86, 0.012), (1.0, 0.030)),
        tail_lean=((0.0, 0.10), (0.18, 0.030), (0.40, 0.0), (0.62, 0.010), (0.86, 0.030), (1.0, 0.045)),
        wheel="ystar", paint="#3B5169",
        belt=[(0, 0.78), (0.2, 0.84), (0.8, 0.925), (1.62, 0.995), (2.9, 0.995), (4.5, 1.02), (L, 1.0)],
        roof=[(2.30, 1.42), (2.90, 1.48), (4.00, 1.455), (4.50, 1.40)],
        low=[(0, 0.22), (0.45, 0.185), (1.3, 0.175), (3.4, 0.175), (4.3, 0.23), (L, 0.32)],
        taper=[(0, 0.95), (0.90, 0.99), (2.4, 1.0), (3.84, 0.995), (L, 0.95)],
        tumble=[(1.62, 0.11), (2.9, 0.14), (4.5, 0.17)],
        crown=[(0, 0.0), (0.25, 0.03), (1.62, 0.045), (4.8, 0.02), (L, 0.0)],
        d_cowl=1.62, d_head=2.30, d_rend=4.48, d_bl=4.80, rw_pow=1.15, rw_bow=0.05,
        sw=[(1.84, 2.82), (2.90, 3.76), (3.83, 4.46)], door_end=3.80, dlo_tilt=0.10,
        crease=[dict(f=fline([(0.6, 0.835), (1.6, 0.868), (3.0, 0.880), (4.9, 0.915)]), t=0.0075, h=0.050, d0=0.95, d1=4.75, fade=0.5),
                dict(f=fline([(1.3, 0.33), (2.5, 0.345), (3.6, 0.38)]), t=0.011, h=0.060, d0=1.30, d1=3.50, fade=0.30)],
        bump_f=[dict(z=0.47, t=0.012, h=0.016, rise=0.02)], bump_r=[dict(z=0.563, t=0.020, h=0.012, rise=0.024)],
        d_seat=2.66, d_rseat=3.56, chrome_trim=True, rails=True, rear_tint="WindowDark", cabin="kombi", design=design_kombi,
    )


def design_kombi(D):
    # Front: aufrechter Grill mit senkrechten Stäben, kantige Scheinwerfer mit waagerechter Lichtklinge
    ht = [(0.50, 0.760), (0.80, 0.770), (1.02, 0.800)]
    hb = [(0.50, 0.668), (0.80, 0.664), (1.00, 0.708)]
    D.lamp("front", ht, hb, [
        ("bar", "DaylightEmit", 0.03, 0.97, 0.44, 0.56, 0.006), ("bar", "DaylightEmit", 0.62, 0.68, 0.14, 0.88, 0.008),
        ("proj", 0.24, 0.24, 0.015), ("proj", 0.44, 0.24, 0.015), ("proj", 0.24, 0.79, 0.015), ("proj", 0.44, 0.79, 0.015),
        ("bar", "IndicatorEmit", 0.74, 0.95, 0.68, 0.84, 0.020)], r=0.008)
    gt = [(-0.42, 0.752), (0.42, 0.752)]
    gb = [(-0.37, 0.490), (0.37, 0.490)]
    D.grille(gt, gb, vbars=15, bar="Satin", frame="Chrome", w=0.009, r=0.018, fw=0.013)
    D.grille([(-0.56, 0.400), (0.56, 0.400)], [(-0.50, 0.255), (0.50, 0.255)], bars=3, r=0.02, w=0.010)
    D.grille([(0.68, 0.455), (0.95, 0.480)], [(0.70, 0.290), (0.91, 0.325)], bars=2, r=0.022, w=0.010, depth=0.06)
    D.trim("front", [(0.70, 0.278), (0.92, 0.312)], 0.010)
    D.plate("front", 0.33)
    D.hood(0.038)
    D.gap("side", [(0.32, 0.655), (0.42, 0.60), (0.50, 0.49)])
    # Heck: senkrechte Leuchten in der D-Säule, unten nach innen abgewinkelt
    tt = [(0.62, 0.965), (0.84, 0.972), (1.09, 0.972)]
    tb = [(0.60, 0.795), (0.84, 0.790), (1.06, 0.800)]
    D.lamp("rear", tt, tb, [
        ("bar", "TaillightEmit", 0.40, 0.94, 0.06, 0.16, 0.008), ("bar", "TaillightEmit", 0.40, 0.50, 0.16, 0.94, 0.010),
        ("bar", "BrakeLightEmit", 0.56, 0.93, 0.26, 0.48, 0.016), ("bar", "IndicatorEmit", 0.56, 0.93, 0.56, 0.70, 0.018),
        ("bar", "ReverseEmit", 0.06, 0.34, 0.62, 0.86, 0.018), ("bar", "TaillightEmit", 0.05, 0.36, 0.20, 0.36, 0.010)],
        lens="LensRed", depth=0.036, r=0.014)
    D.trim("rear", [(-0.56, 0.828), (0.56, 0.828)], 0.016)
    D.region("rear", [(-0.31, 0.800), (0.31, 0.800), (0.29, 0.655), (-0.29, 0.655)], "CarPaint", 0.013, r=0.02, ring=0.003)
    D.plate("rear", 0.725)
    D.gap("rear", [(0.0, 0.590), (0.50, 0.592), (0.80, 0.604), (1.12, 0.615)])
    D.gap("rear", [(0.60, 0.985), (0.592, 0.90), (0.585, 0.78), (0.60, 0.68), (0.62, 0.594)], smooth=False)
    D.region("rear", [(-0.72, 0.445), (0.72, 0.445), (0.64, 0.325), (-0.64, 0.325)], "PlasticBlack", 0.012, r=0.03, ring=0.003)
    D.exhaust(0.47, 0.375, 0.030, 1.8)
    D.region("rear", [(0.76, 0.515), (0.98, 0.525), (0.98, 0.498), (0.76, 0.488)], "ReflexRed", 0.003, r=0.006)
    D.doors()
    D.gap("side", K.rounded([(4.02, 0.905), (4.19, 0.91), (4.19, 0.765), (4.02, 0.76)], 0.03, 5), 0.004, closed=True)
    D.mirrors()
    D.wipers()
    D.rails()
    D.fin()
    D.third_brake()


def spec_suv_kompakt():
    L = 4.50
    return dict(
        klass="Kompakt-SUV", L=L, W=1.84, H=1.65, wb=2.68, fo=0.91, track=1.59,
        rw=0.355, tw=0.235, rim_r=0.25, gc=0.21, arch_gap=0.065, flare=0.022, clad=0.105,
        Rn=0.50, nn=3.0, Rt=0.36, nt=4.2,
        tail_lean=((0.0, 0.11), (0.18, 0.035), (0.40, 0.0), (0.62, 0.014), (0.86, 0.040), (1.0, 0.055)),
        wheel="five_dark", paint="#8E9499",
        belt=[(0, 0.90), (0.2, 0.96), (0.8, 1.04), (1.50, 1.11), (2.6, 1.105), (3.9, 1.15), (L, 1.11)],
        roof=[(2.10, 1.585), (2.60, 1.65), (3.50, 1.63), (4.02, 1.57)],
        low=[(0, 0.28), (0.45, 0.235), (1.3, 0.22), (3.0, 0.22), (3.9, 0.27), (L, 0.38)],
        taper=[(0, 0.95), (0.91, 0.99), (2.2, 1.0), (3.59, 0.995), (L, 0.95)],
        tumble=[(1.46, 0.10), (2.6, 0.13), (4.3, 0.16)],
        crown=[(0, 0.0), (0.25, 0.03), (1.46, 0.05), (4.36, 0.02), (L, 0.0)],
        d_cowl=1.46, d_head=2.08, d_rend=4.02, d_bl=4.36, rw_pow=1.15, rw_bow=0.05,
        sw=[(1.66, 2.60), (2.68, 3.46), (3.52, 3.99)], door_end=3.50, dlo_tilt=0.12,
        crease=[dict(f=fline([(0.6, 0.945), (1.5, 0.985), (2.8, 1.0), (4.5, 1.035)]), t=0.009, h=0.055, d0=0.90, d1=4.35, fade=0.5),
                dict(f=fline([(1.3, 0.48), (2.4, 0.50), (3.4, 0.56)]), t=0.014, h=0.070, d0=1.35, d1=3.35, fade=0.35)],
        bump_f=[dict(z=0.55, t=0.014, h=0.018, rise=0.03)], bump_r=[dict(z=0.668, t=0.024, h=0.014, rise=0.024)],
        d_seat=2.42, d_rseat=3.26, seat_lift=0.12, rails=True, rear_tint="WindowDark", cabin="suv_klein", design=design_suv_kompakt,
    )


def design_suv_kompakt(D):
    ht = [(0.46, 0.880), (0.80, 0.890), (1.02, 0.915)]
    hb = [(0.49, 0.796), (0.80, 0.790), (1.00, 0.832)]
    D.lamp("front", ht, hb, [
        ("bar", "DaylightEmit", 0.03, 0.97, 0.07, 0.20, 0.008), ("bar", "DaylightEmit", 0.03, 0.09, 0.20, 0.90, 0.010),
        ("proj", 0.25, 0.60, 0.020), ("proj", 0.47, 0.60, 0.020), ("bar", "IndicatorEmit", 0.66, 0.94, 0.52, 0.70, 0.020)])
    D.region("front", [(-0.455, 0.876), (0.455, 0.876), (0.482, 0.800), (-0.482, 0.800)], "BlackGloss", 0.004, r=0.006, ring=0.003)
    D.trim("front", [(-0.45, 0.858), (0.45, 0.858)], 0.010, "Satin")
    gt = [(-0.53, 0.690), (-0.46, 0.778), (0.46, 0.778), (0.53, 0.690)]
    gb = [(-0.53, 0.690), (-0.43, 0.552), (0.43, 0.552), (0.53, 0.690)]
    D.grille(gt, gb, bars=4, bar="BlackGloss", frame="Satin", w=0.014)
    D.grille([(-0.58, 0.505), (0.58, 0.505)], [(-0.52, 0.395), (0.52, 0.395)], bars=2, r=0.02, w=0.010)
    D.region("front", [(-0.44, 0.380), (0.44, 0.380), (0.36, 0.300), (-0.36, 0.300)], "Satin", -0.003, r=0.02, ring=0.003)
    D.grille([(0.69, 0.600), (0.94, 0.625)], [(0.71, 0.455), (0.91, 0.485)], bars=2, r=0.022, w=0.012, depth=0.05)
    D.plate("front", 0.45)
    D.hood(0.040)
    D.gap("side", [(0.30, 0.785), (0.42, 0.70), (0.50, 0.60)])
    tt = [(0.34, 1.045), (0.75, 1.056), (1.06, 1.050)]
    tb = [(0.34, 0.968), (0.75, 0.942), (1.03, 0.965)]
    D.lamp("rear", tt, tb, [
        ("bar", "TaillightEmit", 0.03, 0.97, 0.10, 0.26, 0.008), ("bar", "TaillightEmit", 0.88, 0.96, 0.26, 0.90, 0.010),
        ("bar", "BrakeLightEmit", 0.06, 0.82, 0.38, 0.60, 0.014), ("bar", "IndicatorEmit", 0.42, 0.82, 0.70, 0.86, 0.016),
        ("bar", "ReverseEmit", 0.06, 0.36, 0.70, 0.86, 0.016)], lens="LensRed", depth=0.035)
    D.region("rear", [(-0.335, 1.043), (0.335, 1.043), (0.335, 0.970), (-0.335, 0.970)], "BlackGloss", 0.003, r=0.004, ring=0.003)
    D.trim("rear", [(-0.33, 1.022), (0.33, 1.022)], 0.012, "TaillightEmit", smooth=False)
    D.region("rear", [(-0.31, 0.895), (0.31, 0.895), (0.29, 0.750), (-0.29, 0.750)], "CarPaint", 0.013, r=0.02, ring=0.003)
    D.plate("rear", 0.82)
    D.gap("rear", [(0.0, 0.700), (0.50, 0.702), (0.80, 0.712), (1.10, 0.725)])
    D.gap("rear", [(0.74, 1.075), (0.735, 0.95), (0.72, 0.84), (0.70, 0.706)], smooth=False)
    D.region("rear", [(-0.98, 0.560), (0.98, 0.560), (0.94, 0.400), (-0.94, 0.400)], "PlasticBlack", 0.004, r=0.03, ring=0.003)
    D.region("rear", [(-0.44, 0.478), (0.44, 0.478), (0.38, 0.405), (-0.38, 0.405)], "Satin", -0.002, r=0.02)
    D.region("rear", [(0.72, 0.622), (0.96, 0.632), (0.96, 0.602), (0.72, 0.592)], "ReflexRed", 0.003, r=0.006)
    D.doors()
    D.gap("side", K.rounded([(3.70, 1.035), (3.87, 1.045), (3.87, 0.905), (3.70, 0.895)], 0.03, 5), 0.004, closed=True)
    D.mirrors()
    D.wipers()
    D.rails()
    D.fin("BlackGloss")
    D.third_brake()


def spec_suv_gross():
    L = 4.95
    return dict(
        klass="Großer SUV", L=L, W=1.95, H=1.76, wb=2.98, fo=0.90, track=1.68,
        rw=0.385, tw=0.27, rim_r=0.28, gc=0.22, arch_gap=0.065, flare=0.022, clad=0.085,
        Rn=0.50, nn=3.4, Rt=0.36, nt=4.5,
        nose_lean=((0.0, 0.080), (0.16, 0.022), (0.36, 0.0), (0.62, 0.002), (0.86, 0.010), (1.0, 0.028)),
        tail_lean=((0.0, 0.11), (0.18, 0.035), (0.40, 0.0), (0.62, 0.012), (0.86, 0.035), (1.0, 0.050)),
        wheel="multi", paint="#2E3D3A",
        belt=[(0, 0.98), (0.2, 1.04), (0.9, 1.12), (1.60, 1.18), (2.8, 1.175), (4.3, 1.20), (L, 1.16)],
        roof=[(2.22, 1.69), (2.80, 1.76), (3.90, 1.745), (4.50, 1.69)],
        low=[(0, 0.30), (0.45, 0.25), (1.3, 0.23), (3.3, 0.23), (4.3, 0.29), (L, 0.40)],
        taper=[(0, 0.955), (0.90, 0.99), (2.4, 1.0), (3.88, 0.995), (L, 0.955)],
        tumble=[(1.56, 0.11), (2.8, 0.14), (4.6, 0.17)],
        crown=[(0, 0.0), (0.25, 0.03), (1.56, 0.05), (4.82, 0.02), (L, 0.0)],
        d_cowl=1.56, d_head=2.20, d_rend=4.50, d_bl=4.82, rw_pow=1.15, rw_bow=0.05,
        sw=[(1.76, 2.72), (2.80, 3.67), (3.74, 4.47)], door_end=3.72, dlo_tilt=0.10,
        crease=[dict(f=fline([(0.6, 1.02), (1.6, 1.055), (3.0, 1.065), (4.9, 1.085)]), t=0.009, h=0.060, d0=0.95, d1=4.75, fade=0.5),
                dict(f=fline([(1.3, 0.47), (2.5, 0.48), (3.7, 0.52)]), t=0.013, h=0.070, d0=1.40, d1=3.65, fade=0.35)],
        bump_f=[dict(z=0.61, t=0.014, h=0.018, rise=0.02)], bump_r=[dict(z=0.708, t=0.024, h=0.014, rise=0.024)],
        d_seat=2.56, d_rseat=3.46, seat_lift=0.20, rails=True, chrome_trim=True, pano=(2.40, 3.90), rear_tint="WindowDark",
        cabin="suv_gross", design=design_suv_gross,
    )


def design_suv_gross(D):
    ht = [(0.52, 0.960), (0.82, 0.970), (1.02, 0.995)]
    hb = [(0.54, 0.850), (0.82, 0.844), (1.00, 0.890)]
    D.lamp("front", ht, hb, [
        ("bar", "DaylightEmit", 0.03, 0.97, 0.05, 0.15, 0.008), ("bar", "DaylightEmit", 0.03, 0.08, 0.15, 0.92, 0.010),
        ("bar", "DaylightEmit", 0.62, 0.67, 0.15, 0.92, 0.010),
        ("proj", 0.23, 0.54, 0.025), ("proj", 0.46, 0.54, 0.025), ("bar", "IndicatorEmit", 0.72, 0.95, 0.62, 0.78, 0.020)])
    D.grille([(-0.46, 0.950), (0.46, 0.950)], [(-0.41, 0.655), (0.41, 0.655)], bars=5, bar="Satin", frame="Chrome", w=0.016, r=0.03, fw=0.016)
    D.grille([(-0.62, 0.560), (0.62, 0.560)], [(-0.55, 0.425), (0.55, 0.425)], bars=2, r=0.02, w=0.012)
    D.region("front", [(-0.50, 0.408), (0.50, 0.408), (0.42, 0.320), (-0.42, 0.320)], "Satin", -0.003, r=0.02, ring=0.003)
    D.grille([(0.70, 0.680), (0.97, 0.705)], [(0.72, 0.500), (0.93, 0.535)], bars=3, r=0.022, w=0.012, depth=0.05)
    D.plate("front", 0.60)
    D.hood(0.040)
    D.gap("side", [(0.32, 0.845), (0.42, 0.77), (0.50, 0.66)])
    tt = [(0.40, 1.090), (0.78, 1.100), (1.08, 1.098)]
    tb = [(0.40, 0.985), (0.78, 0.960), (1.05, 0.980)]
    D.lamp("rear", tt, tb, [
        ("bar", "TaillightEmit", 0.03, 0.97, 0.08, 0.20, 0.008), ("bar", "TaillightEmit", 0.03, 0.97, 0.80, 0.92, 0.008),
        ("bar", "BrakeLightEmit", 0.06, 0.94, 0.30, 0.48, 0.014), ("bar", "IndicatorEmit", 0.42, 0.94, 0.56, 0.70, 0.016),
        ("bar", "ReverseEmit", 0.06, 0.36, 0.56, 0.70, 0.016)], lens="LensRed", depth=0.036)
    D.trim("rear", [(-0.39, 1.035), (0.39, 1.035)], 0.022, "Chrome")
    D.region("rear", [(-0.31, 0.965), (0.31, 0.965), (0.29, 0.810), (-0.29, 0.810)], "CarPaint", 0.013, r=0.02, ring=0.003)
    D.plate("rear", 0.885)
    D.gap("rear", [(0.0, 0.742), (0.50, 0.744), (0.80, 0.752), (1.10, 0.765)])
    D.gap("rear", [(0.76, 1.130), (0.755, 1.0), (0.74, 0.88), (0.72, 0.748)], smooth=False)
    D.region("rear", [(-0.98, 0.585), (0.98, 0.585), (0.94, 0.420), (-0.94, 0.420)], "PlasticBlack", 0.004, r=0.03, ring=0.003)
    D.trim("rear", [(-0.66, 0.510), (0.66, 0.510)], 0.016, "Satin")
    D.exhaust(0.52, 0.455, 0.032, 1.9)
    D.region("rear", [(0.74, 0.655), (0.97, 0.665), (0.97, 0.635), (0.74, 0.625)], "ReflexRed", 0.003, r=0.006)
    D.doors()
    D.gap("side", K.rounded([(4.10, 1.080), (4.28, 1.085), (4.28, 0.935), (4.10, 0.930)], 0.03, 5), 0.004, closed=True)
    D.mirrors(scale=1.08)
    D.wipers()
    D.rails()
    D.fin("BlackGloss")
    D.third_brake()


def spec_kompakt():
    L = 4.29
    return dict(
        klass="Kompaktklasse, Schrägheck", L=L, W=1.79, H=1.46, wb=2.63, fo=0.86, track=1.54,
        rw=0.32, tw=0.215, rim_r=0.235, gc=0.165, Rn=0.52, nn=2.6, Rt=0.38, nt=3.8,
        tail_lean=((0.0, 0.10), (0.18, 0.030), (0.40, 0.0), (0.62, 0.012), (0.86, 0.036), (1.0, 0.052)),
        wheel="ystar", paint="#8C1C24",
        belt=[(0, 0.70), (0.2, 0.77), (0.75, 0.87), (1.42, 0.95), (2.5, 0.960), (3.8, 1.01), (L, 0.975)],
        roof=[(2.02, 1.395), (2.50, 1.46), (3.30, 1.44), (3.74, 1.385)],
        low=[(0, 0.21), (0.45, 0.175), (1.2, 0.17), (2.9, 0.17), (3.7, 0.22), (L, 0.31)],
        taper=[(0, 0.945), (0.86, 0.99), (2.1, 1.0), (3.49, 0.995), (L, 0.945)],
        tumble=[(1.40, 0.10), (2.5, 0.13), (4.1, 0.17)],
        crown=[(0, 0.0), (0.25, 0.035), (1.40, 0.05), (4.1, 0.02), (L, 0.0)],
        d_cowl=1.40, d_head=2.02, d_rend=3.74, d_bl=4.10, rw_pow=1.2,
        sw=[(1.62, 2.50), (2.58, 3.32), (3.38, 3.68)], door_end=3.35, dlo_tilt=0.13,
        crease=[dict(f=fline([(0.6, 0.765), (1.4, 0.815), (2.7, 0.835), (4.2, 0.880)]), t=0.009, h=0.050, d0=0.85, d1=4.10, fade=0.5),
                dict(f=fline([(1.2, 0.30), (2.3, 0.325), (3.2, 0.39)]), t=0.011, h=0.060, d0=1.25, d1=3.15, fade=0.30)],
        bump_f=[dict(z=0.545, t=0.012, h=0.018, rise=0.03)], bump_r=[dict(z=0.538, t=0.022, h=0.012, rise=0.024)],
        d_seat=2.36, d_rseat=3.16, cabin="kompakt", design=design_kompakt,
    )


def design_kompakt(D):
    ht = [(0.40, 0.655), (0.70, 0.682), (1.01, 0.735)]
    hb = [(0.44, 0.590), (0.72, 0.578), (0.99, 0.640)]
    D.lamp("front", ht, hb, [
        ("bar", "DaylightEmit", 0.03, 0.97, 0.76, 0.92, 0.010), ("bar", "DaylightEmit", 0.88, 0.95, 0.16, 0.76, 0.012),
        ("proj", 0.28, 0.38, 0.018), ("proj", 0.50, 0.38, 0.020), ("bar", "IndicatorEmit", 0.62, 0.86, 0.10, 0.26, 0.018)])
    D.grille([(-0.40, 0.640), (0.40, 0.640)], [(-0.43, 0.592), (0.43, 0.592)], bars=1, bar="Chrome", w=0.010, r=0.010, depth=0.03)
    D.grille([(-0.60, 0.470), (0.60, 0.470)], [(-0.50, 0.255), (0.50, 0.255)], bars=5, r=0.035, w=0.011)
    D.grille([(0.72, 0.460), (0.96, 0.490)], [(0.71, 0.285), (0.90, 0.315)], bars=2, r=0.022, w=0.010, depth=0.055)
    D.plate("front", 0.415)
    D.hood(0.042)
    D.gap("side", [(0.28, 0.610), (0.38, 0.55), (0.46, 0.46)])
    tt = [(0.40, 0.900), (0.74, 0.915), (1.06, 0.915)]
    tb = [(0.42, 0.818), (0.74, 0.780), (1.03, 0.815)]
    D.lamp("rear", tt, tb, [
        ("bar", "TaillightEmit", 0.03, 0.97, 0.08, 0.22, 0.008), ("bar", "TaillightEmit", 0.03, 0.10, 0.22, 0.90, 0.010),
        ("bar", "BrakeLightEmit", 0.46, 0.94, 0.34, 0.56, 0.014), ("bar", "IndicatorEmit", 0.46, 0.92, 0.66, 0.82, 0.016),
        ("bar", "ReverseEmit", 0.16, 0.38, 0.42, 0.74, 0.016)], lens="LensRed", depth=0.035)
    D.region("rear", [(-0.31, 0.752), (0.31, 0.752), (0.29, 0.608), (-0.29, 0.608)], "CarPaint", 0.013, r=0.02, ring=0.003)
    D.plate("rear", 0.680)
    D.gap("rear", [(0.0, 0.565), (0.50, 0.567), (0.80, 0.580), (1.10, 0.595)])
    D.gap("rear", [(0.70, 0.965), (0.695, 0.86), (0.68, 0.74), (0.66, 0.570)], smooth=False)
    D.region("rear", [(-0.66, 0.410), (0.66, 0.410), (0.56, 0.300), (-0.56, 0.300)], "PlasticBlack", 0.012, r=0.03, ring=0.003)
    D.exhaust(-0.0 + 0.44, 0.335, 0.028)
    D.region("rear", [(0.74, 0.475), (0.94, 0.485), (0.94, 0.458), (0.74, 0.448)], "ReflexRed", 0.003, r=0.006)
    D.doors()
    D.gap("side", K.rounded([(3.56, 0.875), (3.72, 0.885), (3.72, 0.750), (3.56, 0.740)], 0.03, 5), 0.004, closed=True)
    D.mirrors(scale=0.96)
    D.wipers()
    D.fin()
    D.third_brake()


def spec_kleinwagen():
    L = 4.05
    return dict(
        klass="Kleinwagen, Schrägheck", L=L, W=1.75, H=1.45, wb=2.55, fo=0.82, track=1.50,
        rw=0.305, tw=0.195, rim_r=0.22, gc=0.16, Rn=0.48, nn=2.5, Rt=0.36, nt=3.6,
        tail_lean=((0.0, 0.10), (0.18, 0.030), (0.40, 0.0), (0.62, 0.012), (0.86, 0.036), (1.0, 0.052)),
        wheel="five", paint="#2D7D8A",
        belt=[(0, 0.70), (0.2, 0.77), (0.7, 0.87), (1.32, 0.95), (2.4, 0.965), (3.6, 1.03), (L, 0.99)],
        roof=[(1.92, 1.39), (2.40, 1.45), (3.10, 1.435), (3.54, 1.385)],
        low=[(0, 0.21), (0.45, 0.172), (1.2, 0.167), (2.8, 0.167), (3.5, 0.22), (L, 0.31)],
        taper=[(0, 0.945), (0.82, 0.99), (2.0, 1.0), (3.37, 0.995), (L, 0.945)],
        tumble=[(1.30, 0.10), (2.4, 0.13), (3.9, 0.17)],
        crown=[(0, 0.0), (0.25, 0.035), (1.30, 0.05), (3.9, 0.02), (L, 0.0)],
        d_cowl=1.30, d_head=1.92, d_rend=3.54, d_bl=3.88, rw_pow=1.2,
        sw=[(1.52, 2.38), (2.46, 3.30)], door_end=3.20, dlo_tilt=0.16,
        crease=[dict(f=fline([(0.6, 0.780), (1.3, 0.830), (2.5, 0.850), (3.9, 0.905)]), t=0.009, h=0.050, d0=0.80, d1=3.85, fade=0.45),
                dict(f=fline([(1.1, 0.30), (2.2, 0.330), (3.0, 0.40)]), t=0.012, h=0.060, d0=1.20, d1=3.00, fade=0.30)],
        bump_f=[dict(z=0.540, t=0.012, h=0.018, rise=0.03)], bump_r=[dict(z=0.548, t=0.022, h=0.012, rise=0.024)],
        d_seat=2.24, d_rseat=3.02, roof_black=True, cabin="klein", design=design_kleinwagen,
    )


def design_kleinwagen(D):
    ht = [(0.46, 0.690), (0.72, 0.725), (0.99, 0.745)]
    hb = [(0.47, 0.605), (0.72, 0.590), (0.97, 0.645)]
    D.lamp("front", ht, hb, [
        ("bar", "DaylightEmit", 0.04, 0.96, 0.05, 0.17, 0.008), ("bar", "DaylightEmit", 0.60, 0.66, 0.17, 0.90, 0.010),
        ("proj", 0.33, 0.55, 0.026), ("bar", "IndicatorEmit", 0.72, 0.95, 0.52, 0.70, 0.018)], r=0.020)
    D.grille([(-0.44, 0.660), (0.44, 0.660)], [(-0.45, 0.602), (0.45, 0.602)], bars=1, bar="BlackGloss", w=0.012, r=0.012, depth=0.03)
    D.grille([(-0.54, 0.490), (0.54, 0.490)], [(-0.46, 0.260), (0.46, 0.260)], bars=4, r=0.045, w=0.012, frame="BlackGloss")
    D.grille([(0.70, 0.480), (0.92, 0.500)], [(0.69, 0.325), (0.87, 0.345)], bars=1, r=0.028, w=0.012, depth=0.05)
    D.plate("front", 0.425)
    D.hood(0.042)
    D.gap("side", [(0.27, 0.620), (0.36, 0.56), (0.44, 0.47)])
    tt = [(0.56, 0.925), (0.80, 0.935), (1.05, 0.930)]
    tb = [(0.58, 0.805), (0.80, 0.770), (1.02, 0.805)]
    D.lamp("rear", tt, tb, [
        ("bar", "TaillightEmit", 0.05, 0.95, 0.07, 0.19, 0.008), ("bar", "TaillightEmit", 0.05, 0.14, 0.19, 0.90, 0.010),
        ("bar", "TaillightEmit", 0.86, 0.95, 0.19, 0.90, 0.010), ("bar", "BrakeLightEmit", 0.22, 0.78, 0.30, 0.50, 0.014),
        ("bar", "IndicatorEmit", 0.22, 0.78, 0.58, 0.70, 0.016), ("bar", "ReverseEmit", 0.22, 0.78, 0.78, 0.88, 0.016)],
        lens="LensRed", depth=0.035, r=0.020)
    D.region("rear", [(-0.31, 0.772), (0.31, 0.772), (0.29, 0.625), (-0.29, 0.625)], "CarPaint", 0.013, r=0.02, ring=0.003)
    D.plate("rear", 0.700)
    D.gap("rear", [(0.0, 0.575), (0.50, 0.577), (0.80, 0.590), (1.08, 0.605)])
    D.gap("rear", [(0.54, 0.985), (0.535, 0.88), (0.54, 0.76), (0.58, 0.580)], smooth=False)
    D.region("rear", [(-0.62, 0.415), (0.62, 0.415), (0.54, 0.300), (-0.54, 0.300)], "PlasticBlack", 0.012, r=0.035, ring=0.003)
    D.region("rear", [(0.72, 0.480), (0.91, 0.490), (0.91, 0.463), (0.72, 0.453)], "ReflexRed", 0.003, r=0.006)
    D.doors()
    D.gap("side", K.rounded([(3.40, 0.890), (3.55, 0.900), (3.55, 0.770), (3.40, 0.760)], 0.03, 5), 0.004, closed=True)
    D.mirrors("BlackGloss", scale=0.95)
    D.wipers()
    D.fin("BlackGloss")
    D.third_brake()


def spec_elektro():
    L = 4.72
    return dict(
        klass="Elektro-Limousine, Fließheck", L=L, W=1.85, H=1.44, wb=2.88, fo=0.84, track=1.60,
        rw=0.335, tw=0.235, rim_r=0.25, gc=0.15, Rn=0.66, nn=2.3, Rt=0.42, nt=3.6,
        nose_lean=((0.0, 0.080), (0.16, 0.020), (0.36, 0.0), (0.62, 0.010), (0.86, 0.040), (1.0, 0.075)),
        wheel="aero", paint="#1E3759",
        belt=[(0, 0.66), (0.2, 0.73), (0.7, 0.84), (1.30, 0.93), (2.6, 0.955), (4.2, 1.03), (4.6, 1.035), (L, 1.0)],
        roof=[(2.15, 1.385), (2.65, 1.44), (3.20, 1.42), (3.55, 1.375)],
        low=[(0, 0.20), (0.45, 0.162), (1.2, 0.157), (3.3, 0.157), (4.2, 0.21), (L, 0.29)],
        taper=[(0, 0.93), (0.84, 0.985), (2.3, 1.0), (3.72, 0.995), (L, 0.93)],
        tumble=[(1.30, 0.10), (2.6, 0.14), (4.4, 0.21)],
        crown=[(0, 0.0), (0.25, 0.04), (1.30, 0.055), (4.40, 0.03), (L, 0.0)],
        d_cowl=1.30, d_head=2.15, d_rend=3.55, d_bl=4.40, ws_pow=1.3, rw_pow=1.5,
        sw=[(1.60, 2.62), (2.70, 3.52), (3.57, 3.98)], door_end=3.56, dlo_tilt=0.16,
        crease=[dict(f=fline([(0.6, 0.745), (1.5, 0.815), (2.8, 0.850), (4.6, 0.915)]), t=0.007, h=0.060, d0=0.90, d1=4.55, fade=0.6),
                dict(f=fline([(1.2, 0.28), (2.4, 0.310), (3.5, 0.37)]), t=0.012, h=0.060, d0=1.25, d1=3.40, fade=0.35)],
        bump_r=[dict(z=0.553, t=0.020, h=0.012, rise=0.024)], tbx=0.045, tbz=0.040,
        d_seat=2.50, d_rseat=3.40, pano=(2.28, 3.48), handle_z=0.120, cabin="elektro", design=design_elektro,
    )


def design_elektro(D):
    ht = [(0.52, 0.640), (0.78, 0.662), (1.03, 0.702)]
    hb = [(0.56, 0.570), (0.80, 0.572), (1.01, 0.628)]
    D.lamp("front", ht, hb, [
        ("bar", "DaylightEmit", 0.03, 0.97, 0.05, 0.19, 0.008), ("proj", 0.22, 0.60, 0.016), ("proj", 0.40, 0.60, 0.016),
        ("proj", 0.58, 0.60, 0.016), ("bar", "IndicatorEmit", 0.72, 0.94, 0.56, 0.74, 0.018)], r=0.008)
    D.trim("front", [(-0.52, 0.628), (0.0, 0.622), (0.52, 0.628)], 0.014, "DaylightEmit")
    D.grille([(-0.58, 0.330), (0.58, 0.330)], [(-0.50, 0.225), (0.50, 0.225)], bars=2, r=0.02, w=0.010)
    D.grille([(0.76, 0.455), (0.87, 0.470)], [(0.74, 0.265), (0.84, 0.285)], bars=0, r=0.022, depth=0.055)
    D.plate("front", 0.420)
    D.hood(0.050)
    D.gap("side", [(0.34, 0.600), (0.44, 0.54), (0.52, 0.44)])
    # Heck: durchgehendes Leuchtenband
    tt = [(0.0, 0.915), (0.60, 0.920), (1.08, 0.918)]
    tb = [(0.0, 0.862), (0.60, 0.858), (1.05, 0.832)]
    D.lamp("rear", tt, tb, [
        ("bar", "TaillightEmit", 0.0, 0.98, 0.16, 0.40, 0.008), ("bar", "BrakeLightEmit", 0.60, 0.97, 0.52, 0.72, 0.014),
        ("bar", "IndicatorEmit", 0.70, 0.96, 0.78, 0.90, 0.016), ("bar", "ReverseEmit", 0.44, 0.56, 0.56, 0.84, 0.016)],
        lens="LensRed", depth=0.034, r=0.004)
    D.region("rear", [(-0.31, 0.762), (0.31, 0.762), (0.29, 0.620), (-0.29, 0.620)], "CarPaint", 0.013, r=0.02, ring=0.003)
    D.plate("rear", 0.690)
    D.gap("rear", [(0.0, 0.580), (0.50, 0.582), (0.80, 0.595), (1.10, 0.610)])
    D.gap("rear", [(0.68, 0.835), (0.66, 0.72), (0.64, 0.585)], smooth=False)
    D.region("rear", [(-0.74, 0.440), (0.74, 0.440), (0.62, 0.290), (-0.62, 0.290)], "PlasticBlack", 0.012, r=0.035, ring=0.003)
    D.region("rear", [(0.80, 0.500), (0.95, 0.508), (0.95, 0.484), (0.80, 0.476)], "ReflexRed", 0.003, r=0.006)
    D.doors("BlackGloss", flush=True)
    D.mirrors("BlackGloss", scale=0.94)
    D.wipers()
    D.fin("BlackGloss")
    D.third_brake()


def spec_transporter():
    L = 5.14
    return dict(
        klass="Transporter, Kastenwagen", L=L, W=1.93, H=1.97, wb=3.20, fo=0.95, track=1.66,
        rw=0.345, tw=0.215, rim_r=0.215, gc=0.24, arch_gap=0.07, flare=0.016, clad=0.075,
        Rn=0.40, nn=3.4, Rt=0.22, nt=5.0, rc=0.035, rail_drop=0.17,
        nose_lean=((0.0, 0.070), (0.16, 0.018), (0.36, 0.0), (0.62, 0.020), (0.86, 0.070), (1.0, 0.115)),
        tail_lean=((0.0, 0.05), (0.18, 0.012), (0.40, 0.0), (0.62, 0.002), (0.86, 0.006), (1.0, 0.010)),
        wheel="steel", paint="#D9DBDC",
        belt=[(0, 0.98), (0.15, 1.05), (0.55, 1.13), (1.0, 1.20), (2.0, 1.20), (4.8, 1.20), (L, 1.185)],
        roof=[(1.74, 1.90), (2.30, 1.97), (4.60, 1.97), (5.00, 1.955)],
        low=[(0, 0.31), (0.4, 0.27), (1.4, 0.25), (3.8, 0.25), (4.6, 0.28), (L, 0.36)],
        taper=[(0, 0.955), (0.95, 0.99), (2.0, 1.0), (4.6, 1.0), (L, 0.975)],
        tumble=[(0.95, 0.075), (2.0, 0.085), (5.0, 0.085)],
        crown=[(0, 0.0), (0.2, 0.03), (0.95, 0.045), (2.0, 0.0), (L, 0.0)],
        d_cowl=0.95, d_head=1.74, d_rend=L - 0.15, d_bl=L - 0.035, ws_pow=1.15, rw_pow=1.0, rw_bow=0.02,
        ws_bow=0.12, bx=0.03, bz=0.02, tbx=0.02, tbz=0.015, belt_in=0.02, rear_glass=False, sw=[(1.20, 1.98)], door_end=None,
        crease=[dict(f=fline([(1.0, 0.70), (2.5, 0.70), (4.9, 0.70)]), t=0.012, h=0.070, d0=1.50, d1=4.95, fade=0.25)],
        bump_f=[dict(z=0.76, t=0.022, h=0.016)], bump_r=[dict(z=0.505, t=0.030, h=0.012)],
        d_seat=1.80, seat_rows=1, seat_lift=0.34, cargo=True, d_bulk=2.16, dome=0.0, cabin="nutz", design=design_transporter,
    )


def design_transporter(D):
    s = D.s
    ht = [(0.54, 0.985), (0.80, 1.020), (1.00, 1.065)]
    hb = [(0.58, 0.832), (0.80, 0.822), (0.985, 0.875)]
    D.lamp("front", ht, hb, [
        ("bar", "DaylightEmit", 0.05, 0.95, 0.05, 0.14, 0.008), ("bowl", 0.10, 0.44, 0.22, 0.90), ("bowl", 0.42, 0.74, 0.22, 0.90),
        ("bar", "IndicatorEmit", 0.78, 0.94, 0.28, 0.74, 0.020)], housing="Satin", r=0.016)
    D.grille([(-0.52, 0.955), (0.52, 0.955)], [(-0.56, 0.838), (0.56, 0.838)], bars=2, bar="Satin", w=0.016, r=0.02)
    D.region("front", [(-1.20, 0.745), (1.20, 0.745), (1.20, 0.10), (-1.20, 0.10)], "PlasticBlack", 0.0)
    D.grille([(-0.56, 0.695), (0.56, 0.695)], [(-0.50, 0.470), (0.50, 0.470)], bars=4, bar="PlasticBlack", r=0.03, w=0.014)
    D.grille([(0.70, 0.620), (0.94, 0.640)], [(0.72, 0.480), (0.90, 0.500)], bars=0, r=0.03, depth=0.05)
    D.plate("front", 0.60)
    D.hood(0.045)
    # Heck: hohe senkrechte Leuchten auf dem Band, zwei Hecktüren
    ti = [(0.84, 1.165), (0.93, 1.165), (1.03, 1.165)]
    to = [(0.84, 0.760), (0.93, 0.760), (1.02, 0.760)]
    D.lamp("rear", ti, to, [
        ("bar", "TaillightEmit", 0.10, 0.90, 0.04, 0.24, 0.010), ("bar", "BrakeLightEmit", 0.10, 0.90, 0.29, 0.52, 0.014),
        ("bar", "IndicatorEmit", 0.10, 0.90, 0.57, 0.74, 0.014), ("bar", "ReverseEmit", 0.10, 0.90, 0.79, 0.95, 0.014)],
        lens="LensRed", depth=0.034, r=0.014)
    D.gap("rear", [(0.0, 1.185), (0.0, 0.525)], smooth=False)
    D.gap("rear", [(0.0, 0.525), (0.78, 0.527)], smooth=False)
    D.gap("rear", [(0.785, 1.185), (0.785, 0.527)], smooth=False)
    D.region("rear", [(-1.20, 0.500), (1.20, 0.500), (1.20, 0.10), (-1.20, 0.10)], "PlasticBlack", 0.0)
    D.plate("rear", 0.90)
    # obere Türhälften: Fugen laufen über die Gürtellinie weiter, getönte Fenster, Griffleiste mit Drehgriff
    cab = s.sheets["cab"]
    lt, lb = float(s.l_of_q(s.d_rend)) + 0.035, s.CL
    out = np.vstack([[[0.0, lt], [0.52, lt]], curve([(0.56, lt + 0.001), (0.64, lt + 0.018), (0.695, lt + 0.070), (0.718, lt + 0.150)], 10),
                     [[0.735, lerp(lt, lb, 0.6)], [0.752, lb - 0.002]]])
    wt, wb = lt + 0.085, lb - 0.115
    w = np.array([[0.075, wt], [0.605, wt], [0.650, wb], [0.075, wb]])
    if D.hi:
        # Hilfslinien dicht neben jeder Kante: ohne sie laufen die gekippten Kantennormalen als Beulen ins Blech
        out = resample(out, 0.042)
        cab.add(ribbon(out, 0.0055), "PlasticBlack", 0.009, "CarPaint")
        q = ribbon(out, 0.0111)
        cab.line(clip_half(q[: len(out)], 0, 0.0036, False))
        cab.line(clip_half(q[len(out):], 0, 0.0036, False))
        cab.add([[0.0, lt + 0.004], [0.0032, lt + 0.004], [0.0032, lb - 0.002], [0.0, lb - 0.002]], "PlasticBlack", 0.008, "CarPaint")
        n = int((lb - lt) / 0.04)
        cab.line(np.stack([np.full(n, 0.0062), np.linspace(lt + 0.010, lb - 0.004, n)], 1))
        fr = K.rounded(K.offset(w, 0.016), 0.06, 6)
        cab.add(resample(fr, 0.042, True), "PlasticBlack", 0.003, "CarPaint")
        g = resample(K.offset(fr, 0.0032), 0.042, True)
        cab.line(np.vstack([g, g[:1]]))
    else:
        cab.add(ribbon(resample(out, 0.16), 0.006), "PlasticBlack", 0.0)
    cab.add(K.rounded(w, 0.05, 6 if D.hi else 2), "WindowDark", 0.004 if D.hi else 0.0, "PlasticBlack")
    ring = []
    for i in range(17):
        x = -0.775 + 1.55 * i / 16
        p, n = s.at("rear", abs(x) / D.k, 1.170)
        o = np.array([x, p[1], 1.178])
        ring.append([o + [0, -y, z] for y, z in ((-0.012, -0.026), (0.009, -0.024), (0.013, -0.016), (0.013, 0.012), (0.007, 0.022), (-0.030, 0.026))])
    nd, mt, kd = K.resolve("PlasticBlack")
    D._tube(nd, mt, kd, ring, mirror=False)
    if D.hi:
        p, n = s.at("rear", 0.10 / D.k, 1.06)
        D.rbox("PlasticBlack", np.array([0.10, p[1] - 0.004, 1.06]), (0.055, 0.020, 0.150), r=0.35, n=(3, 16))
        D.rbox("PlasticBlack", np.array([0.10, p[1] - 0.026, 1.055]), (0.024, 0.018, 0.115), r=0.45, n=(3, 14))
    D.region("rear", [(0.62, 0.455), (0.84, 0.465), (0.84, 0.440), (0.62, 0.430)], "ReflexRed", 0.003, r=0.006)
    # Seite: Fahrertür um den Radlauf, Schiebetür mit Laufschiene
    zs = float(s.f_low(2.4)) + 0.09
    zb = lambda d: float(s.zb(s.a_of_d(d))) - 0.001
    dc, R = s.axles[0], s.Ra + 0.055
    pts = [(1.12, zb(1.12))]
    for ph in np.linspace(math.acos((1.12 - dc) / R), math.asin(max((zs - s.zca) / R, -0.9)), 9):
        pts.append((dc + R * math.cos(ph), s.zca + R * math.sin(ph)))
    D.gap("side", pts, smooth=False)
    dB, dS = 2.04, 3.28
    for d in (dB, dS):
        D.gap("side", [(d, zb(d)), (d, zs)], smooth=False)
    D.gap("side", [(pts[-1][0], zs), (dS, zs)], smooth=False)
    D.gap("glass", [(dB, 1.225), (dB, 1.80), (dS, 1.80), (dS, 1.225)], smooth=False)
    D.region("side", [(dS - 0.05, 1.105), (4.72, 1.105), (4.72, 1.065), (dS - 0.05, 1.065)], "PlasticBlack", 0.014, r=0.008)
    for d in (dB - 0.16, dB + 0.16):
        if D.hi:
            D.handle(d, 1.045, "PlasticBlack")
    D.region("side", [(1.52, 0.560), (3.62, 0.560), (3.62, 0.475), (1.52, 0.475)], "PlasticBlack", -0.010, r=0.012, ring=0.003)
    D.gap("side", K.rounded([(1.62, 0.90), (1.78, 0.90), (1.78, 0.76), (1.62, 0.76)], 0.03, 5), 0.004, closed=True)
    D.mirrors("PlasticBlack", scale=1.35)
    D.wipers()


SPECS = {
    "taxi_limousine": spec_taxi,
    "limousine_ober": spec_limousine,
    "kompakt_modern": spec_kompakt,
    "suv_kompakt": spec_suv_kompakt,
    "kleinwagen_modern": spec_kleinwagen,
    "kombi_nord": spec_kombi,
    "transporter_modern": spec_transporter,
    "suv_gross": spec_suv_gross,
    "elektro_limo": spec_elektro,
}


# --------------------------------------------------------------------------------------------------
# Bauen
# --------------------------------------------------------------------------------------------------
def taxi_sign(D):
    """Dachzeichen: weiches gelbes Gehäuse, Beschriftung als Fläche mit eigener Lampenart (Shader zeichnet TAXI)"""
    s, bag = D.s, D.bag
    l = float(s.l_of_q(s.d_head + 0.36))
    p = s.cab(np.array([[0.0, l]]))[0]
    o = np.array([0, s.yf - p[1], p[2]])
    w, dp, h = 0.37, 0.135, 0.120
    D.rbox("PlasticBlack", o + [0, 0, 0.010], (w + 0.03, dp + 0.03, 0.026), r=0.35, n=(3, 16) if D.hi else (1, 4))
    n = 12 if D.hi else 1
    for sg in (1, -1):
        G = []
        for i in range(n + 1):
            x = -w / 2 + w * i / n
            e = 1 - 0.10 * abs(2 * i / n - 1) ** 4
            G.append([o + [x, sg * dp / 2 * e * 1.0, 0.024], o + [x * 0.97, sg * dp / 2 * e * 0.93, 0.024 + h * 0.5], o + [x * 0.92, sg * dp / 2 * e * 0.78, 0.024 + h]])
        G = np.array(G)
        u = np.linspace(0, 1, n + 1) if sg < 0 else np.linspace(1, 0, n + 1)
        T, Nn, U, V = [], [], [], []
        nn = np.array([0, sg * 1.0, 0.22]) / 1.024
        for i in range(n):
            for j in range(2):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                for t in ((0, 1, 2), (0, 2, 3)):
                    T.append([G[q[k]] for k in t])
                    Nn.append([nn] * 3)
                    U.append([K.LAMP["TaxiSignEmit"] + 0.02 + 0.45 * u[q[k][0]] for k in t])
                    V.append([q[k][1] / 2 for k in t])
        bag.add("Lights", "LampEmit", np.array(T), np.array(Nn), np.array(U), np.array(V), False, "bl")
    a = [o + [x * w / 2 * 0.92, y * dp / 2 * 0.78, 0.024 + h] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bag.poly("Lights", "LampEmit", a, (0, 0, 1), K.LAMP["TaxiSignEmit"] + 0.02, mirror=False, space="bl")
    for sx in (-1, 1):
        a = [o + [sx * w / 2 * 0.9, -dp / 2 * 0.9, 0.024], o + [sx * w / 2 * 0.9, dp / 2 * 0.9, 0.024], o + [sx * w / 2 * 0.92, dp / 2 * 0.78, 0.024 + h], o + [sx * w / 2 * 0.92, -dp / 2 * 0.78, 0.024 + h]]
        bag.poly("Lights", "LampEmit", a, (sx, 0, 0.1), K.LAMP["TaxiSignEmit"] + 0.02, mirror=False, space="bl")


def make(name, hi):
    spec = SPECS[name]()
    sh = Shape(spec, hi)
    bag = K.Bag(sh.yf)
    D = Builder(sh, bag, hi)
    if sh.clad > 0:
        D.cladding()
    D.glass()
    spec["design"](D)
    if spec.get("taxi"):
        taxi_sign(D)
    D.wells()
    D.emit()
    I.interior(D)
    if hi:
        cars_shade.liner(SPECS[name](), bag)
        I.caliper(bag, sh)
    I.trim_level(D)
    wb = K.Bag(sh.yf)
    I.wheel(wb, sh, spec.get("wheel", "multi"), hi)
    return sh, bag, wb


def placed_wheels(wb, sh):
    """Räder an ihre Plätze gedreht (für Verdeckung und Fernmodell): [(Material, P, N, kind, v)]"""
    out = []
    for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        R = np.diag([1.0, 1.0, 1.0]) if sx > 0 else np.diag([-1.0, -1.0, 1.0])
        o = np.array([sx * sh.track / 2, sy * sh.wb / 2, sh.rw])
        for (n, m), l in wb.d.items():
            for P, N, kd, v in l:
                out.append((m, P @ R + o, N @ R, kd, v))
    return out


def build(name, fast=False, out=CARS):
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    spec = SPECS[name]()
    mats = M.materials(srgb(spec["paint"])[:3])
    sh, bag, wb = make(name, True)
    pw = placed_wheels(wb, sh)
    bvh = None if fast else M.occluders(bag, [p[1] for p in pw])
    obs, tris = [], {}
    root = bpy.data.objects.new("Car", None)
    bpy.context.scene.collection.objects.link(root)
    for nd in ("Body", "Glass", "Interior", "Lights"):
        ob, n = M.build(nd, bag, nd, mats, bvh, not fast, 44 if nd != "Interior" else 24, 0.7 if nd != "Interior" else 1.6)
        ob.parent = root
        obs.append(ob)
        tris[nd] = n
    if os.environ.get("CARS_ZAEHLEN"):
        cnt = {}
        for (nd, m), l in bag.d.items():
            for P, N, kd, v in l:
                k = nd + "/" + (m if m != "CarDetail" else K.PART_NAMES[int(round(float(kd.flat[0])))])
                cnt[k] = cnt.get(k, 0) + len(P)
        print("[cars] Dreiecke", sorted(cnt.items(), key=lambda q: -q[1])[:16])
    # Räder: eigene Verdeckung nur aus dem Rad selbst, damit sie sich mitdrehen darf
    wbvh = None if fast else M.occluders(wb)
    parts = {}
    for nd in ("Rim", "Tire"):
        ob, n = M.build(nd, wb, nd, mats, wbvh, not fast, 16, 0.25, sym=False, ground=False)
        parts[nd] = ob.data
        bpy.data.objects.remove(ob)
        tris["Wheels"] = tris.get("Wheels", 0) + 4 * n
    col = bpy.context.scene.collection
    for key, sx, sy in (("FL", -1, 1), ("FR", 1, 1), ("RL", -1, -1), ("RR", 1, -1)):
        w = bpy.data.objects.new("Wheel_" + key, None)
        w.location = (sx * sh.track / 2, sy * sh.wb / 2, sh.rw)
        w.parent = root
        col.objects.link(w)
        obs.append(w)
        for nd in ("Rim", "Tire"):
            o = bpy.data.objects.new(nd + "_" + key, parts[nd])
            o.parent = w
            if sx < 0:
                o.rotation_euler = (0, 0, math.pi)
            col.objects.link(o)
            obs.append(o)
    # Fernmodell
    fs, fb, fw = make(name, False)
    far = K.Bag(fs.yf)
    for (nd, m), l in fb.d.items():
        far.d.setdefault(("Far", m), []).extend(l)
    for m, P, N, kd, v in placed_wheels(fw, fs):
        far.d.setdefault(("Far", m), []).append((P, N, kd, v))
    fbvh = None if fast else M.occluders(far)
    ob, n = M.build("Far", far, "Far", mats, fbvh, not fast, 16, 0.7)
    ob.parent = root
    obs.append(ob)
    # Schattenkörper: wirft den Schatten anstelle der Karosserie
    try:
        so, nshade = cars_shade.build(SPECS[name](), getattr(sh, "mirror_scale", 1.0), taxi_sign if spec.get("taxi") else None)
        so.parent = root
        obs.append(so)
    except Exception:                                            # das Modell ist auch ohne ihn brauchbar, siehe CarModel
        traceback.print_exc()
        print("[cars] FEHLER: %s ohne Schattenkörper" % name)
        nshade = 0
    path = os.path.join(out, name + ".glb")
    size = M.export(path, [root] + obs)
    B = np.concatenate([p[0].reshape(-1, 3) for k, l in bag.d.items() for p in l if k[0] in ("Body", "Lights")] + [p[1].reshape(-1, 3) for p in pw])
    lo, hi = B.min(0), B.max(0)
    skin = np.abs(sh.wall(np.stack([np.linspace(0, sh.A, 600), np.full(600, sh.zca + 0.1)], 1))[:, 0]).max()
    tot = sum(tris.values())
    print("[cars] %-20s L %.2f  Breite %.2f  %d Dreiecke %s  Fern %d  Schatten %d  %d kB  %.0f s" % (name, sh.L, 2 * skin, tot, tris, n, nshade, size // 1024, time.time() - t0))
    return {
        "file": name + ".glb", "class": spec["klass"], "length": round(sh.L, 3), "width": round(spec["W"], 3), "height": round(spec["H"], 3),
        "bbox_length": round(float(hi[1] - lo[1]), 3), "bbox_width_with_mirrors": round(float(hi[0] - lo[0]), 3),
        "bbox_min": [round(float(lo[0]), 3), round(float(lo[2]), 3), round(float(-hi[1]), 3)],
        "bbox_max": [round(float(hi[0]), 3), round(float(hi[2]), 3), round(float(-lo[1]), 3)],
        "wheelbase": round(sh.wb, 3), "axle_z": {"front": round(-sh.wb / 2, 4), "rear": round(sh.wb / 2, 4)},
        "front_overhang": round(sh.fo, 3), "rear_overhang": round(sh.L - sh.fo - sh.wb, 3), "track_width": round(sh.track, 3),
        "wheel_radius": round(sh.rw, 3), "wheel_width": round(sh.tw, 3), "center_of_mass_height_hint": round(0.30 * spec["H"] + 0.02, 2),
        "tris": tot, "tris_parts": tris, "tris_far": n, "tris_shade": nshade, "size_bytes": size, "preview_paint": spec["paint"],
        "materials": list(M.MATS), "notes": "Knoten Car/{Body,Glass,Interior,Lights,Wheel_FL|FR|RL|RR/{Rim_*,Tire_*},Far,Shade}; schaut nach -Z, "
        "rechts +X, Ursprung am Boden mittig zwischen den Achsen. Teilnummern in UV.x, Verdeckung in UV2.x. Gebaut mit tools/blender/cars_build.py.",
    }


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    fast, out, names = False, CARS, []
    i = 0
    while i < len(argv):
        if argv[i] == "--schnell":
            fast = True
        elif argv[i] == "--ziel":
            i += 1
            out = argv[i]
        else:
            names.append(argv[i])
        i += 1
    p = os.path.join(CARS, "MANIFEST.json")
    bad = []
    for n in names or list(SPECS):
        try:
            e = build(n, fast, out)
        except Exception:                                       # die übrigen Modelle trotzdem bauen
            traceback.print_exc()
            bad.append(n)
            continue
        man = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        man[e["file"]] = e
        json.dump(man, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if bad:
        print("[cars] FEHLGESCHLAGEN:", ", ".join(bad))


if __name__ == "__main__":
    main()
