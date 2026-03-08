# test_processor.py
"""
Unit tests for processor.py (UDP heart rate processor)
"""
import pytest
import backend.processor as processor

def test_classify_bpm():
    assert processor.classify_bpm(55) == 'Bradycardia'
    assert processor.classify_bpm(75) == 'Normal'
    assert processor.classify_bpm(105) == 'Tachycardia'

# Additional tests for signal processing and output logic can be added when hardware data is available.
