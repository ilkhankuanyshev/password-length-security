"""Unit tests for the analytic model. Run: python -m pytest tests/ -q"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import math
import model


def test_keyspace():
    assert model.keyspace(26, 1) == 26
    assert model.keyspace(10, 3) == 1000
    assert model.keyspace(95, 8) == 95 ** 8


def test_entropy_bits():
    assert abs(model.entropy_bits(26, 12) - 56.4) < 0.1
    assert abs(model.entropy_bits(95, 8) - 52.6) < 0.1


def test_expected_guesses_is_half_keyspace():
    assert model.expected_guesses(10, 3) == (1000 + 1) / 2


def test_expected_time_scales_with_alphabet():
    # One extra character multiplies cost by |Sigma| (d log10 E[T]/dL = log10|S|).
    t1 = model.expected_time_seconds(26, 10, 1e9)
    t2 = model.expected_time_seconds(26, 11, 1e9)
    assert abs(t2 / t1 - 26) < 1e-6


def test_min_length_matches_table_iii_md5():
    # 8 x RTX 4090 MD5 = 1.641e11 H/s; lowercase, 100-year target -> L* = 16.
    rate = 1.641e11
    target = 100 * model.YEAR
    assert model.min_length(26, rate, target, devices=8) == 16


def test_min_length_bcrypt12_printable():
    # bcrypt-12, printable, 1-year target against 8 GPUs -> L* = 6.
    assert model.min_length(95, 1.4375e3, model.YEAR, devices=8) == 6


def test_humanize():
    assert model.humanize_seconds(0.0003).endswith("us")
    assert model.humanize_seconds(5 * model.HOUR).endswith("h")
    assert model.humanize_seconds(200 * model.YEAR).endswith("yr")
